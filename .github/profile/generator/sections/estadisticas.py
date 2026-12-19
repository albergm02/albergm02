"""Estadísticas: tres tarjetas con datos públicos reales (FR-014 a FR-018).

Estadísticas generales con anillo de nivel, lenguajes en un donut y el Activity Board, que presenta
las contribuciones de las últimas 16 semanas como una máquina arcade.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from .. import assets, readme, stats as stats_mod, style, text
from ..svg import Canvas

NAME = "estadisticas"
CARD_H = 244
PAD = 16
CONTENT_Y = 72  # los títulos ocupan hasta aquí
TITLE_LANGUAGES = "Lenguajes en mis repos públicos"
LANG_COLORS = [style.ORANGE, style.GOLD, "#5BB0A5", "#6C8EBF", "#B07CC6", "#8B949E"]
LEVEL_COLORS = [style.BORDER, "#6B3E22", "#A8572A", "#E07A3A", style.ORANGE]


def _n(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _date_es(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day:02d}/{d.month:02d}/{d.year}"


def _fit(value: str, size: float, weight: str, max_width: float) -> str:
    if text.width(value, size, weight) > max_width:
        raise text.TextError(f"«{value}» no cabe en {max_width:.0f} px a {size} px")
    return value


def _header(c: Canvas, x: float, y: float, w: float, size: int, title: str, subtitle: str | None) -> None:
    lines = text.wrap(title, size + 2, w - 2 * PAD, 2, "bold")
    for i, line in enumerate(lines):
        c.text(line, size + 2, x + PAD, y + 30 + i * 20, style.ORANGE, "bold")
    if subtitle and len(lines) == 1:
        c.text(_fit(subtitle, size, "regular", w - 2 * PAD), size, x + PAD, y + 50, style.TEXT)


def _general(c: Canvas, x: float, y: float, w: float, size: int, st: dict) -> None:
    c.card(x, y, w, CARD_H)
    _header(c, x, y, w, size, "Estadísticas generales", "Datos públicos de GitHub")
    inner = w - 2 * PAD
    rows = [("Commits totales", st["commits"]), ("Pull requests", st["prs"]), ("Repos con contribuciones", st["repos_contribuidos"])]
    for i, (label, value) in enumerate(rows):
        by = y + CONTENT_Y + 8 + i * 25
        _fit(f"{label}  {_n(value)}", size + 1, "bold", inner)
        c.text(label, size, x + PAD, by, style.TEXT)
        c.text(_n(value), size + 1, x + w - PAD, by, style.TEXT, "bold", "end")
    cx, cy, r = x + PAD + 34, y + 172, 30
    c.ring(cx, cy, r, 8, st["progreso"], style.BORDER, style.ORANGE)
    c.text(str(st["nivel"]), 24, cx, cy + 8, style.TEXT, "bold", "middle")
    tx = x + PAD + 68 + 14
    room = x + w - PAD - tx
    c.text(_fit(f"Nivel {st['nivel']}", size + 2, "bold", room), size + 2, tx, cy - 10, style.TEXT, "bold")
    c.text(_fit(f"{_n(st['experiencia'])} de {_n(st['siguiente_nivel'])} puntos", size, "regular", room), size, tx, cy + 9, style.TEXT)
    pct = f"{round(st['progreso'] * 100)} % hacia el nivel {st['nivel'] + 1}"
    c.text(_fit(pct, size, "regular", room), size, tx, cy + 27, style.TEXT)
    c.text(_fit(f"Actualizado el {_date_es(st['actualizado'])}", size, "regular", inner), size, x + PAD, y + CARD_H - 14, style.TEXT)


def _languages(c: Canvas, x: float, y: float, w: float, size: int, st: dict) -> None:
    c.card(x, y, w, CARD_H)
    _header(c, x, y, w, size, TITLE_LANGUAGES, None)
    langs = st["lenguajes"]
    if not langs:
        c.text("Sin código público todavía", size, x + PAD, y + CONTENT_Y + 30, style.TEXT)
        return
    cx, cy = x + PAD + 47, y + 150
    c.donut(cx, cy, 40, 14, [item["porcentaje"] / 100 for item in langs], LANG_COLORS)
    lx = x + PAD + 94 + 10
    for i, item in enumerate(langs):
        ry = cy - 56 + i * 22 + 12
        c.rect(lx, ry - 9, 10, 10, LANG_COLORS[i], radius=2)
        name_x = lx + 16
        room = x + w - PAD - name_x
        pct = f"{item['porcentaje']} %"
        _fit(f"{item['nombre']}  {pct}", size, "regular", room)
        c.text(item["nombre"], size, name_x, ry, style.TEXT)
        c.text(pct, size, x + w - PAD, ry, style.TEXT, "bold", "end")


def _board(c: Canvas, x: float, y: float, w: float, size: int, st: dict) -> None:
    c.card(x, y, w, CARD_H)
    _header(c, x, y, w, size, "Activity Board", "Últimas 16 semanas")
    mid = x + w / 2
    cab_w, top = 198, y + 62
    c.rect(mid - cab_w / 2, top, cab_w, 152, style.BG, stroke=style.BORDER, stroke_width=1, radius=8)
    c.rect(mid - 91, top + 6, 182, 16, c.gradient([style.ORANGE, style.GOLD]), radius=4)
    for i in range(3):
        c.circle(mid - 70 + i * 14, top + 14, 3, style.BG)
    sx, sy = mid - 91, top + 28
    c.rect(sx, sy, 182, 88, style.CARD, stroke=style.BORDER, stroke_width=1, radius=4)

    days = st["dias"]
    levels = stats_mod.intensity_levels(days)
    if days:
        first = date.fromisoformat(days[0][0])
        gx, gy = sx + (182 - 174) / 2, sy + (88 - 75) / 2
        for (iso, _), lvl in zip(days, levels):
            d = date.fromisoformat(iso)
            col, row = (d - first).days // 7, d.weekday()
            c.rect(gx + col * 11, gy + row * 11, 9, 9, LEVEL_COLORS[lvl], radius=2)
    py = top + 122
    c.circle(mid - 52, py + 12, 9, style.BORDER)
    c.circle(mid - 52, py + 12, 5, style.ORANGE)
    c.circle(mid + 28, py + 12, 6, style.GOLD)
    c.circle(mid + 50, py + 12, 6, style.ORANGE)
    c.text(
        _fit(f"{_n(st['total_anual'])} contribuciones en el último año", size, "regular", w - 2 * PAD),
        size, mid, y + CARD_H - 14, style.TEXT, "regular", "middle",
    )


def _alt(st: dict) -> str:
    langs = ", ".join(f"{l['nombre']} {l['porcentaje']} %" for l in st["lenguajes"]) or "sin código público"
    return (
        f"Estadísticas públicas de GitHub actualizadas el {_date_es(st['actualizado'])}. "
        f"Nivel {st['nivel']} ({_n(st['experiencia'])} puntos): {_n(st['commits'])} commits, {_n(st['prs'])} pull requests "
        f"y {_n(st['repos_contribuidos'])} repos con contribuciones. {TITLE_LANGUAGES}: {langs}. "
        f"Activity Board: {_n(st['total_anual'])} contribuciones en el último año."
    )


def _wide(st: dict) -> Canvas:
    w, gap, size = style.WIDE_WIDTH, 16, 13
    card_w = (w - 2 * gap) / 3
    c = Canvas(w, CARD_H, _alt(st))
    for i, draw in enumerate((_general, _languages, _board)):
        draw(c, i * (card_w + gap), 0, card_w, size, st)
    return c


def _narrow(st: dict) -> Canvas:
    w, gap, size = style.NARROW_WIDTH, 12, style.MIN_TEXT_PX_NARROW
    c = Canvas(w, 3 * CARD_H + 2 * gap, _alt(st))
    for i, draw in enumerate((_general, _languages, _board)):
        draw(c, 0, i * (CARD_H + gap), w, size, st)
    return c


def render(data: dict, out: Path, placeholders: list[str]) -> str:
    st = data["stats"]
    for filename, canvas in (("estadisticas-ancho.svg", _wide(st)), ("estadisticas-estrecho.svg", _narrow(st))):
        placeholders += canvas.save(out / filename)
    picture = readme.picture(
        f"{assets.GENERATED_PREFIX}estadisticas-ancho.svg", f"{assets.GENERATED_PREFIX}estadisticas-estrecho.svg", _alt(st)
    )
    langs = ", ".join(f"{l['nombre']} {l['porcentaje']} %" for l in st["lenguajes"]) or "sin código público todavía"
    resumen = (
        f"- **Nivel {st['nivel']}**: {_n(st['experiencia'])} puntos de {_n(st['siguiente_nivel'])} para el nivel {st['nivel'] + 1}.\n"
        f"- **Commits**: {_n(st['commits'])}. **Pull requests**: {_n(st['prs'])}. **Repos con contribuciones**: {_n(st['repos_contribuidos'])}.\n"
        f"- **{TITLE_LANGUAGES}**: {langs}.\n"
        f"- **Contribuciones en el último año**: {_n(st['total_anual'])}."
    )
    regla = (
        "Solo cuenta actividad pública de GitHub. Los puntos son `commits + pull requests`. "
        "El nivel es la parte entera de `√(puntos / 10)`, así que el nivel N empieza en `10·N²` puntos. "
        "El anillo muestra el avance hacia el siguiente nivel."
    )
    return (
        f"## 📊 Estadísticas de GitHub\n\n<div align=\"center\">\n\n{picture}\n\n</div>\n\n"
        f"Datos públicos de mi cuenta, actualizados el {_date_es(st['actualizado'])}.\n\n"
        f"{readme.details('Ver esta sección en texto y cómo se calcula el nivel', resumen + chr(10) + chr(10) + regla)}"
    )
