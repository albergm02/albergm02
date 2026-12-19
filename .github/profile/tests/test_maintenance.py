"""Mantenimiento (T046): cambiar un texto o una tecnología no obliga a rehacer las ilustraciones.

Se renderizan todas las secciones antes y después de un cambio y se comparan los archivos generados.
"""

import copy
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import pytest

from generator import assets, content, stats
from generator.sections import contacto, estadisticas, hero, proyectos, sobre_mi, stack

CONTENT = Path(__file__).resolve().parents[1] / "content.toml"
SECTIONS = (hero, sobre_mi, stack, estadisticas, proyectos, contacto)
RAW = {
    "commits": [{"repo": "u/a", "private": False, "count": 10}],
    "prs": 1,
    "languages": [{"private": False, "languages": {"Python": 10}}],
    "calendar": [{"date": "2026-12-19", "count": 1}],
    "total_year": 1,
}


@pytest.fixture
def base():
    d = content.load(CONTENT)
    d["stats"] = stats.compute(RAW, datetime(2026, 12, 19, tzinfo=timezone.utc))
    return d


def render_all(data, out: Path) -> dict[str, str]:
    out.mkdir(parents=True, exist_ok=True)
    for module in SECTIONS:
        module.render(data, out, [])
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.glob("*.svg"))}


def changed(before: dict, after: dict) -> set[str]:
    return {n for n in before.keys() | after.keys() if before.get(n) != after.get(n)}


def illustrations_hash() -> str:
    h = hashlib.sha256()
    for f in sorted(assets.ILLUSTRATIONS_DIR.glob("*.webp")):
        h.update(f.read_bytes())
    return h.hexdigest()


def test_cambiar_una_tarjeta_solo_regenera_sobre_mi_y_no_toca_las_ilustraciones(base, tmp_path):
    antes, ilustraciones = render_all(base, tmp_path / "a"), illustrations_hash()
    nuevo = copy.deepcopy(base)
    nuevo["tarjetas"][0]["descripcion"] = "Graduado en Ingeniería Informática."
    despues = render_all(nuevo, tmp_path / "b")
    assert changed(antes, despues) == {"sobre-mi-ancho.svg", "sobre-mi-estrecho.svg"}
    assert illustrations_hash() == ilustraciones


def test_anadir_una_tecnologia_solo_regenera_el_stack(base, tmp_path):
    antes, ilustraciones = render_all(base, tmp_path / "a"), illustrations_hash()
    nuevo = copy.deepcopy(base)
    nuevo["grupos"][0]["tecnologias"].append({"nombre": "Rust", "logo": "git.svg"})
    content.validate(nuevo)
    despues = render_all(nuevo, tmp_path / "b")
    assert changed(antes, despues) == {"stack-ancho.svg", "stack-estrecho.svg"}
    assert illustrations_hash() == ilustraciones


def test_quitar_una_tecnologia_solo_regenera_el_stack(base, tmp_path):
    antes = render_all(base, tmp_path / "a")
    nuevo = copy.deepcopy(base)
    nuevo["grupos"][0]["tecnologias"].pop()
    despues = render_all(nuevo, tmp_path / "b")
    assert changed(antes, despues) == {"stack-ancho.svg", "stack-estrecho.svg"}


def test_la_nueva_tecnologia_aparece_en_la_version_en_texto(base, tmp_path):
    nuevo = copy.deepcopy(base)
    nuevo["grupos"][0]["tecnologias"].append({"nombre": "Rust", "logo": "git.svg"})
    bloque = stack.render(nuevo, tmp_path, [])
    assert "Rust" in bloque


def test_editar_el_toml_real_con_un_cambio_de_texto_funciona(base, tmp_path):
    original = CONTENT.read_text(encoding="utf-8")
    viejo = base["tarjetas"][2]["descripcion"]
    editado = tmp_path / "content.toml"
    editado.write_text(original.replace(viejo, "APIs rápidas y microservicios."), encoding="utf-8")
    nuevo = content.load(editado)
    nuevo["stats"] = base["stats"]
    antes = render_all(base, tmp_path / "a")
    despues = render_all(nuevo, tmp_path / "b")
    assert changed(antes, despues) == {"sobre-mi-ancho.svg", "sobre-mi-estrecho.svg"}


def test_una_descripcion_demasiado_larga_falla_y_nombra_la_tarjeta(base, tmp_path):
    nuevo = copy.deepcopy(base)
    nuevo["tarjetas"][1]["descripcion"] = "palabra " * 40
    with pytest.raises(ValueError, match="líneas|Experiencia"):
        sobre_mi.render(nuevo, tmp_path, [])


def test_cambiar_las_estadisticas_no_toca_el_resto_de_secciones(base, tmp_path):
    antes = render_all(base, tmp_path / "a")
    nuevo = copy.deepcopy(base)
    nuevo["stats"] = stats.compute({**RAW, "prs": 50}, datetime(2026, 12, 20, tzinfo=timezone.utc))
    despues = render_all(nuevo, tmp_path / "b")
    assert changed(antes, despues) == {"estadisticas-ancho.svg", "estadisticas-estrecho.svg"}


def test_una_tecnologia_con_nivel_se_rechaza(base):
    nuevo = copy.deepcopy(base)
    nuevo["grupos"][0]["tecnologias"][0]["nivel"] = 90
    with pytest.raises(content.ContentError, match="nivel"):
        content.validate(nuevo)
