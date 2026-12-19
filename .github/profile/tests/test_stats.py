"""Cálculos de contracts/stats.md y consultas a la API (T037), con una API simulada."""

from datetime import date, datetime, timezone

import pytest

from generator import github_api, stats

NOW = datetime(2026, 12, 19, 10, 0, tzinfo=timezone.utc)


def raw(**over):
    base = {
        "commits": [
            {"repo": "albergm02/a", "private": False, "count": 300},
            {"repo": "albergm02/b", "private": False, "count": 82},
        ],
        "prs": 6,
        "languages": [{"private": False, "languages": {"C#": 60, "TypeScript": 40}}],
        "calendar": [{"date": "2026-12-18", "count": 3}, {"date": "2026-12-19", "count": 0}],
        "total_year": 286,
    }
    return {**base, **over}


# --- Nivel ---------------------------------------------------------------------------------------

def test_ejemplo_del_contrato_388_de_experiencia_es_nivel_6_con_22_por_ciento():
    s = stats.compute(raw(), NOW)
    assert (s["commits"], s["prs"], s["experiencia"]) == (382, 6, 388)
    assert s["nivel"] == 6 and round(s["progreso"] * 100) == 22
    assert s["siguiente_nivel"] == 490


@pytest.mark.parametrize("xp,nivel", [(0, 0), (9, 0), (10, 1), (39, 1), (40, 2), (359, 5), (360, 6), (490, 7)])
def test_los_umbrales_de_nivel_son_10_por_n_al_cuadrado(xp, nivel):
    assert stats.level(xp) == nivel


def test_cuenta_sin_actividad_es_nivel_0_con_anillo_vacio_y_cifras_a_cero():
    s = stats.compute(raw(commits=[], prs=0, languages=[], calendar=[], total_year=0), NOW)
    assert (s["commits"], s["prs"], s["repos_contribuidos"], s["nivel"], s["progreso"]) == (0, 0, 0, 0, 0)
    assert s["lenguajes"] == [] and s["dias"] == []


# --- Privacidad ----------------------------------------------------------------------------------

def test_los_repositorios_privados_no_cuentan_en_nada():
    datos = raw(
        commits=[
            {"repo": "albergm02/publico", "private": False, "count": 10},
            {"repo": "albergm02/secreto", "private": True, "count": 500},
        ],
        languages=[
            {"private": False, "languages": {"Python": 100}},
            {"private": True, "languages": {"Rust": 99999}},
        ],
    )
    s = stats.compute(datos, NOW)
    assert s["commits"] == 10 and s["repos_contribuidos"] == 1
    assert [l["nombre"] for l in s["lenguajes"]] == ["Python"]


def test_repos_contribuidos_son_repositorios_distintos_en_todos_los_anios():
    commits = [{"repo": "albergm02/a", "private": False, "count": n} for n in (5, 7)]
    commits.append({"repo": "albergm02/b", "private": False, "count": 0})
    assert stats.compute(raw(commits=commits), NOW)["repos_contribuidos"] == 1


# --- Lenguajes -----------------------------------------------------------------------------------

def test_los_porcentajes_suman_100_y_agrupan_el_resto_como_otros():
    totales = {"A": 30, "B": 25, "C": 20, "D": 10, "E": 7, "F": 5, "G": 3}
    pct = stats.percentages(totales)
    assert sum(p["porcentaje"] for p in pct) == 100
    assert [p["nombre"] for p in pct] == ["A", "B", "C", "D", "E", "Otros"]
    assert pct[-1]["porcentaje"] == 8


def test_el_metodo_del_resto_mayor_reparte_el_redondeo():
    assert sum(p["porcentaje"] for p in stats.percentages({"X": 1, "Y": 1, "Z": 1})) == 100


def test_sin_lenguajes_no_hay_porcentajes():
    assert stats.percentages({}) == [] and stats.percentages({"A": 0}) == []


# --- Activity Board ------------------------------------------------------------------------------

def test_la_ventana_son_16_semanas_de_lunes_a_domingo_hasta_el_ultimo_dia():
    cal = [{"date": "2026-12-19", "count": 4}]  # sábado
    dias = stats.window(cal)
    assert date.fromisoformat(dias[0][0]).weekday() == 0
    assert dias[-1] == ["2026-12-19", 4]
    assert len(dias) == 15 * 7 + 6


def test_intensidades_usan_cuartiles_de_los_dias_con_actividad():
    dias = [[f"2026-01-{i:02d}", n] for i, n in enumerate([0, 1, 2, 3, 4, 5, 6, 7, 8], start=1)]
    niveles = stats.intensity_levels(dias)
    assert niveles[0] == 0 and niveles[1] == 1 and niveles[-1] == 4
    assert set(niveles) == {0, 1, 2, 3, 4}


def test_la_fecha_de_actualizacion_es_la_de_madrid():
    tarde = datetime(2026, 12, 19, 23, 30, tzinfo=timezone.utc)  # ya es 20 en Madrid (UTC+1)
    assert stats.compute(raw(), tarde)["actualizado"] == "2026-12-20"


# --- Datos incompletos y archivo -----------------------------------------------------------------

def test_datos_incompletos_se_rechazan():
    incompleto = raw()
    del incompleto["prs"]
    with pytest.raises(stats.StatsError, match="incompletos"):
        stats.compute(incompleto, NOW)


def test_guardar_y_cargar_es_idempotente(tmp_path):
    s = stats.compute(raw(), NOW)
    f = tmp_path / "stats.json"
    stats.save(s, f)
    primero = f.read_bytes()
    assert stats.load(f) == s
    stats.save(stats.load(f), f)
    assert f.read_bytes() == primero


def test_cargar_un_archivo_inexistente_explica_como_crearlo(tmp_path):
    with pytest.raises(stats.StatsError, match="--stats"):
        stats.load(tmp_path / "no-existe.json")


# --- API simulada --------------------------------------------------------------------------------

def fake_transport(rows_per_year=2, errors=None, drop=None):
    def send(query, variables):
        if errors:
            return {"errors": [{"message": errors}]}
        if "contributionYears" in query:
            weeks = [{"contributionDays": [{"date": "2026-12-19", "contributionCount": 2}]}]
            return {"data": {"user": {"contributionsCollection": {
                "contributionYears": [2025, 2026],
                "contributionCalendar": {"totalContributions": 2, "weeks": weeks}}}}}
        if "commitContributionsByRepository" in query:
            rows = [{"repository": {"nameWithOwner": f"u/r{i}", "isPrivate": i == 0}, "contributions": {"totalCount": 1}}
                    for i in range(rows_per_year)]
            return {"data": {"user": {"contributionsCollection": {"commitContributionsByRepository": rows}}}}
        if "search(" in query:
            assert variables["q"] == "author:u is:pr is:public"
            return {"data": {"search": {"issueCount": 3}}}
        if drop == "repos":
            return {"data": {"user": {"repositories": {"pageInfo": {"hasNextPage": False}}}}}
        return {"data": {"user": {"repositories": {
            "pageInfo": {"hasNextPage": False, "endCursor": None},
            "nodes": [{"isPrivate": False, "languages": {"edges": [{"size": 10, "node": {"name": "Python"}}]}}]}}}}
    return send


def test_fetch_normaliza_las_respuestas_y_pide_solo_prs_publicos():
    r = github_api.fetch("u", "token", NOW, transport=fake_transport())
    assert r["prs"] == 3 and r["total_year"] == 2
    assert len(r["commits"]) == 4  # 2 repos × 2 años
    assert r["languages"] == [{"private": False, "languages": {"Python": 10}}]


def test_fetch_y_compute_descartan_lo_privado_de_la_respuesta():
    s = stats.compute(github_api.fetch("u", "token", NOW, transport=fake_transport()), NOW)
    assert s["commits"] == 2 and s["repos_contribuidos"] == 1  # r0 es privado


def test_el_limite_de_100_repositorios_se_trata_como_respuesta_parcial():
    with pytest.raises(github_api.ApiError, match="límite"):
        github_api.fetch("u", "token", NOW, transport=fake_transport(rows_per_year=100))


def test_los_errores_de_graphql_se_propagan():
    with pytest.raises(github_api.ApiError, match="Bad credentials"):
        github_api.fetch("u", "token", NOW, transport=fake_transport(errors="Bad credentials"))


def test_una_respuesta_sin_campos_esperados_es_incompleta():
    with pytest.raises(github_api.ApiError, match="incompleta"):
        github_api.fetch("u", "token", NOW, transport=fake_transport(drop="repos"))
