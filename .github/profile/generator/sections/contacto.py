"""«Contacto»: invitación a colaborar y un botón por canal (FR-032)."""

from __future__ import annotations

import unicodedata
from pathlib import Path

from .. import assets, readme, style, text
from ..svg import Canvas

NAME = "contacto"
BTN_W, BTN_H = 188, 44
PAD, ICON, GAP = 14, 22, 10


def _slug(value: str) -> str:
    plain = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return "".join(ch if ch.isalnum() else "-" for ch in plain.lower()).strip("-")


def _alt(canal: dict) -> str:
    url = canal["url"]
    return f"{canal['nombre']}: {url.removeprefix('mailto:')}" if url.startswith("mailto:") else canal["nombre"]


def _button(canal: dict) -> Canvas:
    label = canal["nombre"]
    if text.width(label, 14, "bold") > BTN_W - 2 * PAD - ICON - GAP:
        raise text.TextError(f"El nombre del canal «{label}» no cabe en su botón")
    c = Canvas(BTN_W, BTN_H, _alt(canal))
    c.card(0.5, 0.5, BTN_W - 1, BTN_H - 1)
    c.image(assets.LOGOS / canal["logo"], PAD, (BTN_H - ICON) / 2, ICON, ICON)
    c.text(label, 14, PAD + ICON + GAP, 27, style.TEXT, "bold")
    return c


def render(data: dict, out: Path, placeholders: list[str]) -> str:
    botones = []
    for canal in data["contacto"]:
        filename = f"contacto-{_slug(canal['nombre'])}.svg"
        placeholders += _button(canal).save(out / filename)
        botones.append(readme.card_link(f"{assets.GENERATED_PREFIX}{filename}", canal["url"], _alt(canal), BTN_W))
    return (
        "## 📬 Contacto\n\n"
        "Estoy abierto a colaborar en proyectos de código abierto y a charlar sobre backend. "
        "Escríbeme por el canal que prefieras.\n\n"
        f'<div align="center">\n\n{" ".join(botones)}\n\n</div>'
    )
