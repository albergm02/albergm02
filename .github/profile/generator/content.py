"""Lectura y validación de content.toml (data-model.md, entidad «Perfil»).

Los errores están en español y nombran el campo que hay que corregir.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

USUARIO = "albergm02"
PERFIL_TEXT_FIELDS = ("nombre", "saludo", "nombre_banner", "subtitulo", "rol", "empresa", "ciudad")
PERFIL_REQUIRED = ("usuario", "web", "pildora") + PERFIL_TEXT_FIELDS
PILDORA_BLOCKS = 3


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

    return data
