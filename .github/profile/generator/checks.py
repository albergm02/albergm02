"""Validaciones de `build.py --check` (contracts/readme-and-generator.md, «Qué valida --check»).

Cada función devuelve una lista de errores en español. Lista vacía significa que pasa.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, Iterable
from urllib.parse import urlparse

from . import style

# HTML que GitHub conserva y que la constitución permite (principio I).
ALLOWED_TAGS = {
    "p", "div", "img", "picture", "source", "details", "summary",
    "kbd", "sub", "sup", "br", "table", "tr", "td", "th",
}
EXTERNAL_IMAGE_HOSTS = {"github.com", "raw.githubusercontent.com", "img.shields.io"}

COMMENT = re.compile(r"<!--.*?-->", re.S)
TAG = re.compile(r"<\s*/?\s*([A-Za-z][A-Za-z0-9]*)\b[^>]*>")
FORBIDDEN_ATTR = re.compile(r"\s(?:style|class)\s*=|\son[a-z]+\s*=", re.I)
IMG = re.compile(r"<img\b([^>]*)>", re.I)
SOURCE = re.compile(r"<source\b([^>]*)>", re.I)
MD_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)")
PICTURE = re.compile(r"<picture\b.*?</picture>", re.S | re.I)
HEADING = re.compile(r"^(#{1,6})\s+\S", re.M)
ATTR = re.compile(r"""([A-Za-z_:][-\w:.]*)\s*=\s*(?:"([^"]*)"|'([^']*)')""")

Resolver = Callable[[str], "Path | None"]


def strip_comments(md: str) -> str:
    return COMMENT.sub("", md)


def strip_code(md: str) -> str:
    """Quita los bloques de código: lo que hay dentro no se publica como HTML."""
    out: list[str] = []
    in_fence = False
    for line in md.splitlines():
        if line.strip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def _attrs(raw: str) -> dict[str, str]:
    """Atributos de una etiqueta, con comillas dobles o simples, en minúsculas."""
    return {m.group(1).lower(): (m.group(2) if m.group(2) is not None else m.group(3) or "")
            for m in ATTR.finditer(raw)}


def check_tags(body: str) -> list[str]:
    errors = []
    for m in TAG.finditer(body):
        name = m.group(1).lower()
        if name not in ALLOWED_TAGS:
            errors.append(f"HTML no permitido por GitHub o por la constitución: <{name}>")
    if FORBIDDEN_ATTR.search(body):
        errors.append("Hay atributos style, class o de evento, que GitHub elimina")
    return errors


def check_headings(body: str) -> list[str]:
    levels = [len(m.group(1)) for m in HEADING.finditer(body)]
    errors = []
    h1 = levels.count(1)
    if h1 != 1:
        errors.append(f"Debe haber exactamente un H1 y hay {h1}")
    previous = 0
    for level in levels:
        if previous and level > previous + 1:
            errors.append(f"Salto de encabezado de H{previous} a H{level}")
        previous = level
    return errors


def _image_refs(body: str) -> tuple[list[tuple[str | None, str | None]], list[str]]:
    """Devuelve (src, alt) de cada <img> y de Markdown, y los src de <source>.

    <source> no lleva alt: el texto alternativo va en su <img> de respaldo.
    """
    with_alt: list[tuple[str | None, str | None]] = []
    sources: list[str] = []
    for m in IMG.finditer(body):
        attrs = _attrs(m.group(1))
        with_alt.append((attrs.get("src"), attrs.get("alt")))
    for m in SOURCE.finditer(body):
        attrs = _attrs(m.group(1))
        for candidate in attrs.get("srcset", "").split(","):
            parts = candidate.split()
            if parts:
                sources.append(parts[0])
    for m in MD_IMAGE.finditer(body):
        with_alt.append((m.group(2), m.group(1)))
    return with_alt, sources


def _visit_bytes(body: str, resolve: Resolver) -> int:
    """Peso que descarga una visita: de cada <picture> solo cuenta la variante más pesada."""

    def size(src: str | None) -> int:
        if not src or src.startswith(("http://", "https://")):
            return 0
        path = resolve(src)
        return Path(path).stat().st_size if path and Path(path).exists() else 0

    total = 0
    for m in PICTURE.finditer(body):
        with_alt, sources = _image_refs(m.group(0))
        total += max([size(s) for s, _ in with_alt] + [size(s) for s in sources] + [0])
    with_alt, sources = _image_refs(PICTURE.sub("", body))
    total += sum(size(s) for s in {s for s, _ in with_alt} | set(sources))
    return total


def check_images(body: str, resolve: Resolver) -> list[str]:
    errors = []
    with_alt, sources = _image_refs(body)
    for src, alt in with_alt:
        if alt is None:
            errors.append(f"Imagen sin atributo alt: {src}")
        elif not alt.strip():
            errors.append(f"Imagen sin texto alternativo: {src}")
    for src in [s for s, _ in with_alt] + sources:
        if not src:
            errors.append("Imagen sin src")
            continue
        if src.startswith(("http://", "https://")):
            host = urlparse(src).hostname or ""
            if host not in EXTERNAL_IMAGE_HOSTS:
                errors.append(f"Imagen de un servicio no permitido: {host}")
            continue
        path = resolve(src)
        if path is None or not Path(path).exists():
            errors.append(f"No existe la imagen {src}")
            continue
        size = Path(path).stat().st_size
        if size >= style.MAX_IMAGE_BYTES:
            errors.append(f"{src} pesa {size / 1024:.0f} KB; el máximo es de menos de 500 KB")
    total = _visit_bytes(body, resolve)
    if total > style.MAX_VISIT_BYTES:
        errors.append(f"Las imágenes de una visita pesan {total / 1024 / 1024:.1f} MB; el máximo es 2 MB")
    return errors


def check_placeholders(names: Iterable[str]) -> list[str]:
    return [f"Queda una ilustración provisional sin sustituir: {n}" for n in names]


def run(readme: str, resolve: Resolver, placeholders: Iterable[str] = ()) -> list[str]:
    body = strip_code(strip_comments(readme))
    errors: list[str] = []
    errors += check_tags(body)
    errors += check_headings(body)
    errors += check_images(body, resolve)
    errors += check_placeholders(placeholders)
    return list(dict.fromkeys(errors))  # sin repetidos, en el orden en que aparecen
