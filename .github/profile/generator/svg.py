"""Construcción de los SVG del README.

Todo el contenido va dentro del propio archivo: las imágenes se incrustan en base64 y el
texto se convierte en trazados, porque un SVG usado como <img> no puede cargar recursos
externos.
"""

from __future__ import annotations

import base64
import html
import math
from pathlib import Path

from . import assets, style, text

MIME = {".webp": "image/webp", ".png": "image/png", ".svg": "image/svg+xml"}


class Canvas:
    def __init__(self, width: int, height: int, label: str) -> None:
        self.width = width
        self.height = height
        self.label = label
        self.placeholders: list[str] = []
        self._body: list[str] = []
        self._defs: list[str] = []
        self._ids = 0

    def _next_id(self, prefix: str) -> str:
        self._ids += 1
        return f"{prefix}-{self._ids}"

    def rect(self, x, y, w, h, fill, stroke=None, stroke_width=0, radius=0, dash=None) -> None:
        attrs = f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"'
        if stroke:
            attrs += f' stroke="{stroke}" stroke-width="{stroke_width}"'
        if dash:
            attrs += f' stroke-dasharray="{dash}"'
        self._body.append(f"<rect {attrs}/>")

    def card(self, x, y, w, h) -> None:
        self.rect(
            x, y, w, h, style.CARD,
            stroke=style.BORDER, stroke_width=style.CARD_BORDER_WIDTH, radius=style.CARD_RADIUS,
        )

    def circle(self, cx, cy, r, fill="none", stroke=None, stroke_width=0) -> None:
        attrs = f'cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"'
        if stroke:
            attrs += f' stroke="{stroke}" stroke-width="{stroke_width}"'
        self._body.append(f"<circle {attrs}/>")

    def arc(self, cx, cy, r, start_deg, end_deg, stroke, width, linecap="butt") -> None:
        """Arco de circunferencia en sentido horario. 0° es la derecha; -90° es arriba."""
        def point(deg):
            return cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))

        (x1, y1), (x2, y2) = point(start_deg), point(end_deg)
        large = 1 if end_deg - start_deg > 180 else 0
        self._body.append(
            f'<path d="M{x1:.2f} {y1:.2f}A{r} {r} 0 {large} 1 {x2:.2f} {y2:.2f}" fill="none" '
            f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="{linecap}"/>'
        )

    def ring(self, cx, cy, r, width, fraction, track, color) -> None:
        """Anillo de progreso: pista completa y arco desde arriba que cubre `fraction`."""
        self.circle(cx, cy, r, stroke=track, stroke_width=width)
        if fraction > 0:
            self.arc(cx, cy, r, -90, -90 + 360 * min(fraction, 0.9999), color, width, "round")

    def donut(self, cx, cy, r, width, fractions: list[float], colors: list[str], gap_deg=2.0) -> None:
        start = -90.0
        for fraction, color in zip(fractions, colors):
            if fraction <= 0:
                continue
            if fraction >= 0.999:
                self.circle(cx, cy, r, stroke=color, stroke_width=width)
                return
            end = start + 360 * fraction
            self.arc(cx, cy, r, start + gap_deg / 2, end - gap_deg / 2, color, width)
            start = end

    def gradient(self, colors: list[str], x1=0, y1=0, x2=1, y2=0, opacities: list[float] | None = None) -> str:
        """Define un degradado con id único y devuelve la referencia para `fill`."""
        gid = self._next_id("grad")
        last = max(len(colors) - 1, 1)
        opacities = opacities or [1.0] * len(colors)
        stops = "".join(
            f'<stop offset="{i / last:.2f}" stop-color="{c}" stop-opacity="{o}"/>'
            for i, (c, o) in enumerate(zip(colors, opacities))
        )
        self._defs.append(
            f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stops}</linearGradient>'
        )
        return f"url(#{gid})"

    def text(self, value: str, size: float, x, y, fill: str, weight: str = "regular", anchor: str = "start",
             outline: str | None = None) -> None:
        """Texto como trazados. `outline` añade un contorno por detrás para leerse sobre ilustraciones."""
        d = text.path(value, size, x, y, weight=weight, anchor=anchor)
        extra = (
            f' stroke="{outline}" stroke-width="{max(3.0, size / 8):.1f}" stroke-linejoin="round" paint-order="stroke"'
            if outline else ""
        )
        self._body.append(f'<path d="{d}" fill="{fill}"{extra}/>')

    def emoji(self, char: str, x, y, size) -> None:
        """Dibuja un emoji (Twemoji) en la esquina superior izquierda (x, y)."""
        self.image(assets.emoji_path(char), x, y, size, size)

    def image(self, path: Path | str, x, y, w, h, radius: float = 0) -> None:
        """Incrusta un archivo. Si falta, deja un panel provisional y lo registra."""
        p = Path(path)
        if not p.exists():
            self.placeholders.append(p.name)
            self.rect(
                x, y, w, h, style.CARD,
                stroke=style.ORANGE, stroke_width=2, radius=style.CARD_RADIUS, dash="8 6",
            )
            return
        mime = MIME.get(p.suffix.lower())
        if mime is None:
            raise ValueError(f"Formato de imagen no soportado: {p.name}")
        raw = p.read_bytes()
        if p.suffix.lower() == ".svg":
            # git en Windows convierte los SVG a CRLF al hacer checkout: sin esto, el resultado
            # dependería del sistema y --check daría falsos «desactualizado».
            raw = raw.replace(b"\r\n", b"\n")
        data = base64.b64encode(raw).decode("ascii")
        clip = ""
        if radius:
            cid = self._next_id("clip")
            self._defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}"/></clipPath>')
            clip = f' clip-path="url(#{cid})"'
        self._body.append(
            f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"{clip} '
            f'href="data:{mime};base64,{data}"/>'
        )

    def render(self) -> str:
        defs = f"<defs>{''.join(self._defs)}</defs>" if self._defs else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}" role="img">'
            f"<title>{html.escape(self.label)}</title>{defs}{''.join(self._body)}</svg>\n"
        )

    def save(self, path: Path | str) -> list[str]:
        Path(path).write_text(self.render(), encoding="utf-8")
        return self.placeholders
