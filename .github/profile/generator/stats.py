"""Cálculo de las estadísticas del perfil (contracts/stats.md) y lectura y escritura de stats.json.

Toda la lógica de privacidad está aquí: `compute` descarta cualquier repositorio privado, sea cual
sea el token con el que se hayan descargado los datos.
"""

from __future__ import annotations

import json
import math
import statistics
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

STATS_FILE = Path(__file__).resolve().parent.parent / "stats.json"
TOP_LANGUAGES = 5
WEEKS = 16
MADRID = ZoneInfo("Europe/Madrid")

REQUIRED = (
    "commits", "prs", "repos_contribuidos", "lenguajes", "dias", "total_anual", "actualizado",
    "experiencia", "nivel", "progreso", "siguiente_nivel",
)


class StatsError(ValueError):
    """Los datos de estadísticas faltan, están incompletos o son incoherentes."""


# --- Nivel (contracts/stats.md, «Nivel») ---------------------------------------------------------

def level(experience: int) -> int:
    """Parte entera de √(experiencia / 10)."""
    return math.isqrt(experience // 10)


def next_level_threshold(experience: int) -> int:
    return 10 * (level(experience) + 1) ** 2


def progress(experience: int) -> float:
    n = level(experience)
    low, high = 10 * n * n, 10 * (n + 1) ** 2
    return (experience - low) / (high - low)


# --- Lenguajes -----------------------------------------------------------------------------------

def percentages(totals: dict[str, int]) -> list[dict]:
    """Los 5 primeros y «Otros», en enteros que suman 100 (método del resto mayor)."""
    items = sorted(((n, b) for n, b in totals.items() if b > 0), key=lambda it: (-it[1], it[0]))
    if not items:
        return []
    groups = items[:TOP_LANGUAGES]
    rest = items[TOP_LANGUAGES:]
    if rest:
        groups.append(("Otros", sum(b for _, b in rest)))
    total = sum(b for _, b in groups)
    exact = [100 * b / total for _, b in groups]
    floors = [math.floor(e) for e in exact]
    by_remainder = sorted(range(len(groups)), key=lambda i: (-(exact[i] - floors[i]), i))
    for i in by_remainder[: 100 - sum(floors)]:
        floors[i] += 1
    return [{"nombre": name, "porcentaje": pct} for (name, _), pct in zip(groups, floors)]


# --- Activity Board ------------------------------------------------------------------------------

def window(calendar: list[dict]) -> list[list]:
    """Días de las últimas 16 semanas (lunes a domingo) hasta el último día del calendario."""
    counts = {date.fromisoformat(d["date"]): d["count"] for d in calendar}
    if not counts:
        return []
    end = max(counts)
    start = end - timedelta(days=end.weekday()) - timedelta(weeks=WEEKS - 1)
    days, day = [], start
    while day <= end:
        days.append([day.isoformat(), counts.get(day, 0)])
        day += timedelta(days=1)
    return days


def intensity_levels(days: list[list]) -> list[int]:
    """0 = sin actividad; 1 a 4 según los cuartiles de los días con actividad."""
    active = sorted(n for _, n in days if n > 0)
    if len(active) >= 2:
        q1, q2, q3 = statistics.quantiles(active, n=4, method="inclusive")
    else:
        q1 = q2 = q3 = active[0] if active else 0
    return [0 if n == 0 else 1 + (n > q1) + (n > q2) + (n > q3) for _, n in days]


# --- Cálculo completo ----------------------------------------------------------------------------

def compute(raw: dict, now: datetime) -> dict:
    """Convierte los datos descargados en las estadísticas publicables. Solo cuenta lo público."""
    try:
        public_commits = [c for c in raw["commits"] if not c["private"]]
        commits = sum(c["count"] for c in public_commits)
        repos = {c["repo"] for c in public_commits if c["count"] > 0}
        prs = int(raw["prs"])
        totals: dict[str, int] = {}
        for repo in raw["languages"]:
            if repo["private"]:
                continue
            for name, size in repo["languages"].items():
                totals[name] = totals.get(name, 0) + size
        days = window(raw["calendar"])
        year_total = int(raw["total_year"])
    except (KeyError, TypeError, ValueError) as exc:
        raise StatsError(f"Los datos descargados están incompletos: {exc!r}") from exc

    experience = commits + prs
    stats = {
        "commits": commits,
        "prs": prs,
        "repos_contribuidos": len(repos),
        "lenguajes": percentages(totals),
        "dias": days,
        "total_anual": year_total,
        "actualizado": now.astimezone(MADRID).date().isoformat(),
        "experiencia": experience,
        "nivel": level(experience),
        "progreso": round(progress(experience), 4),
        "siguiente_nivel": next_level_threshold(experience),
    }
    validate(stats)
    return stats


def validate(stats: dict) -> dict:
    missing = [k for k in REQUIRED if k not in stats]
    if missing:
        raise StatsError("Faltan campos en las estadísticas: " + ", ".join(missing))
    for key in ("commits", "prs", "repos_contribuidos", "total_anual", "experiencia", "nivel"):
        if not isinstance(stats[key], int) or isinstance(stats[key], bool) or stats[key] < 0:
            raise StatsError(f"{key} debe ser un entero mayor o igual que 0")
    if not 0 <= stats["progreso"] < 1:
        raise StatsError("progreso debe estar entre 0 y 1")
    if stats["lenguajes"] and sum(item["porcentaje"] for item in stats["lenguajes"]) != 100:
        raise StatsError("Los porcentajes de lenguajes deben sumar 100")
    try:
        date.fromisoformat(stats["actualizado"])
        for day, n in stats["dias"]:
            date.fromisoformat(day)
            if n < 0:
                raise ValueError(n)
    except (ValueError, TypeError) as exc:
        raise StatsError(f"Fechas o recuentos inválidos en las estadísticas: {exc!r}") from exc
    return stats


def load(path: Path | str = STATS_FILE) -> dict:
    path = Path(path)
    if not path.exists():
        raise StatsError(f"Falta {path.name}: ejecuta build.py --stats para crearlo")
    try:
        stats = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise StatsError(f"{path.name} no es JSON válido: {exc}") from exc
    return validate(stats)


def save(stats: dict, path: Path | str = STATS_FILE) -> None:
    validate(stats)
    Path(path).write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
