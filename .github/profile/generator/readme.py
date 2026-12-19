"""Escritura de bloques generados en el README y plantillas HTML permitidas.

Solo se usa el HTML que GitHub conserva (constitución, principio I). Los enlaces son
Markdown, nunca etiquetas <a>.
"""

from __future__ import annotations

from html import escape

from . import style


class ReadmeError(ValueError):
    """El README no tiene los marcadores necesarios para escribir un bloque."""


def _start(name: str) -> str:
    return f"<!-- perfil:{name}:inicio -->"


def _end(name: str) -> str:
    return f"<!-- perfil:{name}:fin -->"


def replace_block(readme: str, name: str, body: str) -> str:
    start, end = _start(name), _end(name)
    if readme.count(start) != 1 or readme.count(end) != 1:
        raise ReadmeError(f"El README necesita exactamente un marcador de inicio y otro de fin para «{name}»")
    before, rest = readme.split(start, 1)
    _, after = rest.split(end, 1)
    return f"{before}{start}\n{body.strip()}\n{end}{after}"


def picture(wide_src: str, narrow_src: str, alt: str) -> str:
    """Imagen de sección con variante estrecha para móvil y tabletas."""
    return (
        "<picture>\n"
        f'  <source media="{style.NARROW_MEDIA}" srcset="{escape(narrow_src)}">\n'
        f'  <img src="{escape(wide_src)}" width="100%" alt="{escape(alt, quote=True)}">\n'
        "</picture>"
    )


def card_link(src: str, url: str, alt: str, width: int = 410) -> str:
    """Imagen clicable. El enlace es Markdown, no una etiqueta <a>."""
    return f'[<img src="{escape(src)}" width="{width}" alt="{escape(alt, quote=True)}">]({url})'


def details(summary: str, body: str) -> str:
    """Bloque plegable. Deja líneas en blanco porque GitHub necesita Markdown dentro."""
    return f"<details>\n<summary>{escape(summary)}</summary>\n\n{body.strip()}\n\n</details>"
