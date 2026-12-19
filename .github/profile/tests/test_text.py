"""Medición y ajuste de texto con Inter (T016)."""

import pytest

from generator import text


def test_acentos_enie_y_punto_medio_tienen_trazado():
    d = text.path("Ingeniería Informática · ñandú", 16, 0, 20)
    assert d.startswith("M")
    assert d.count("Z") >= 20


def test_el_ajuste_no_corta_palabras_y_respeta_el_ancho():
    frase = "Ingeniería Informática por la Universidad de Salamanca"
    lineas = text.wrap(frase, 16, 200, 3)
    assert " ".join(lineas) == frase
    assert all(text.width(linea, 16) <= 200 for linea in lineas)


def test_texto_que_no_cabe_en_las_lineas_permitidas_falla():
    with pytest.raises(text.TextError, match="líneas"):
        text.wrap("palabra " * 20, 16, 100, 1)


def test_palabra_mas_ancha_que_la_columna_falla():
    with pytest.raises(text.TextError, match="no cabe"):
        text.wrap("supercalifragilisticoexpialidocious", 40, 50, 2)


def test_emoji_sin_glifo_en_inter_falla():
    with pytest.raises(text.TextError, match="no tiene el carácter"):
        text.width("🚀", 16)


def test_anclaje_centrado_desplaza_el_trazado():
    inicio = text.path("Hola", 16, 100, 20, anchor="start")
    centro = text.path("Hola", 16, 100, 20, anchor="middle")
    assert inicio != centro
