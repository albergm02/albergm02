# Data Model: Rediseño del README

**Plan**: [plan.md](plan.md)

Hay dos orígenes de datos: `content.toml`, que edita Alberto, y la API de GitHub. El generador los
combina para producir las imágenes y los bloques del README.

## Contenido editable (`.github/profile/content.toml`)

### Perfil (`[perfil]`)

| Campo | Tipo | Reglas |
|---|---|---|
| `usuario` | texto | `albergm02` |
| `nombre` | texto | Se usa en el H1 |
| `saludo`, `nombre_banner`, `subtitulo` | texto | Literales de FR-002. El saludo se escribe sin emojis (`¡HOLA, SOY`): el generador añade los ✨ a ambos lados |
| `pildora` | lista de 3 | Cada bloque tiene `texto` y `emoji` (FR-003) |
| `rol`, `empresa`, `ciudad` | texto | Línea de texto real bajo el H1 |
| `web` | URL | https |

### Tarjeta de presentación (`[[tarjetas]]`)

| Campo | Tipo | Reglas |
|---|---|---|
| `titulo`, `emoji` | texto | Obligatorios |
| `descripcion` | texto | Máximo 2 líneas en la variante ancha; si no cabe, error |
| `icono` | nombre de ilustración | Debe existir |

Debe haber exactamente 4 (FR-006).

### Grupo y tecnología (`[[grupos]]` → `tecnologias`)

| Campo | Tipo | Reglas |
|---|---|---|
| `grupos.titulo` | texto | Backend, Bases de datos, Herramientas o Metodología |
| `tecnologias.nombre` | texto | Único en todo el archivo |
| `tecnologias.logo` | nombre de archivo | Debe existir en `.github/assets/logos/` |

No existe ningún campo de nivel (FR-013).

### Proyecto destacado (`[[proyectos]]`)

| Campo | Tipo | Reglas |
|---|---|---|
| `nombre` | texto | Igual que el repositorio |
| `descripcion` | texto | Máximo 2 líneas, fiel al repositorio |
| `url` | URL | Repositorio público existente |

### Canal de contacto (`[[contacto]]`)

Campos `nombre`, `url` (https o mailto) y `logo`. Son cuatro: correo, LinkedIn, Instagram y web.

## Estadísticas de la cuenta (API de GitHub)

| Campo | Tipo | Reglas |
|---|---|---|
| `commits` | entero ≥ 0 | Suma de todos los años, solo repositorios públicos |
| `prs` | entero ≥ 0 | Solo públicos |
| `repos_contribuidos` | entero ≥ 0 | Repositorios públicos distintos con commits |
| `lenguajes` | lista de (nombre, porcentaje) | Hasta 5 más «Otros»; suman 100 % |
| `dias` | lista de (fecha, contribuciones) | Últimas 16 semanas completas o en curso |
| `total_anual` | entero ≥ 0 | Total del calendario de contribuciones |
| `actualizado` | fecha | Día de la consulta, en hora de Madrid |

Derivados: `experiencia`, `nivel` y `progreso`. Su cálculo está en
[contracts/stats.md](contracts/stats.md).

### Estados de una actualización

```text
consultar → validar → generar en carpeta temporal → comprobar → reemplazar → commit
     └──────────┴──────────────┴───────────────────────┘
               fallo: no se toca nada y siguen los últimos datos válidos (FR-018)
```

## Ilustración

| Campo | Reglas |
|---|---|
| Archivo | WebP en `.github/assets/illustrations/`, en kebab-case |
| Medidas y peso | Los de [contracts/illustrations.md](contracts/illustrations.md) |
| Origen | Herramienta, fecha y enlace a los términos, anotados en `.github/profile/README.md` |

Mientras falte una ilustración, el generador usa un panel provisional visible. La comprobación final
(`--check`) falla si queda alguno.
