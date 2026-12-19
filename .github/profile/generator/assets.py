"""Rutas y catálogos de recursos compartidos por las secciones."""

from __future__ import annotations

import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ASSETS = REPO / ".github" / "assets"
LOGOS = ASSETS / "logos"
ILLUSTRATIONS_DIR = ASSETS / "illustrations"
ORIGINALS_DIR = REPO / ".github" / "profile" / "originals"
GENERATED_PREFIX = ".github/assets/generated/"  # ruta relativa tal y como aparece en el README

# Emoji → archivo Twemoji. Inter no tiene emojis, así que se dibujan como imágenes.
EMOJI = {
    "✨": "emoji-sparkles.svg",
    "📍": "emoji-pin.svg",
    "🚀": "emoji-rocket.svg",
    "🎓": "emoji-graduation-cap.svg",
    "💼": "emoji-briefcase.svg",
    "⚡": "emoji-high-voltage.svg",
    "🤝": "emoji-handshake.svg",
    "✉️": "emoji-envelope.svg",
    "🌐": "emoji-globe.svg",
}

# Ilustraciones de IA (contracts/illustrations.md): nombre → (ancho, alto, KB máximos del WebP).
ILLUSTRATIONS = {
    "banner-salamanca": (960, 540, 110),
    "banner-escritorio": (960, 540, 110),
    "escena-desarrollador": (640, 640, 120),
    "icono-formacion": (160, 160, 12),
    "icono-experiencia": (160, 160, 12),
    "icono-backend": (160, 160, 12),
    "icono-comunidad": (160, 160, 12),
}


def slug(value: str) -> str:
    plain = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return "".join(ch if ch.isalnum() else "-" for ch in plain.lower()).strip("-")


def emoji_path(char: str) -> Path:
    key = char if char in EMOJI else char.replace("\ufe0f", "")
    for candidate in (char, key, key + "\ufe0f"):
        if candidate in EMOJI:
            return LOGOS / EMOJI[candidate]
    raise ValueError(f"Emoji sin archivo Twemoji: {char!r}. Añádelo a generator/assets.py")


def illustration_path(name: str) -> Path:
    if name not in ILLUSTRATIONS:
        raise ValueError(f"Ilustración desconocida: {name!r}. Las válidas son: {', '.join(ILLUSTRATIONS)}")
    return ILLUSTRATIONS_DIR / f"{name}.webp"
