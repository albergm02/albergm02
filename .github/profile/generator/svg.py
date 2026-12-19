"""Construcción de los SVG del README.

Todo el contenido va dentro del propio archivo: las imágenes se incrustan en base64 y el
texto se convierte en trazados, porque un SVG usado como <img> no puede cargar recursos
externos.
"""

from __future__ import annotations

import base64
import html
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

    def text(self, value: str, size: float, x, y, fill: str, weight: str = "regular", anchor: str = "start") -> None:
        d = text.path(value, size, x, y, weight=weight, anchor=anchor)
        self._body.append(f'<path d="{d}" fill="{fill}"/>')

    def emoji(self, char: str, x, y, size) -> None:
        """Dibuja un emoji (Twemoji) en la esquina superior izquierda (x, y)."""
        self.image(assets.emoji_path(char), x, y, size, size)

    def image(self, path: Path | str, x, y, w, h) -> None:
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
        data = base64.b64encode(p.read_bytes()).decode("ascii")
        self._body.append(
            f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" '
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
