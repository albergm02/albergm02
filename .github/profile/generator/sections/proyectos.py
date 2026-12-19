"""Proyectos destacados: una tarjeta enlazada por repositorio (FR-031)."""

from __future__ import annotations

from pathlib import Path

from .. import assets, readme, style, text
from ..svg import Canvas

NAME = "proyectos"
W, H = 410, 112
PAD = 14


def _alt(p: dict) -> str:
    return f"{p['nombre']}: {p['descripcion']}"


def _card(p: dict) -> Canvas:
    c = Canvas(W, H, _alt(p))
    c.card(0.5, 0.5, W - 1, H - 1)
    if text.width(p["nombre"], 16, "bold") > W - 2 * PAD:
        raise text.TextError(f"El nombre «{p['nombre']}» no cabe en su tarjeta")
    c.text(p["nombre"], 16, PAD, 32, style.TEXT, "bold")
    for i, line in enumerate(text.wrap(p["descripcion"], 13, W - 2 * PAD, 2)):
        c.text(line, 13, PAD, 56 + i * 18, style.TEXT)
    c.text("Ver repositorio →", 12, PAD, H - 16, style.ORANGE, "bold")
    return c


def render(data: dict, out: Path, placeholders: list[str]) -> str:
    enlaces = []
    for p in data["proyectos"]:
        filename = f"proyecto-{assets.slug(p['nombre'])}.svg"
        placeholders += _card(p).save(out / filename)
        enlaces.append(readme.card_link(f"{assets.GENERATED_PREFIX}{filename}", p["url"], _alt(p), W))
    filas = ["\n".join(enlaces[i:i + 2]) for i in range(0, len(enlaces), 2)]
    cuerpo = "\n\n".join(filas)
    return f'## 🚀 Proyectos destacados\n\n<div align="center">\n\n{cuerpo}\n\n</div>'
