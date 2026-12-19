# Contract: README y generador

## Estructura del README

| Orden | Bloque | Contenido |
|---|---|---|
| 1 | Hero | Imagen `hero`, H1 `Alberto García` y línea de texto con rol, empresa, ciudad y enlaces a web, LinkedIn y correo |
| 2 | `## 👋 Sobre mí` | Imagen `sobre-mi`, enlace a albertogm.dev y contenido en texto |
| 3 | `## 🧩 Stack tecnológico` | Imagen `stack` y contenido en texto |
| 4 | `## 📊 Estadísticas de GitHub` | Imagen `estadisticas`, cifras en texto y regla del nivel |
| 5 | `## 🚀 Proyectos destacados` | Cuatro tarjetas enlazadas |
| 6 | `## 📬 Contacto` | Invitación a colaborar y cuatro botones enlazados |

Son 5 secciones H2, así que no hace falta índice.

### Patrón de una sección

```html
<picture>
  <source media="(max-width: 540px), (min-width: 768px) and (max-width: 1100px)"
          srcset=".github/assets/generated/stack-estrecho.svg">
  <img src=".github/assets/generated/stack-ancho.svg" width="100%" alt="…">
</picture>

<details>
<summary>Ver esta sección en texto</summary>
…
</details>
```

### Patrón de una tarjeta con enlace

```markdown
[<img src=".github/assets/generated/proyecto-formula1-fantasy.svg" width="410" alt="…">](https://github.com/albergm02/Formula1_Fantasy)
```

### Partes generadas

El generador solo escribe entre `<!-- perfil:NOMBRE:inicio -->` y `<!-- perfil:NOMBRE:fin -->`. Lo que
quede fuera es de edición libre.

## Textos de los proyectos

| Proyecto | Descripción |
|---|---|
| Formula1_Fantasy | Juego fantasy de Fórmula 1 con ligas privadas y datos reales. Trabajo de Fin de Grado. |
| FastAPI-build-production-grade | Repositorio de aprendizaje de FastAPI con proyectos de IA generativa y de agentes. |
| SQLPlus-MongoDB | El mismo modelo de datos en Oracle y MongoDB, para comparar SQL y NoSQL. |
| ThePerchRoute | Problemas clásicos de concurrencia resueltos en C++, como los filósofos comensales. |

## Comandos del generador

| Comando | Efecto | Red |
|---|---|---|
| `python .github/profile/build.py` | Regenera lo que depende de `content.toml` y conserva las últimas estadísticas | No |
| `python .github/profile/build.py --stats` | Además, consulta y actualiza las estadísticas. Requiere `GITHUB_TOKEN` | Sí |
| `python .github/profile/build.py --check` | Valida sin escribir nada | No |
| `python .github/profile/build.py --draft` | Escribe aunque falten ilustraciones o queden secciones antiguas, y lista los problemas como avisos. Solo para ver el diseño en local | No |
| `python .github/profile/prepare_illustrations.py` | Convierte los originales en WebP con su medida y peso | No |

Todos terminan con código 0 si va bien. Si fallan, devuelven otro código, explican en español qué campo
o archivo corregir y no dejan cambios a medias.

### Qué valida `--check`

- Todos los campos obligatorios y los archivos de logos e ilustraciones existen.
- Ningún texto supera su espacio.
- Cada imagen pesa menos de 500 KB y la suma que carga una visita, menos de 2 MB.
- Todas las imágenes del README existen y tienen texto alternativo.
- Solo aparece el HTML permitido por el principio I, hay un único H1 y no hay saltos de nivel.
- No quedan ilustraciones provisionales ni servicios externos.
- El README y las imágenes están al día respecto a `content.toml`.

## Estilo de las imágenes

| Elemento | Valor |
|---|---|
| Ancho base | 846 px (ancho) y 300 px (estrecho). Medidas en la prueba técnica de `research.md` §8 |
| Tarjeta | Fondo `#161B22`, borde `#30363D` de 1 px, radio de 10 px |
| Fuente | Inter 400 y 700 |
| Texto mínimo | 12 px al tamaño en que se ve: 12 px de diseño en la variante ancha y 14 px en la estrecha |
| Stack, variante ancha | Backend (7 baldosas en dos filas) junto a Bases de datos; debajo, Herramientas junto a Metodología |
| Títulos de tarjeta | `#FF9F5A` en estadísticas, `#E6EDF3` en el resto |
