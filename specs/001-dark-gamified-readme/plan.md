# Implementation Plan: Rediseño oscuro, ilustrado y gamificado del README de perfil

**Branch**: `001-dark-gamified-readme` | **Date**: 2026-12-19 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-dark-gamified-readme/spec.md`

## Summary

El README pasa a ser un perfil oscuro e ilustrado con acento naranja. Alberto genera siete ilustraciones
sin texto con una herramienta de IA. Un generador en Python las combina con los textos de un único
archivo, `content.toml`, y produce una imagen SVG por sección, en versión ancha y estrecha, además de su
equivalente en texto. Un workflow propio actualiza las estadísticas cada 12 horas con datos de GitHub.

Las decisiones y sus alternativas están en [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.13 para el generador; GitHub Flavored Markdown y SVG como resultado

**Primary Dependencies**: fontTools (texto a trazados); Pillow solo en local, para preparar las
ilustraciones. Inter, Devicon y Twemoji copiados al repositorio

**Storage**: archivos del repositorio: `content.toml`, ilustraciones WebP, SVG generados y las últimas
estadísticas válidas en `stats.json`

**Testing**: pytest para cálculos, textos y validaciones; `build.py --check`; revisión visual manual en
GitHub según [quickstart.md](quickstart.md)

**Target Platform**: github.com en navegadores actuales de escritorio y móvil; GitHub Actions (Ubuntu)

**Project Type**: README de perfil con generador de assets

**Performance Goals**: hero visible en menos de 3 segundos con 4G

**Constraints**: menos de 500 KB por imagen y 2 MB por visita; solo el HTML del principio I; sin
servicios externos; legible a 360 px

**Scale/Scope**: 1 README, 5 secciones H2, 7 ilustraciones, 19 tecnologías, 4 proyectos y 4 canales de
contacto

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Constitución v2.0.0. Resultado antes de investigar y tras el diseño:

| Principio | Antes | Después | Cómo se cumple |
|---|---|---|---|
| I. Compatibilidad con GitHub | ✅ | ✅ | Solo HTML permitido y enlaces Markdown, comprobado con la API de renderizado. `--check` rechaza el resto |
| II. El contenido manda | ✅ | ✅ | Rol, empresa, ciudad y contacto en texto real justo bajo el banner |
| III. Modo claro y oscuro | ✅ | ✅ | Imágenes con fondo oscuro propio, legibles en ambos temas |
| IV. Accesibilidad | ✅ | ✅ | Texto alternativo y bloque en texto generados desde el mismo contenido; un único H1 |
| V. Estructura | ✅ | ✅ | Orden recomendado, 5 secciones H2 sin índice y un emoji por H2 |
| VI. Consistencia visual | ✅ | ✅ | Paleta, radio, borde y fuente definidos una sola vez en el generador; sin badges |
| VII. Rendimiento | ✅ | ✅ | Todo en `.github/assets/`, con límites de peso automáticos y sin terceros |
| VIII. Veracidad | ✅ | ✅ | Estadísticas públicas reales, regla de nivel publicada y proyectos descritos según sus repositorios |
| IX. Verificación | ✅ | ✅ | Lista completa en quickstart, antes y después de fusionar |

No hay excepciones que justificar.

## Project Structure

### Documentation (this feature)

```text
specs/001-dark-gamified-readme/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── illustrations.md         # Prompts y requisitos de las imágenes de IA
│   ├── readme-and-generator.md  # Estructura del README y comandos
│   └── stats.md                 # Reglas de cálculo
├── checklists/requirements.md
└── tasks.md                     # Lo crea /speckit-tasks
```

### Source Code (repository root)

```text
README.md
.github/
├── assets/
│   ├── illustrations/           # 7 WebP generados con IA
│   ├── logos/                   # Logos, emojis e iconos propios
│   └── generated/               # SVG que muestra el README
├── profile/
│   ├── README.md                # Cómo editar el perfil, licencias y origen de las ilustraciones
│   ├── content.toml             # Textos, tecnologías, proyectos y contacto
│   ├── stats.json               # Últimas estadísticas válidas
│   ├── build.py
│   ├── prepare_illustrations.py
│   ├── generator/               # Contenido, estadísticas, dibujo SVG, README y validación
│   ├── fonts/
│   ├── originals/               # Originales de la IA, ignorados por git
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── tests/
└── workflows/
    └── profile.yml              # Sustituye a snake.yml
```

Se eliminan `assets/`, `.github/workflows/snake.yml` y la rama `output`. Esta última, solo después de
comprobar el perfil publicado y con el visto bueno de Alberto.

**Structure Decision**: un único generador en `.github/profile/`, separado de los assets. La raíz del
repositorio queda solo con el README y las carpetas de configuración.

## Orden de implementación

1. **Prueba técnica** en la rama: SVG con WebP incrustado, variantes por ancho y medida real de la
   columna. Si algo falla, se aplica el plan alternativo de [research.md](research.md#8-prueba-técnica-previa).
2. **Base**: contenido, estilo, medición de textos y validaciones, con ilustraciones provisionales.
3. **Hero y «Sobre mí»** (P1), con contacto, porque la historia 1 lo necesita.
4. **Stack y proyectos** (P2).
5. **Estadísticas y workflow** (P3).
6. **Documentación de mantenimiento** (P3).
7. **Ilustraciones definitivas**, revisión completa, fusión y limpieza.

Las ilustraciones no bloquean los pasos 1 a 6, así que Alberto puede generarlas en paralelo.

## Riesgos

| Riesgo | Respuesta |
|---|---|
| GitHub o un navegador ignora la variante estrecha o el WebP incrustado | Prueba técnica al principio, con alternativa definida |
| Python queda dentro de «Otros» en el gráfico de lenguajes (1,9 % del código público) | Aceptado por Alberto: se muestra el dato real con un título que acota su alcance |
| Las ilustraciones salen con estilos distintos o con letras | Misma conversación, bloque de estilo común y lista de aceptación |
| El workflow programado se detiene por inactividad | La fecha de actualización genera actividad diaria en el repositorio |
| Commit automático mientras Alberto edita | Commit único con rebase previo e indicación de hacer `git pull` en la guía |
| Las rutas relativas fallan en la página del perfil | Comprobación tras fusionar; alternativa con URL completas de GitHub |

## Complexity Tracking

Sin excepciones a la constitución.
