"""Genera las secciones del README desde content.toml y valida el resultado.

    python .github/profile/build.py            genera y escribe el README y los SVG
    python .github/profile/build.py --check    valida sin escribir nada

Todo se genera en una carpeta temporal. Si alguna validación falla, no se toca el
repositorio: el README y los SVG anteriores siguen publicados.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

from generator import checks, content, readme

PROFILE = Path(__file__).resolve().parent
REPO = PROFILE.parent.parent
README = REPO / "README.md"
GENERATED = REPO / ".github" / "assets" / "generated"
GENERATED_PREFIX = ".github/assets/generated/"
DEFAULT_CONTENT = PROFILE / "content.toml"

# (nombre del bloque, función). Cada función recibe (datos, carpeta_de_salida, provisionales)
# y devuelve el Markdown del bloque. Las secciones se registran en la historia 1.
SECTIONS: list = []

EXIT_OK, EXIT_PROBLEMS, EXIT_CONFIG = 0, 1, 2


def _resolver(out: Path):
    def resolve(src: str) -> Path | None:
        if src.startswith(GENERATED_PREFIX):
            return out / Path(src).name
        if src.startswith(("/", "\\")) or ".." in Path(src).parts:
            return None
        return REPO / src

    return resolve


def _stale(new_readme: str, out: Path) -> list[str]:
    problems = []
    if README.read_text(encoding="utf-8") != new_readme:
        problems.append("El README no está al día: ejecuta build.py sin --check")
    for f in sorted(out.iterdir()):
        current = GENERATED / f.name
        if not current.exists() or current.read_bytes() != f.read_bytes():
            problems.append(f"El archivo generado no está al día: {f.name}")
    return problems


def build(content_path: Path, check_only: bool) -> int:
    try:
        data = content.load(content_path)
    except content.ContentError as exc:
        print(f"✗ Configuración: {exc}")
        return EXIT_CONFIG

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "generated"
        out.mkdir()
        placeholders: list[str] = []
        new_readme = README.read_text(encoding="utf-8")

        for name, render in SECTIONS:
            try:
                block = render(data, out, placeholders)
                new_readme = readme.replace_block(new_readme, name, block)
            except (readme.ReadmeError, ValueError) as exc:
                print(f"✗ Sección «{name}»: {exc}")
                return EXIT_CONFIG

        errors = checks.run(new_readme, _resolver(out), placeholders)
        if errors:
            for error in errors:
                print(f"✗ {error}")
            print(f"{len(errors)} problema(s). No se ha escrito nada.")
            return EXIT_PROBLEMS

        if check_only:
            stale = _stale(new_readme, out)
            for problem in stale:
                print(f"✗ {problem}")
            if stale:
                return EXIT_PROBLEMS
            print("✓ README y assets al día")
            return EXIT_OK

        GENERATED.mkdir(parents=True, exist_ok=True)
        for f in sorted(out.iterdir()):
            shutil.copy2(f, GENERATED / f.name)
        README.write_text(new_readme, encoding="utf-8")
        print(f"✓ README escrito; {len(list(out.iterdir()))} archivo(s) en {GENERATED.relative_to(REPO)}")
        return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    # La consola de Windows usa cp1252 por defecto y no puede mostrar ✗ ni ✓.
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="valida sin escribir nada")
    parser.add_argument("--content", type=Path, default=DEFAULT_CONTENT, help="archivo de contenido alternativo")
    args = parser.parse_args(argv)
    return build(args.content, args.check)


if __name__ == "__main__":
    sys.exit(main())
