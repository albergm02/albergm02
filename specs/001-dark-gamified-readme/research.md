# Research: Rediseño oscuro, ilustrado y gamificado del README

**Fecha**: 2026-12-19 | **Plan**: [plan.md](plan.md)

## 1. Origen de las ilustraciones

- **Decision**: Alberto las genera con una herramienta de IA a su elección, usando los prompts de
  [contracts/illustrations.md](contracts/illustrations.md). Son siete imágenes sin ningún texto. El
  texto, los bordes y los datos los añade después el generador.
- **Rationale**: los modelos de imagen cometen erratas, como se ve en la maqueta. Al separar texto e
  ilustración se cumplen «ningún texto con errores» y FR-030 (cambiar textos sin rehacer imágenes).
- **Alternatives considered**: banner completo con texto generado por IA (erratas, no editable);
  recortar la maqueta (baja resolución y texto superpuesto); dibujarlo todo en SVG (no alcanza el
  detalle de la referencia).
- **Licencia**: las guías consultadas indican que ChatGPT y Gemini permiten usar los resultados, pero
  son fuentes secundarias. Antes de publicar hay que leer los términos vigentes de la herramienta
  elegida y anotar herramienta, fecha y enlace en `.github/profile/README.md`.

## 2. Cómo se construyen las imágenes

- **Decision**: un generador en Python lee `content.toml` y produce un SVG por sección. Cada SVG
  incrusta las ilustraciones en WebP y convierte el texto en trazados con la fuente Inter.
- **Rationale**:
  - Un SVG mostrado como imagen no puede cargar fuentes ni archivos externos, así que todo debe ir
    dentro.
  - Con trazados, el texto se ve igual en cualquier sistema. Además, el generador puede medirlo y
    fallar si no cabe, lo que evita textos cortados.
  - Python es el lenguaje principal de Alberto, y `tomllib` viene incluido.
- **Alternatives considered**: texto con fuentes del sistema (cambia el ancho y se puede cortar);
  fuente incrustada en cada SVG (válida, pero repite peso); composición a mano en Figma (cada cambio
  exige reexportar y las estadísticas no se podrían automatizar).

## 3. Distribución en escritorio y móvil

- **Decision**: una imagen por sección en dos variantes, ancha y estrecha, elegidas con
  `<picture>` y `<source media>`. La variante estrecha se usa con esta condición:
  `(max-width: 540px), (min-width: 768px) and (max-width: 1100px)`.
- **Rationale**: una imagen única permite reproducir la cuadrícula de la referencia sin los bordes de
  las tablas de GitHub. La condición cubre también las tabletas: desde 768 px aparece la barra lateral
  del perfil y la columna del README se estrecha.
- **Comprobado**: la API de renderizado de GitHub conserva `<source media="(max-width: …)">`, también
  dentro de un enlace Markdown.
- **Sin comprobar**: el comportamiento en navegadores reales. GitHub envuelve `<picture>` en un
  componente propio y solo documenta `prefers-color-scheme`. Se valida en la prueba técnica (punto 8).
- **Alternatives considered**: tablas HTML (bordes y fondos de GitHub, mal en móvil); tarjetas sueltas
  en línea (no permiten la ilustración lateral a dos filas); una sola variante (texto ilegible a
  360 px).

## 4. Texto real y accesibilidad

- **Decision**: debajo del banner van un H1 y una línea de texto real con el rol, la empresa, la
  ciudad y los enlaces principales. «Sobre mí», stack y estadísticas incluyen un bloque `<details>`
  con el mismo contenido en texto. El generador escribe también los textos alternativos.
- **Rationale**: el principio IV prohíbe que la información dependa solo de una imagen. Al salir todo
  de `content.toml`, imagen y texto no pueden divergir.
- **Alternatives considered**: solo texto alternativo (no se puede copiar ni buscar, y no lo ve quien
  sí carga las imágenes).

## 5. Enlaces sin `<a>`

- **Decision**: enlaces Markdown que envuelven la imagen: `[<img …>](url)`, dentro de
  `<div align="center">` y con líneas en blanco alrededor.
- **Rationale**: cumple la lista de HTML del principio I.
- **Comprobado**: la API de renderizado de GitHub genera el enlace correctamente y respeta `width`.

## 6. Estadísticas

- **Decision**: un workflow propio consulta la API GraphQL de GitHub cada 12 horas con el token del
  propio workflow. Las reglas están en [contracts/stats.md](contracts/stats.md).
- **Rationale**: no depende de terceros (FR-017) y deja margen sobre el límite de 24 horas, porque
  las ejecuciones programadas de GitHub pueden retrasarse.
- **Hallazgos con datos del 2026-12-19**:

  | Dato | Valor público |
  |---|---|
  | Commits totales | 382 (107 en 2025 y 275 en 2026) |
  | PRs | 6 |
  | Lenguajes por bytes | C# 20,8 %, TypeScript 19,2 %, JavaScript 17,9 %, ASP.NET 14,6 %, Vue 11,1 %, Python 1,9 % |

  - Con la sesión de Alberto, la API devuelve 57 PRs porque incluye los privados. Por eso las
    consultas deben filtrar lo público de forma explícita y no confiar en el token.
  - **Riesgo de mensaje**: Python es el 1,9 % del código público y quedaría dentro de «Otros», mientras
    que el perfil presenta a Alberto como desarrollador Python. El dato es real y no se maquilla. La
    tarjeta se titulará «Lenguajes en mis repos públicos» para dejar claro su alcance. Alberto lo ha
    confirmado el 2026-12-19, tras descartar una tarjeta alternativa con commits por mes.
  - JavaScript y TypeScript suman el 37,1 % del código público, así que se añaden al stack.
  - El 14,6 % de ASP.NET procede de `cat_defense`, un juego de Unity, y parece una clasificación
    errónea. Si se confirma, se corrige con un `.gitattributes` en ese repositorio, fuera de este
    proyecto.
- **Alternatives considered**: github-readme-stats y similares (prohibidos por el principio VII);
  contar repositorios por lenguaje en vez de bytes (también sería válido, pero se aparta de lo que
  muestra GitHub).

## 7. Dónde se guardan los archivos generados

- **Decision**: en `main`, dentro de `.github/assets/generated/`. El workflow hace commit solo si hay
  cambios, en un único commit con las imágenes y el README.
- **Rationale**:
  - Cumple el principio VII sin excepciones.
  - Las rutas relativas permiten previsualizar cada rama en GitHub.
  - Las cifras del texto alternativo cambian a la vez que la imagen.
  - GitHub puede desactivar los workflows programados de repositorios públicos sin actividad durante
    60 días. La fecha visible en la tarjeta produce como máximo un commit diario, que mantiene el
    repositorio activo.
- **Coste aceptado**: commits automáticos en el historial, y Alberto debe hacer `git pull` antes de
  editar.
- **Alternatives considered**: rama `output`, como la serpiente actual (incumple el principio VII y no
  permite actualizar el texto alternativo).

## 8. Prueba técnica previa

Antes de construir el diseño se sube a la rama un README mínimo para comprobar lo que la API no puede
confirmar:

1. Un SVG con WebP incrustado se ve en Chrome, Firefox, Edge y un móvil. La cabecera de seguridad de
   los SVG de GitHub es estricta (`default-src 'none'`), aunque no debería afectar a `<img>`.
2. `<source media>` elige la variante correcta a 360, 800, 1024 y 1440 px, en ambos temas.
3. Ancho real de la columna del README en el perfil. Se parte de unos 846 px.

**Resultado (2026-12-19)**, rama `001-dark-gamified-readme`, revisado por Alberto:

| Punto | Resultado |
|---|---|
| WebP incrustado en SVG | Se ve en escritorio (modo claro y oscuro) y en móvil. Firefox y Edge sin verificar |
| `<source media>` | Cambia a la variante estrecha en móvil y mantiene la ancha en escritorio |
| Enlace Markdown con imagen y `<details>` | Funcionan |
| Ancho de la columna | Estimado con capturas, no con DevTools: unos 810 px en la vista de archivo (pantalla de 1920 px), unos 870 px en la maqueta del perfil y unos 310 px de contenido en una pantalla móvil de 404 px |

**Decisión**: ancho base de 846 px y 300 px (antes 360 px), con texto de al menos 14 px en la variante estrecha. En un móvil de 360 px el contenido mide unos 266 px y el texto de 14 px se verá a unos 12 px. Las imágenes usan `width="100%"`, así que el ancho solo fija la proporción del diseño.

**Plan alternativo** (no ha hecho falta): si falla el punto 1, el banner y la escena se exportan como imagen plana de menos
de 500 KB. Si falla el punto 2, se usa solo la variante estrecha en tarjetas individuales.

## 9. Logos, emojis y fuente

- **Decision**: Devicon (MIT) para los logos, Twemoji (CC BY 4.0, con atribución) para los emojis
  dentro de las imágenes e Inter (OFL) para el texto. Se copian al repositorio. Las licencias se
  comprueban al descargarlos.
- **Rationale**: sin peticiones a terceros y con el mismo aspecto en todos los sistemas.
- Scrum, Kanban y Agile no tienen logo oficial, así que llevan iconos propios en naranja y dorado. El
  logo de GitHub usa su versión clara para verse sobre fondo oscuro.

## Fuentes

- [GitHub Docs: desactivar y activar workflows](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows)
- [GitHub Docs (Enterprise Server 3.16): regla de los 60 días](https://docs.github.com/en/enterprise-server@3.16/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows)
- [GitHub Blog: imágenes para modo claro y oscuro](https://github.blog/developer-skills/github/how-to-make-your-images-in-markdown-on-github-adjust-for-dark-mode-and-light-mode/)
- [DEV: README adaptable con `<picture>` y ancho](https://dev.to/grahamthedev/take-your-github-readme-to-the-next-level-responsive-and-light-and-dark-modes--3kpc)
- [Guía secundaria sobre uso de imágenes de IA](https://www.creativeainews.com/articles/can-you-use-ai-images-commercially-2026/)
- Pruebas propias con la API de GitHub (`/markdown` y GraphQL), 2026-12-19
