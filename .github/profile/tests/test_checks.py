"""Validaciones de --check (T017): HTML, encabezados, imágenes, pesos y contraste."""

from pathlib import Path
from typing import Callable

import pytest

from generator import checks, style

OK_README = """# Alberto García

<div align="center">

<picture>
  <source media="(max-width: 540px)" srcset=".github/assets/generated/hero-estrecho.svg">
  <img src=".github/assets/generated/hero-ancho.svg" width="100%" alt="Banner con el nombre y el rol">
</picture>

[<img src=".github/assets/generated/proyecto.svg" width="410" alt="Proyecto destacado">](https://github.com/albergm02)

</div>

## 👋 Sobre mí

<details>
<summary>Ver en texto</summary>

Texto.

</details>
"""


@pytest.fixture
def assets(tmp_path: Path):
    """Crea los SVG usados en OK_README y devuelve un resolvedor de rutas."""
    generated = tmp_path / "generated"
    generated.mkdir()
    for name in ("hero-ancho.svg", "hero-estrecho.svg", "proyecto.svg"):
        (generated / name).write_bytes(b"<svg/>")

    def resolve(src: str):
        return generated / Path(src).name

    return resolve


def run(md: str, resolve, placeholders=()):
    return checks.run(md, resolve, placeholders)


def test_readme_correcto_no_tiene_errores(assets):
    assert run(OK_README, assets) == []


@pytest.mark.parametrize("bloque", [
    "<style>p { color: red }</style>",
    '<a href="https://example.com">enlace</a>',
    "<b>negrita</b>",
    '<p style="color:red">texto</p>',
    '<p onclick="x()">texto</p>',
])
def test_html_prohibido_se_detecta(assets, bloque):
    assert run(f"# Título\n\n{bloque}\n", assets)


def test_bloques_de_codigo_y_comentarios_no_cuentan(assets):
    md = "# Título\n\n<!-- <style>comentario</style> -->\n\n```html\n<style>ejemplo</style>\n```\n"
    assert run(md, assets) == []


def test_imagen_sin_texto_alternativo_falla(assets):
    md = '# Título\n\n<img src=".github/assets/generated/proyecto.svg" width="100" alt="">\n'
    assert any("texto alternativo" in e for e in run(md, assets))


def test_imagen_sin_alt_falla(assets):
    md = '# Título\n\n<img src=".github/assets/generated/proyecto.svg" width="100">\n'
    assert any("sin atributo alt" in e for e in run(md, assets))


def test_dos_h1_fallan(assets):
    assert any("exactamente un H1" in e for e in run("# Uno\n\n# Dos\n", assets))


def test_salto_de_nivel_falla(assets):
    assert any("Salto" in e for e in run("# Uno\n\n### Tres\n", assets))


def test_servicio_de_imagen_no_permitido_falla(assets):
    md = '# T\n\n<img src="https://komarev.com/ghpvc/?username=x" alt="Visitas">\n'
    assert any("no permitido" in e for e in run(md, assets))


def test_imagen_que_pesa_demasiado_falla(tmp_path: Path):
    grande = tmp_path / "grande.svg"
    grande.write_bytes(b"x" * (style.MAX_IMAGE_BYTES + 1))
    md = '# T\n\n<img src=".github/assets/generated/grande.svg" width="100" alt="Grande">\n'
    assert any("pesa" in e for e in checks.run(md, lambda s: grande))


def test_imagenes_de_una_visita_no_superan_dos_megas(tmp_path: Path):
    partes = []
    for i in range(6):  # 6 × 400 KB = 2,3 MB, por encima del límite; cada una pesa menos de 500 KB
        f = tmp_path / f"parte{i}.svg"
        f.write_bytes(b"x" * (400 * 1024))
        partes.append(f'<img src=".github/assets/generated/parte{i}.svg" alt="Parte {i}">')
    md = "# T\n\n" + "\n".join(partes) + "\n"
    errores = checks.run(md, lambda s: tmp_path / Path(s).name)
    assert any("2 MB" in e for e in errores)


def test_imagen_inexistente_falla(assets):
    md = '# T\n\n<img src=".github/assets/generated/no-existe.svg" alt="x">\n'
    assert any("No existe" in e for e in run(md, assets))


def test_ilustracion_provisional_bloquea_el_resultado(assets):
    assert any("provisional" in e for e in run(OK_README, assets, placeholders=["hero-ancho.svg"]))


@pytest.mark.parametrize("texto,fondo", style.TEXT_PAIRS)
def test_contraste_minimo_en_todas_las_combinaciones(texto, fondo):
    assert style.contrast(texto, fondo) >= style.MIN_CONTRAST


def _pictures(tmp_path: Path, n: int, kb: int) -> tuple[str, "Callable"]:
    """n secciones <picture> con variante ancha y estrecha de `kb` KB cada una."""
    bloques = []
    for i in range(n):
        for variante in ("ancho", "estrecho"):
            (tmp_path / f"s{i}-{variante}.svg").write_bytes(b"x" * (kb * 1024))
        bloques.append(
            f'<picture><source media="(max-width: 540px)" srcset=".github/assets/generated/s{i}-estrecho.svg">'
            f'<img src=".github/assets/generated/s{i}-ancho.svg" alt="Sección {i}"></picture>'
        )
    return "# T\n\n" + "\n\n".join(bloques) + "\n", lambda s: tmp_path / Path(s).name


def test_en_un_picture_solo_cuenta_la_variante_mas_pesada(tmp_path: Path):
    md, resolve = _pictures(tmp_path, 4, 450)  # 4 × 450 KB = 1,8 MB por visita (3,6 MB sumando ambas variantes)
    assert checks.run(md, resolve) == []


def test_varios_picture_pesados_superan_el_limite_de_visita(tmp_path: Path):
    md, resolve = _pictures(tmp_path, 5, 450)  # 5 × 450 KB = 2,2 MB por visita
    assert any("2 MB" in e for e in checks.run(md, resolve))
