"""Secciones de la historia 1: hero, «Sobre mí» y contacto, generadas con el content.toml real."""

import re
from pathlib import Path

import pytest

from generator import checks, content, style
from generator.sections import contacto, hero, sobre_mi

CONTENT = Path(__file__).resolve().parents[1] / "content.toml"


@pytest.fixture(scope="module")
def data():
    return content.load(CONTENT)


def _render(module, data, tmp_path):
    placeholders: list[str] = []
    block = module.render(data, tmp_path, placeholders)
    return block, placeholders


def test_hero_genera_ancho_estrecho_h1_y_linea_de_texto(data, tmp_path):
    block, _ = _render(hero, data, tmp_path)
    assert (tmp_path / "hero-ancho.svg").exists() and (tmp_path / "hero-estrecho.svg").exists()
    assert block.count("\n# ") + block.startswith("# ") == 1
    assert "Insurea Technologies" in block and "Salamanca" in block
    assert "](https://albertogm.dev/)" in block


def test_sobre_mi_incluye_las_cuatro_tarjetas_el_enlace_a_la_web_y_el_texto(data, tmp_path):
    block, _ = _render(sobre_mi, data, tmp_path)
    for t in data["tarjetas"]:
        assert t["titulo"] in block and t["descripcion"] in block
    assert "[albertogm.dev](https://albertogm.dev/)" in block
    assert "<details>" in block
    assert block.startswith("## 👋 Sobre mí")


def test_contacto_tiene_un_boton_enlazado_por_canal(data, tmp_path):
    block, _ = _render(contacto, data, tmp_path)
    assert len(list(tmp_path.glob("contacto-*.svg"))) == 4
    for canal in data["contacto"]:
        assert f"]({canal['url']})" in block
    assert "<a " not in block


def test_las_ilustraciones_que_faltan_se_registran_como_provisionales(data, tmp_path):
    _, placeholders = _render(hero, data, tmp_path)
    assert {"banner-salamanca.webp", "banner-escritorio.webp"} <= set(placeholders)


def test_los_bloques_generados_cumplen_las_validaciones(data, tmp_path):
    bloques = "\n\n".join(_render(m, data, tmp_path)[0] for m in (hero, sobre_mi, contacto))
    errores = checks.run(
        bloques,
        lambda src: tmp_path / Path(src).name,
        placeholders=[],
    )
    assert errores == []


def test_ningun_svg_supera_el_peso_maximo(data, tmp_path):
    for m in (hero, sobre_mi, contacto):
        _render(m, data, tmp_path)
    for f in tmp_path.glob("*.svg"):
        assert f.stat().st_size < style.MAX_IMAGE_BYTES, f.name


def test_los_svg_no_cargan_nada_externo(data, tmp_path):
    for m in (hero, sobre_mi, contacto):
        _render(m, data, tmp_path)
    for f in tmp_path.glob("*.svg"):
        texto = f.read_text(encoding="utf-8")
        assert not re.search(r'(?:href|src)="(?!data:|#)', texto), f.name
        assert "<script" not in texto and "<style" not in texto, f.name


def test_un_texto_demasiado_largo_falla_en_lugar_de_cortarse(data, tmp_path):
    roto = {**data, "tarjetas": [dict(data["tarjetas"][0], descripcion="palabra " * 40), *data["tarjetas"][1:]]}
    with pytest.raises(ValueError, match="líneas"):
        sobre_mi.render(roto, tmp_path, [])
