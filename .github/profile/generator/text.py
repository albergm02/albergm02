"""Medición, ajuste y conversión a trazados del texto con Inter.

Convertir el texto a trazados hace que se vea igual en cualquier sistema, y permite
comprobar antes de publicar que el texto cabe (FR-025 y principio IV).

Limitación: no se aplica el kerning de la fuente. Las medidas son aproximadas, así
que quien llama debe dejar margen en el espacio disponible.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS_DIR = Path(__file__).resolve().parent.parent / "fonts"
_FILES = {"regular": "Inter-Regular.ttf", "bold": "Inter-Bold.ttf"}


class TextError(ValueError):
    """El texto no cabe en su espacio o usa caracteres que la fuente no tiene."""


@lru_cache(maxsize=None)
def _font(weight: str) -> TTFont:
    if weight not in _FILES:
        raise ValueError(f"Peso no soportado: {weight}")
    path = FONTS_DIR / _FILES[weight]
    if not path.exists():
        raise FileNotFoundError(f"Falta la fuente {path}")
    return TTFont(path)


@lru_cache(maxsize=None)
def _cmap(weight: str) -> dict:
    return _font(weight).getBestCmap()


def _glyph(weight: str, ch: str) -> str:
    name = _cmap(weight).get(ord(ch))
    if name is None:
        raise TextError(f"Inter no tiene el carácter {ch!r}")
    return name


def width(value: str, size: float, weight: str = "regular") -> float:
    font = _font(weight)
    hmtx = font["hmtx"]
    upm = font["head"].unitsPerEm
    return sum(hmtx[_glyph(weight, ch)][0] for ch in value) * size / upm


def wrap(value: str, size: float, max_width: float, max_lines: int, weight: str = "regular") -> list[str]:
    lines: list[str] = []
    current = ""
    for word in value.split():
        candidate = f"{current} {word}" if current else word
        if width(candidate, size, weight) <= max_width:
            current = candidate
            continue
        if not current:
            raise TextError(f"La palabra {word!r} no cabe en {max_width:.0f} px a {size} px")
        lines.append(current)
        current = word
        if width(current, size, weight) > max_width:
            raise TextError(f"La palabra {word!r} no cabe en {max_width:.0f} px a {size} px")
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        raise TextError(
            f"El texto ocupa {len(lines)} líneas y el máximo es {max_lines}: «{value[:40]}…»"
        )
    return lines


def _num(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".") or "0"


def path(value: str, size: float, x: float, y: float, weight: str = "regular", anchor: str = "start") -> str:
    """Devuelve el atributo `d` de un SVG con el texto convertido en trazados."""
    font = _font(weight)
    hmtx = font["hmtx"]
    upm = font["head"].unitsPerEm
    glyphs = font.getGlyphSet()
    scale = size / upm
    total = width(value, size, weight)
    offsets = {"start": 0.0, "middle": -total / 2, "end": -total}
    if anchor not in offsets:
        raise ValueError(f"Anclaje no soportado: {anchor}")
    origin = x + offsets[anchor]

    pen = SVGPathPen(glyphs, ntos=_num)
    cursor = 0.0
    for ch in value:
        name = _glyph(weight, ch)
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, origin + cursor, y)))
        cursor += hmtx[name][0] * scale
    return pen.getCommands()
