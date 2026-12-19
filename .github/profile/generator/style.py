"""Paleta y medidas comunes del generador (constitución v2.0.0, principio VI).

Cada valor se define una sola vez: el resto del generador lo importa de aquí.
"""

from __future__ import annotations

BG = "#0D1117"
CARD = "#161B22"
BORDER = "#30363D"
ORANGE = "#FF9F5A"
GOLD = "#FFC857"
TEXT = "#E6EDF3"

WIDE_WIDTH = 846
NARROW_WIDTH = 300
CARD_RADIUS = 10
CARD_BORDER_WIDTH = 1
MIN_TEXT_PX = 12
# En la variante estrecha la imagen se reduce hasta ~0,9: 14 px de diseño siguen por encima de 12 px.
MIN_TEXT_PX_NARROW = 14

# Variante estrecha, usada con <source media> (móvil y tabletas).
NARROW_MEDIA = "(max-width: 540px), (min-width: 768px) and (max-width: 1100px)"

MAX_IMAGE_BYTES = 500 * 1024
MAX_VISIT_BYTES = 2 * 1024 * 1024

MIN_CONTRAST = 4.5

# Pares texto/fondo que aparecen dentro de las imágenes: (texto, fondo).
TEXT_PAIRS = [
    (TEXT, BG),
    (TEXT, CARD),
    (ORANGE, BG),
    (ORANGE, CARD),
    (GOLD, BG),
    (GOLD, CARD),
]


def _channel(value: int) -> float:
    c = value / 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)
