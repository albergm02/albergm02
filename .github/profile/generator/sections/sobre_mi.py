"""«Sobre mí»: cuadrícula 2×2 de tarjetas con la escena del desarrollador a la derecha (FR-006 a FR-009)."""

from __future__ import annotations

from pathlib import Path

from .. import assets, readme, style, text
from ..svg import Canvas

NAME = "sobre-mi"
PAD = 14
GRID_GAP = 16
SCENE_W = 170
CARD_H_WIDE = 112


def _alt(data: dict) -> str:
    partes = "; ".join(f"{t['titulo']}: {t['descripcion']}" for t in data["tarjetas"])
    return f"Cuatro tarjetas con una ilustración isométrica de un desarrollador con servidores y un gato. {partes}"


def _card(c: Canvas, x: float, y: float, w: float, t: dict, *, icon: int, title: int, desc: int,
          max_lines: int, line_h: int, h: float | None = None) -> float:
    """Dibuja una tarjeta y devuelve su alto. Si se indica `h`, el contenido debe caber en él."""
    text_x = x + PAD + icon + 12
    text_w = x + w - PAD - text_x
    lines = text.wrap(t["descripcion"], desc, text_w, max_lines)
    if text.width(t["titulo"], title, "bold") > text_w - title - 6:
        raise text.TextError(f"El título «{t['titulo']}» no cabe en la tarjeta")
    needed = 16 + title + 10 + len(lines) * line_h + 14
    if h is None:
        h = max(needed, icon + 2 * PAD)
    elif needed > h:
        raise text.TextError(f"La tarjeta «{t['titulo']}» necesita {needed:.0f} px de alto y tiene {h:.0f}")
    c.card(x, y, w, h)
    top = y + (h - icon) / 2
    c.rect(x + PAD, top, icon, icon, style.BG, radius=10)  # baldosa: el fondo de la imagen se funde con ella
    c.image(assets.illustration_path(t["icono"]), x + PAD, top, icon, icon, radius=10)
    base = y + 16 + title
    c.emoji(t["emoji"], text_x, base - title + 1, title)
    c.text(t["titulo"], title, text_x + title + 6, base, style.TEXT, "bold")
    for i, line in enumerate(lines):
        c.text(line, desc, text_x, base + 10 + (i + 1) * line_h - 4, style.TEXT)
    return h


def _wide(data: dict) -> Canvas:
    w = style.WIDE_WIDTH
    h = CARD_H_WIDE * 2 + GRID_GAP
    c = Canvas(w, h, _alt(data))
    grid_w = w - SCENE_W - GRID_GAP
    card_w = (grid_w - GRID_GAP) / 2
    for i, t in enumerate(data["tarjetas"]):
        x = (i % 2) * (card_w + GRID_GAP)
        y = (i // 2) * (CARD_H_WIDE + GRID_GAP)
        _card(c, x, y, card_w, t, icon=56, title=15, desc=style.MIN_TEXT_PX, max_lines=2, line_h=18, h=CARD_H_WIDE)
    top = (h - SCENE_W) / 2
    c.rect(w - SCENE_W, top, SCENE_W, SCENE_W, style.BG, radius=style.CARD_RADIUS)
    c.image(assets.illustration_path("escena-desarrollador"), w - SCENE_W, top, SCENE_W, SCENE_W, radius=style.CARD_RADIUS)
    return c


def _narrow(data: dict) -> Canvas:
    w = style.NARROW_WIDTH
    n = style.MIN_TEXT_PX_NARROW
    # Primera pasada en un lienzo auxiliar para conocer el alto total.
    scratch = Canvas(w, 10, "")
    heights = [_card(scratch, 0, 0, w, t, icon=44, title=n + 1, desc=n, max_lines=4, line_h=18) for t in data["tarjetas"]]
    scene = 190
    h = sum(heights) + GRID_GAP * len(heights) + scene
    c = Canvas(w, h, _alt(data))
    y = 0.0
    for t, ch in zip(data["tarjetas"], heights):
        _card(c, 0, y, w, t, icon=44, title=n + 1, desc=n, max_lines=4, line_h=18, h=ch)
        y += ch + GRID_GAP
    c.rect((w - scene) / 2, y, scene, scene, style.BG, radius=style.CARD_RADIUS)
    c.image(assets.illustration_path("escena-desarrollador"), (w - scene) / 2, y, scene, scene, radius=style.CARD_RADIUS)
    return c


def render(data: dict, out: Path, placeholders: list[str]) -> str:
    for filename, canvas in (("sobre-mi-ancho.svg", _wide(data)), ("sobre-mi-estrecho.svg", _narrow(data))):
        placeholders += canvas.save(out / filename)
    picture = readme.picture(
        f"{assets.GENERATED_PREFIX}sobre-mi-ancho.svg", f"{assets.GENERATED_PREFIX}sobre-mi-estrecho.svg", _alt(data)
    )
    web = data["perfil"]["web"]
    resumen = "\n".join(f"- {t['emoji']} **{t['titulo']}**: {t['descripcion']}" for t in data["tarjetas"])
    return (
        f"## 👋 Sobre mí\n\n<div align=\"center\">\n\n{picture}\n\n</div>\n\n"
        f"🌐 Mi web: [{web.removeprefix('https://').rstrip('/')}]({web})\n\n"
        f"{readme.details('Ver esta sección en texto', resumen)}"
    )
