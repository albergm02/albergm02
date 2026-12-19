"""Lectura y validación de content.toml (data-model.md, entidad «Perfil»).

Los errores están en español y nombran el campo que hay que corregir.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

from . import assets

USUARIO = "albergm02"
PERFIL_TEXT_FIELDS = ("nombre", "saludo", "nombre_banner", "subtitulo", "rol", "empresa", "ciudad")
PERFIL_REQUIRED = ("usuario", "web", "pildora") + PERFIL_TEXT_FIELDS
PILDORA_BLOCKS = 3
TARJETAS = 4
CANALES = 4
GRUPOS = ("Backend", "Bases de datos", "Herramientas", "Metodología")
REPO_URL = "https://github.com/" + USUARIO + "/"


class ContentError(ValueError):
    """content.toml no existe, no es TOML válido o incumple el modelo de datos."""


def load(path: Path | str) -> dict:
    path = Path(path)
    if not path.exists():
        raise ContentError(f"Falta el archivo {path}")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ContentError(f"{path.name} no es TOML válido: {exc}") from exc
    validate(data)
    return data


def _is_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: dict) -> dict:
    perfil = data.get("perfil")
    if not isinstance(perfil, dict):
        raise ContentError("Falta la tabla [perfil] en content.toml")

    missing = [campo for campo in PERFIL_REQUIRED if campo not in perfil]
    if missing:
        raise ContentError("perfil: faltan los campos " + ", ".join(missing))

    for campo in PERFIL_TEXT_FIELDS:
        if not _is_text(perfil[campo]):
            raise ContentError(f"perfil.{campo} debe ser texto no vacío")

    if perfil["usuario"] != USUARIO:
        raise ContentError(f"perfil.usuario debe ser «{USUARIO}»")

    if not _is_text(perfil["web"]) or not perfil["web"].startswith("https://"):
        raise ContentError("perfil.web debe empezar por https://")

    pildora = perfil["pildora"]
    if not isinstance(pildora, list) or len(pildora) != PILDORA_BLOCKS:
        raise ContentError(f"perfil.pildora debe tener exactamente {PILDORA_BLOCKS} bloques")
    for i, bloque in enumerate(pildora, start=1):
        if not isinstance(bloque, dict) or not (_is_text(bloque.get("texto")) and _is_text(bloque.get("emoji"))):
            raise ContentError(f"perfil.pildora[{i}] necesita los campos texto y emoji")

    validate_tarjetas(data)
    validate_contacto(data)
    validate_grupos(data)
    validate_proyectos(data)
    return data


def validate_tarjetas(data: dict) -> None:
    """data-model.md, «Tarjeta de presentación»: exactamente 4 con titulo, emoji, descripcion e icono."""
    tarjetas = data.get("tarjetas")
    if not isinstance(tarjetas, list) or len(tarjetas) != TARJETAS:
        raise ContentError(f"Debe haber exactamente {TARJETAS} tarjetas [[tarjetas]]")
    for i, t in enumerate(tarjetas, start=1):
        for campo in ("titulo", "emoji", "descripcion", "icono"):
            if not isinstance(t, dict) or not _is_text(t.get(campo)):
                raise ContentError(f"tarjetas[{i}].{campo} debe ser texto no vacío")
        try:
            assets.emoji_path(t["emoji"])
            assets.illustration_path(t["icono"])
        except ValueError as exc:
            raise ContentError(f"tarjetas[{i}]: {exc}") from exc


def validate_contacto(data: dict) -> None:
    """data-model.md, «Canal de contacto»: 4 canales con nombre, url (https o mailto) y logo existente."""
    canales = data.get("contacto")
    if not isinstance(canales, list) or len(canales) != CANALES:
        raise ContentError(f"Debe haber exactamente {CANALES} canales [[contacto]]")
    nombres = set()
    for i, c in enumerate(canales, start=1):
        for campo in ("nombre", "url", "logo"):
            if not isinstance(c, dict) or not _is_text(c.get(campo)):
                raise ContentError(f"contacto[{i}].{campo} debe ser texto no vacío")
        if c["nombre"] in nombres:
            raise ContentError(f"contacto[{i}].nombre repetido: {c['nombre']}")
        nombres.add(c["nombre"])
        if not c["url"].startswith(("https://", "mailto:")):
            raise ContentError(f"contacto[{i}].url debe empezar por https:// o mailto:")
        if not (assets.LOGOS / c["logo"]).exists():
            raise ContentError(f"contacto[{i}].logo: no existe .github/assets/logos/{c['logo']}")


def validate_grupos(data: dict) -> None:
    """data-model.md, «Grupo y tecnología»: los cuatro grupos, nombres únicos y logo existente. Sin campo de nivel."""
    grupos = data.get("grupos")
    if not isinstance(grupos, list) or tuple(g.get("titulo") for g in grupos if isinstance(g, dict)) != GRUPOS:
        raise ContentError("[[grupos]] debe tener, en este orden, los títulos: " + ", ".join(GRUPOS))
    vistos: set[str] = set()
    for g in grupos:
        techs = g.get("tecnologias")
        if not isinstance(techs, list) or not techs:
            raise ContentError(f"grupos «{g['titulo']}»: necesita al menos una tecnología")
        for t in techs:
            if not isinstance(t, dict) or not (_is_text(t.get("nombre")) and _is_text(t.get("logo"))):
                raise ContentError(f"grupos «{g['titulo']}»: cada tecnología necesita nombre y logo")
            if set(t) - {"nombre", "logo"}:
                raise ContentError(f"«{t['nombre']}»: solo se admiten nombre y logo (no se muestran niveles)")
            if t["nombre"] in vistos:
                raise ContentError(f"Tecnología repetida: {t['nombre']}")
            vistos.add(t["nombre"])
            if not (assets.LOGOS / t["logo"]).exists():
                raise ContentError(f"«{t['nombre']}»: no existe .github/assets/logos/{t['logo']}")


def validate_proyectos(data: dict) -> None:
    """data-model.md, «Proyecto destacado»: nombre igual que el repositorio, descripción y URL del repo."""
    proyectos = data.get("proyectos")
    if not isinstance(proyectos, list) or not proyectos:
        raise ContentError("Debe haber al menos un proyecto en [[proyectos]]")
    for i, p in enumerate(proyectos, start=1):
        for campo in ("nombre", "descripcion", "url"):
            if not isinstance(p, dict) or not _is_text(p.get(campo)):
                raise ContentError(f"proyectos[{i}].{campo} debe ser texto no vacío")
        if p["url"] != REPO_URL + p["nombre"]:
            raise ContentError(f"proyectos[{i}].url debe ser {REPO_URL}{p['nombre']}")
