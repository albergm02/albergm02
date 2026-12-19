"""Stack: cuatro grupos de baldosas con logo y nombre escrito, sin niveles de dominio (FR-010, FR-012, FR-013)."""

from __future__ import annotations

from pathlib import Path

from .. import assets, readme, style, text
from ..svg import Canvas

NAME = "stack"
PAD = 14
TILE_PAD = 10
LOGO = 18
LOGO_GAP = 8
TILE_GAP = 8
HEADER_H = 40  # espacio del título del grupo dentro de la tarjeta


def _tile_w(label: str, size: int) -> float:
    return TILE_PAD + LOGO + LOGO_GAP + text.width(label, size, "bold") + TILE_PAD


def _flow(c: Canvas, x: float, y: float, w: float, tiles: list[dict], size: int) -> float:
    """Coloca las baldosas de izquierda a derecha con salto de fila. Devuelve el alto ocupado."""
    tile_h = size + 2 * 9 + 2
    cx, cy = x, y
    for t in tiles:
        tw = _tile_w(t["nombre"], size)
        if tw > w:
            raise text.TextError(f"La baldosa «{t['nombre']}» no cabe en {w:.0f} px")
        if cx > x and cx + tw > x + w:
            cx, cy = x, cy + tile_h + TILE_GAP
        c.rect(cx, cy, tw, tile_h, style.BG, stroke=style.BORDER, stroke_width=1, radius=8)
        c.image(assets.LOGOS / t["logo"], cx + TILE_PAD, cy + (tile_h - LOGO) / 2, LOGO, LOGO)
        c.text(t["nombre"], size, cx + TILE_PAD + LOGO + LOGO_GAP, cy + tile_h / 2 + size * 0.36, style.TEXT, "bold")
        cx += tw + TILE_GAP
    return cy + tile_h - y


def _group(c: Canvas, x: float, y: float, w: float, grupo: dict, size: int, h: float | None = None) -> float:
    """Dibuja una tarjeta de grupo y devuelve su alto (o comprueba que cabe en `h`)."""
    scratch = Canvas(1, 1, "")
    needed = HEADER_H + _flow(scratch, 0, 0, w - 2 * PAD, grupo["tecnologias"], size) + PAD
    if h is None:
        h = needed
    elif needed > h:
        raise text.TextError(f"El grupo «{grupo['titulo']}» necesita {needed:.0f} px de alto y tiene {h:.0f}")
    c.card(x, y, w, h)
    c.text(grupo["titulo"], size + 1, x + PAD, y + 14 + size, style.TEXT, "bold")
    _flow(c, x + PAD, y + HEADER_H, w - 2 * PAD, grupo["tecnologias"], size)
    return h


def _alt(data: dict) -> str:
    return "Tecnologías por área. " + " ".join(
        f"{g['titulo']}: {', '.join(t['nombre'] for t in g['tecnologias'])}." for g in data["grupos"]
    )


def _wide(data: dict) -> Canvas:
    w, gap, size = style.WIDE_WIDTH, 16, 13
    left_w = 520
    right_w = w - left_w - gap
    backend, bases, herramientas, metodologia = data["grupos"]
    scratch = Canvas(1, 1, "")
    row1 = max(_group(scratch, 0, 0, left_w, backend, size), _group(scratch, 0, 0, right_w, bases, size))
    row2 = max(_group(scratch, 0, 0, left_w, herramientas, size), _group(scratch, 0, 0, right_w, metodologia, size))
    c = Canvas(w, row1 + gap + row2, _alt(data))
    _group(c, 0, 0, left_w, backend, size, row1)
    _group(c, left_w + gap, 0, right_w, bases, size, row1)
    _group(c, 0, row1 + gap, left_w, herramientas, size, row2)
    _group(c, left_w + gap, row1 + gap, right_w, metodologia, size, row2)
    return c


def _narrow(data: dict) -> Canvas:
    w, gap, size = style.NARROW_WIDTH, 12, style.MIN_TEXT_PX_NARROW
    scratch = Canvas(1, 1, "")
    heights = [_group(scratch, 0, 0, w, g, size) for g in data["grupos"]]
    c = Canvas(w, sum(heights) + gap * (len(heights) - 1), _alt(data))
    y = 0.0
    for g, h in zip(data["grupos"], heights):
        _group(c, 0, y, w, g, size, h)
        y += h + gap
    return c


def render(data: dict, out: Path, placeholders: list[str]) -> str:
    for filename, canvas in (("stack-ancho.svg", _wide(data)), ("stack-estrecho.svg", _narrow(data))):
        placeholders += canvas.save(out / filename)
    picture = readme.picture(
        f"{assets.GENERATED_PREFIX}stack-ancho.svg", f"{assets.GENERATED_PREFIX}stack-estrecho.svg", _alt(data)
    )
    resumen = "\n".join(
        f"- **{g['titulo']}**: {', '.join(t['nombre'] for t in g['tecnologias'])}" for g in data["grupos"]
    )
    return (
        f"## 🧩 Stack tecnológico\n\n<div align=\"center\">\n\n{picture}\n\n</div>\n\n"
        f"{readme.details('Ver esta sección en texto', resumen)}"
    )
