"""Genera las secciones del README desde content.toml y valida el resultado.

    python .github/profile/build.py            genera y escribe el README y los SVG
    python .github/profile/build.py --check    valida sin escribir nada
    python .github/profile/build.py --stats    además consulta GitHub y actualiza stats.json (necesita GITHUB_TOKEN)

Todo se genera en una carpeta temporal. Si alguna validación falla, no se toca el
repositorio: el README y los SVG anteriores siguen publicados.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from generator import assets, checks, content, github_api, readme, stats
from generator.sections import contacto, estadisticas, hero, proyectos, sobre_mi, stack

PROFILE = Path(__file__).resolve().parent
REPO = PROFILE.parent.parent
README = REPO / "README.md"
GENERATED = REPO / ".github" / "assets" / "generated"
DEFAULT_CONTENT = PROFILE / "content.toml"

# (nombre del bloque, función). Cada función recibe (datos, carpeta_de_salida, provisionales)
# y devuelve el Markdown del bloque. El resto del README se edita a mano hasta que su historia lo sustituya.
SECTIONS: list = [
    (hero.NAME, hero.render),
    (sobre_mi.NAME, sobre_mi.render),
    (stack.NAME, stack.render),
    (estadisticas.NAME, estadisticas.render),
    (proyectos.NAME, proyectos.render),
    (contacto.NAME, contacto.render),
]

EXIT_OK, EXIT_PROBLEMS, EXIT_CONFIG, EXIT_API = 0, 1, 2, 3


def _resolver(out: Path):
    def resolve(src: str) -> Path | None:
        if src.startswith(assets.GENERATED_PREFIX):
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


def build(content_path: Path, check_only: bool, draft: bool = False, fetch_stats: bool = False) -> int:
    try:
        data = content.load(content_path)
    except content.ContentError as exc:
        print(f"✗ Configuración: {exc}")
        return EXIT_CONFIG

    # Las estadísticas se obtienen antes de tocar nada: si fallan, el repositorio queda como estaba.
    try:
        if fetch_stats:
            token = os.environ.get("GITHUB_TOKEN")
            if not token:
                print("✗ Falta la variable de entorno GITHUB_TOKEN para consultar GitHub")
                return EXIT_CONFIG
            now = datetime.now(timezone.utc)
            data["stats"] = stats.compute(github_api.fetch(data["perfil"]["usuario"], token, now), now)
        else:
            data["stats"] = stats.load()
    except (github_api.ApiError, stats.StatsError) as exc:
        print(f"✗ Estadísticas: {exc}")
        return EXIT_API if fetch_stats else EXIT_CONFIG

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
        if errors and not draft:
            for error in errors:
                print(f"✗ {error}")
            print(f"{len(errors)} problema(s). No se ha escrito nada.")
            return EXIT_PROBLEMS
        if errors:
            print(f"⚠ Borrador: se escribe aunque hay {len(errors)} problema(s) sin resolver:")
            for error in errors:
                print(f"  - {error}")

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
        if fetch_stats:
            stats.save(data["stats"])
        print(f"✓ README escrito; {len(list(out.iterdir()))} archivo(s) en {GENERATED.relative_to(REPO)}")
        return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    # La consola de Windows usa cp1252 por defecto y no puede mostrar ✗ ni ✓.
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="valida sin escribir nada")
    parser.add_argument("--stats", action="store_true", help="consulta GitHub y actualiza stats.json (necesita GITHUB_TOKEN)")
    parser.add_argument("--draft", action="store_true", help="escribe aunque falten ilustraciones o queden secciones antiguas")
    parser.add_argument("--content", type=Path, default=DEFAULT_CONTENT, help="archivo de contenido alternativo")
    args = parser.parse_args(argv)
    if args.check and (args.draft or args.stats):
        parser.error("--check no se puede combinar con --draft ni con --stats")
    return build(args.content, args.check, args.draft, args.stats)


if __name__ == "__main__":
    sys.exit(main())
