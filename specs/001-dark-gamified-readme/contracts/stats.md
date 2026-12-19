# Contract: Estadísticas

Reglas de cálculo. Todas cuentan solo actividad pública, sea cual sea el token usado.

| Dato | Regla |
|---|---|
| Commits | Suma de commits por repositorio público en cada año de `contributionYears` |
| PRs | Resultado de la búsqueda `author:albergm02 type:pr is:public` |
| Repos con contribuciones | Repositorios públicos distintos con al menos un commit, en todos los años |
| Lenguajes | Bytes por lenguaje en los repositorios públicos propios, sin forks |
| Contribuciones por día | Calendario de contribuciones de GitHub |

## Nivel

- `experiencia = commits + prs`
- `nivel = parte entera de √(experiencia / 10)`
- `progreso = (experiencia − 10·nivel²) / (10·(nivel + 1)² − 10·nivel²)`

El anillo muestra `progreso`, y en su centro va «Nivel N». Se acompaña de la experiencia escrita y
nunca de una categoría profesional. La regla se explica en el bloque de texto de la sección.

**Ejemplo con datos reales (2026-12-19)**: 382 commits + 6 PRs = 388 de experiencia, nivel 6 y 22 % de
progreso. El nivel 7 empieza en 490.

## Lenguajes

- Se muestran los 5 primeros y el resto se agrupa como «Otros».
- Los porcentajes se redondean a enteros por el método del resto mayor, para que sumen 100.
- El nombre y el porcentaje siempre aparecen escritos. El color solo los acompaña.
- Título de la tarjeta: «Lenguajes en mis repos públicos».
- No se excluye ningún lenguaje a mano.

## Activity Board

- Cuadrícula de 16 semanas × 7 días, de lunes a domingo, dentro de una máquina arcade dibujada en SVG.
- 5 intensidades: vacía y cuatro grados de naranja. Se calculan con los cuartiles de los días con
  actividad.
- Debajo se escribe el total de contribuciones del último año.

## Casos límite

| Caso | Resultado |
|---|---|
| Sin actividad | Nivel 0, anillo vacío y cifras a 0 |
| Sin lenguajes | Texto «Sin código público todavía» |
| Error, respuesta parcial o límite de la API | Termina con error y no modifica ningún archivo |

## Workflow

- Se ejecuta cada 12 horas, a mano, y al cambiar el contenido o los recursos en `main`.
- Permiso único: `contents: write`. Usa el token del workflow, sin secretos añadidos.
- Una sola ejecución a la vez. El commit lo firma `github-actions[bot]`, por lo que no suma en las
  estadísticas de Alberto.
