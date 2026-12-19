"""Consultas a la API GraphQL de GitHub para las estadísticas (contracts/stats.md).

Solo se piden datos públicos del propio usuario. Cualquier error, respuesta parcial o límite de la
API lanza ApiError: el llamador no debe modificar ningún archivo.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Callable

API = "https://api.github.com/graphql"
MAX_REPOS_PER_YEAR = 100  # límite de commitContributionsByRepository: si se alcanza, la lista puede ser parcial

Transport = Callable[[str, dict], dict]

Q_USER = """query($login:String!){user(login:$login){contributionsCollection{contributionYears
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""

Q_YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
contributionsCollection(from:$from,to:$to){commitContributionsByRepository(maxRepositories:100){
repository{nameWithOwner isPrivate} contributions{totalCount}}}}}"""

Q_PRS = """query($q:String!){search(query:$q,type:ISSUE,first:1){issueCount}}"""

Q_REPOS = """query($login:String!,$after:String){user(login:$login){repositories(first:100,after:$after,
ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){pageInfo{hasNextPage endCursor}
nodes{isPrivate languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""


class ApiError(RuntimeError):
    """La consulta falló, devolvió errores o la respuesta puede estar incompleta."""


def http_transport(token: str) -> Transport:
    def post(query: str, variables: dict) -> dict:
        request = urllib.request.Request(
            API,
            data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "profile-readme-generator",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            raise ApiError(f"GitHub respondió {exc.code} {exc.reason}. Revisa el token") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise ApiError(f"No se pudo consultar GitHub: {exc}") from exc

    return post


def _data(response: dict) -> dict:
    if response.get("errors"):
        raise ApiError("GitHub devolvió errores: " + "; ".join(e.get("message", "?") for e in response["errors"]))
    data = response.get("data")
    if not data:
        raise ApiError("GitHub no devolvió datos")
    return data


def fetch(login: str, token: str, now: datetime, transport: Transport | None = None) -> dict:
    """Descarga los datos en bruto. La privacidad se aplica después, en stats.compute."""
    send = transport or http_transport(token)
    now_iso = now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        user = _data(send(Q_USER, {"login": login}))["user"]
        collection = user["contributionsCollection"]
        calendar = [
            {"date": d["date"], "count": d["contributionCount"]}
            for week in collection["contributionCalendar"]["weeks"]
            for d in week["contributionDays"]
        ]

        commits = []
        for year in collection["contributionYears"]:
            variables = {"login": login, "from": f"{year}-01-01T00:00:00Z", "to": min(f"{year}-12-31T23:59:59Z", now_iso)}
            rows = _data(send(Q_YEAR, variables))["user"]["contributionsCollection"]["commitContributionsByRepository"]
            if len(rows) >= MAX_REPOS_PER_YEAR:
                raise ApiError(f"En {year} se alcanzó el límite de {MAX_REPOS_PER_YEAR} repositorios: la cuenta puede ser parcial")
            for row in rows:
                commits.append({
                    "repo": row["repository"]["nameWithOwner"],
                    "private": row["repository"]["isPrivate"],
                    "count": row["contributions"]["totalCount"],
                })

        prs = _data(send(Q_PRS, {"q": f"author:{login} is:pr is:public"}))["search"]["issueCount"]

        repos, after = [], None
        while True:
            page = _data(send(Q_REPOS, {"login": login, "after": after}))["user"]["repositories"]
            for node in page["nodes"]:
                repos.append({
                    "private": node["isPrivate"],
                    "languages": {e["node"]["name"]: e["size"] for e in node["languages"]["edges"]},
                })
            if not page["pageInfo"]["hasNextPage"]:
                break
            after = page["pageInfo"]["endCursor"]
    except (KeyError, TypeError) as exc:
        raise ApiError(f"La respuesta de GitHub está incompleta: {exc!r}") from exc

    return {
        "commits": commits,
        "prs": prs,
        "languages": repos,
        "calendar": calendar,
        "total_year": collection["contributionCalendar"]["totalContributions"],
    }
