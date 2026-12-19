"""Conversión de ilustraciones (T020)."""

import io

import pytest
from PIL import Image

import prepare_illustrations as prep


def _png(path, size, color=(30, 40, 60)):
    img = Image.new("RGB", size, color)
    for x in range(0, size[0], 7):  # algo de contenido para que el WebP no sea trivial
        for y in range(0, size[1], 40):
            img.putpixel((x, y), (255, 159, 90))
    img.save(path)
    return path


def test_recorta_al_centro_y_ajusta_la_medida(tmp_path):
    original = _png(tmp_path / "x.png", (1600, 1200))  # 4:3 → se recorta a 16:9
    data = prep.convert(original, 960, 540, 110)
    img = Image.open(io.BytesIO(data))
    assert img.size == (960, 540)
    assert img.format == "WEBP"
    assert len(data) <= 110 * 1024


def test_cuadrada_desde_apaisada(tmp_path):
    original = _png(tmp_path / "x.png", (1500, 1000))
    img = Image.open(io.BytesIO(prep.convert(original, 160, 160, 12)))
    assert img.size == (160, 160)


def test_error_claro_si_no_baja_del_peso(tmp_path):
    import random

    rnd = random.Random(1)
    img = Image.new("RGB", (160, 160))  # ya a la medida final: no se promedia el ruido
    img.putdata([(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)) for _ in range(160 * 160)])
    original = tmp_path / "ruido.png"
    img.save(original)
    with pytest.raises(prep.IllustrationError, match="no baja de 1 KB"):
        prep.convert(original, 160, 160, 1)  # un límite imposible, para forzar el error


def test_busca_el_original_por_nombre_y_extension(tmp_path):
    (tmp_path / "icono-backend.jpg").write_bytes(b"x")
    assert prep.find_original("icono-backend", tmp_path).name == "icono-backend.jpg"
    assert prep.find_original("icono-formacion", tmp_path) is None


def test_el_zoom_acerca_el_motivo_central(tmp_path):
    img = Image.new("RGB", (400, 400), (0, 0, 0))
    for x in range(150, 250):  # motivo claro en el centro
        for y in range(150, 250):
            img.putpixel((x, y), (255, 255, 255))
    original = tmp_path / "x.png"
    img.save(original)

    def blanco(data):
        out = Image.open(io.BytesIO(data)).convert("L")
        return sum(1 for p in out.getdata() if p > 200) / (out.width * out.height)

    assert blanco(prep.convert(original, 160, 160, 12, zoom=0.5)) > 2 * blanco(prep.convert(original, 160, 160, 12))
