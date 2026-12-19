"""Convierte los originales de la IA en WebP con la medida y el peso del contrato.

    python .github/profile/prepare_illustrations.py                 convierte los originales que existan
    python .github/profile/prepare_illustrations.py --require-all   falla si falta alguno

Los originales (PNG, JPG o WebP, a máxima resolución) van en .github/profile/originals/
con el nombre de la ilustración, por ejemplo banner-salamanca.png. Esa carpeta no se sube a git.
Medidas y pesos: specs/001-dark-gamified-readme/contracts/illustrations.md.
"""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

from PIL import Image

from generator import assets

SUFFIXES = (".png", ".jpg", ".jpeg", ".webp")
QUALITIES = range(90, 29, -5)
# Recorte central extra (fracción que se conserva) para ilustraciones con mucho margen vacío.
ZOOM = {"escena-desarrollador": 0.8}


class IllustrationError(ValueError):
    """El original no se puede ajustar a la medida o al peso pedidos."""


def find_original(name: str, originals: Path) -> Path | None:
    for suffix in SUFFIXES:
        candidate = originals / f"{name}{suffix}"
        if candidate.exists():
            return candidate
    return None


def _crop_to_ratio(img: Image.Image, width: int, height: int) -> Image.Image:
    target = width / height
    current = img.width / img.height
    if current > target:
        new_w = round(img.height * target)
        left = (img.width - new_w) // 2
        return img.crop((left, 0, left + new_w, img.height))
    new_h = round(img.width / target)
    top = (img.height - new_h) // 2
    return img.crop((0, top, img.width, top + new_h))


def convert(original: Path, width: int, height: int, max_kb: int, zoom: float = 1.0) -> bytes:
    """Devuelve el WebP recortado al centro, a la medida pedida y con la mayor calidad posible bajo `max_kb`.

    `zoom` < 1 conserva solo esa fracción central de la imagen, para acercar un motivo con márgenes vacíos.
    """
    with Image.open(original) as img:
        img = _crop_to_ratio(img.convert("RGB"), width, height)
        if zoom < 1:
            margin_x, margin_y = round(img.width * (1 - zoom) / 2), round(img.height * (1 - zoom) / 2)
            img = img.crop((margin_x, margin_y, img.width - margin_x, img.height - margin_y))
        img = img.resize((width, height), Image.LANCZOS)
    for quality in QUALITIES:
        buf = io.BytesIO()
        img.save(buf, "WEBP", quality=quality, method=6)
        if buf.tell() <= max_kb * 1024:
            return buf.getvalue()
    raise IllustrationError(
        f"{original.name} no baja de {max_kb} KB a {width}×{height} ni con calidad {QUALITIES[-1]}. "
        "Genera una versión con menos detalle o menos ruido"
    )


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--require-all", action="store_true", help="falla si falta algún original")
    args = parser.parse_args(argv)

    assets.ILLUSTRATIONS_DIR.mkdir(parents=True, exist_ok=True)
    missing, failed, done = [], [], 0
    for name, (w, h, max_kb) in assets.ILLUSTRATIONS.items():
        original = find_original(name, assets.ORIGINALS_DIR)
        if original is None:
            missing.append(name)
            continue
        try:
            data = convert(original, w, h, max_kb, ZOOM.get(name, 1.0))
        except (IllustrationError, OSError) as exc:
            failed.append(name)
            print(f"✗ {name}: {exc}")
            continue
        (assets.ILLUSTRATIONS_DIR / f"{name}.webp").write_bytes(data)
        done += 1
        print(f"✓ {name}: {w}×{h}, {len(data) / 1024:.0f} KB (máximo {max_kb} KB)")

    if missing:
        print(f"Sin original ({len(missing)}): {', '.join(missing)}")
        print(f"  Déjalos en {assets.ORIGINALS_DIR} con ese nombre (.png, .jpg o .webp).")
    print(f"{done} convertida(s), {len(missing)} pendiente(s), {len(failed)} con error.")
    return 1 if failed or (missing and args.require_all) else 0


if __name__ == "__main__":
    sys.exit(main())
