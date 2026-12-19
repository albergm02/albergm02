"""Hero: banner nocturno con Salamanca y el escritorio, nombre en degradado y píldora (FR-001 a FR-003)."""

from __future__ import annotations

from pathlib import Path

from .. import assets, readme, style, text
from ..svg import Canvas

NAME = "hero"
WIDE_H = 238  # dos imágenes 16:9 de 423 px de ancho
PAD = 12
EMOJI = 14
GAP = 5


def _pill_blocks(p: dict) -> list[tuple[str, str]]:
    return [(b["emoji"], b["texto"]) for b in p["pildora"]]


def _label(p: dict) -> str:
    etiquetas = ", ".join(t for _, t in _pill_blocks(p))
    return (
        "Banner con el casco histórico de Salamanca de noche y un escritorio de desarrollador. "
        f"{p['saludo']} {p['nombre_banner']} {p['subtitulo']}. Etiquetas: {etiquetas}."
    )


def _greeting(c: Canvas, p: dict, cx: float, y: float, size: int, outline: str | None = None) -> None:
    """«✨ ¡HOLA, SOY ✨» centrado en cx, con y como línea base."""
    w = text.width(p["saludo"], size, "bold")
    total = size + GAP + w + GAP + size
    x = cx - total / 2
    c.emoji("✨", x, y - size + 2, size)
    c.text(p["saludo"], size, x + size + GAP, y, style.TEXT, "bold", outline=outline)
    c.emoji("✨", x + size + GAP + w + GAP, y - size + 2, size)


def _fit(value: str, size: int, weight: str, max_width: float, what: str) -> None:
    if text.width(value, size, weight) > max_width:
        raise text.TextError(f"{what} no cabe en {max_width:.0f} px a {size} px: «{value}»")


def _wide(p: dict) -> Canvas:
    w, h = style.WIDE_WIDTH, WIDE_H
    c = Canvas(w, h, _label(p))
    c.rect(0, 0, w, h, style.BG)
    half = w / 2
    c.image(assets.illustration_path("banner-salamanca"), 0, 0, half, h)
    c.image(assets.illustration_path("banner-escritorio"), half, 0, half, h)
    scrim = c.gradient([style.BG, style.BG, style.BG], opacities=[0, 0.5, 0.5])
    c.rect(230, 0, w - 230, h, scrim)

    cx = 560
    _greeting(c, p, cx, 70, 20, style.BG)
    _fit(p["nombre_banner"], 44, "bold", 470, "El nombre del banner")
    c.text(p["nombre_banner"], 44, cx, 124, c.gradient([style.ORANGE, style.GOLD]), "bold", "middle", outline=style.BG)
    sub = text.wrap(p["subtitulo"], 14, 500, 1)[0]
    c.text(sub, 14, cx, 154, style.TEXT, "regular", "middle", outline=style.BG)

    blocks = _pill_blocks(p)
    widths = [PAD + EMOJI + GAP + text.width(t, 12, "bold") + PAD for _, t in blocks]
    total = sum(widths)
    if total > 510:
        raise text.TextError(f"La píldora del hero mide {total:.0f} px y el máximo es 510 px")
    x0, y0, ph = cx - total / 2, 172, 34
    c.rect(x0, y0, total, ph, style.CARD, stroke=style.BORDER, stroke_width=1, radius=ph / 2)
    x = x0
    for i, ((emoji, label), bw) in enumerate(zip(blocks, widths)):
        if i:
            c.rect(x, y0 + 8, 1, ph - 16, style.BORDER)
        c.emoji(emoji, x + PAD, y0 + (ph - EMOJI) / 2, EMOJI)
        c.text(label, 12, x + PAD + EMOJI + GAP, y0 + 21, style.TEXT, "bold")
        x += bw
    return c


def _narrow(p: dict) -> Canvas:
    w = style.NARROW_WIDTH
    img_h = 84
    sub = text.wrap(p["subtitulo"], style.MIN_TEXT_PX_NARROW, w - 24, 3)
    rows = _pill_blocks(p)
    row_h = 30
    sub_y = 182
    pill_y = sub_y + (len(sub) - 1) * 19 + 20
    h = pill_y + row_h * len(rows) + 16
    c = Canvas(w, h, _label(p))
    c.rect(0, 0, w, h, style.BG)
    c.image(assets.illustration_path("banner-salamanca"), 0, 0, w / 2, img_h)
    c.image(assets.illustration_path("banner-escritorio"), w / 2, 0, w / 2, img_h)
    c.rect(0, img_h - 36, w, 36, c.gradient([style.BG, style.BG], 0, 0, 0, 1, opacities=[0, 1]))

    cx = w / 2
    _greeting(c, p, cx, 118, style.MIN_TEXT_PX_NARROW + 2)
    _fit(p["nombre_banner"], 26, "bold", w - 24, "El nombre del banner")
    c.text(p["nombre_banner"], 26, cx, 154, c.gradient([style.ORANGE, style.GOLD]), "bold", "middle")
    for i, line in enumerate(sub):
        c.text(line, style.MIN_TEXT_PX_NARROW, cx, sub_y + i * 19, style.TEXT, "regular", "middle")

    c.rect(12, pill_y, w - 24, row_h * len(rows), style.CARD, stroke=style.BORDER, stroke_width=1, radius=12)
    for i, (emoji, label) in enumerate(rows):
        top = pill_y + i * row_h
        if i:
            c.rect(24, top, w - 48, 1, style.BORDER)
        tw = text.width(label, style.MIN_TEXT_PX_NARROW, "bold")
        if EMOJI + GAP + tw > w - 48:
            raise text.TextError(f"«{label}» no cabe en la píldora estrecha del hero")
        x = cx - (EMOJI + GAP + tw) / 2
        c.emoji(emoji, x, top + (row_h - EMOJI) / 2, EMOJI)
        c.text(label, style.MIN_TEXT_PX_NARROW, x + EMOJI + GAP, top + 20, style.TEXT, "bold")
    return c


def render(data: dict, out: Path, placeholders: list[str]) -> str:
    p = data["perfil"]
    for filename, canvas in (("hero-ancho.svg", _wide(p)), ("hero-estrecho.svg", _narrow(p))):
        placeholders += canvas.save(out / filename)

    canales = {c["nombre"]: c["url"] for c in data["contacto"]}
    enlaces = [f"[Web]({p['web']})"]
    for nombre in ("LinkedIn", "Correo"):
        if nombre in canales:
            enlaces.append(f"[{nombre}]({canales[nombre]})")
    linea = f"{p['rol']} en {p['empresa']} · {p['ciudad']} · " + " · ".join(enlaces)
    picture = readme.picture(
        f"{assets.GENERATED_PREFIX}hero-ancho.svg", f"{assets.GENERATED_PREFIX}hero-estrecho.svg", _label(p)
    )
    return f'<div align="center">\n\n{picture}\n\n# {p["nombre"]}\n\n{linea}\n\n</div>'
