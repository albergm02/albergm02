# Constitución del README de albergm02

## Core Principles

### I. Compatibilidad total con GitHub (NO NEGOCIABLE)

- Todo el contenido DEBE renderizarse correctamente en GitHub Flavored Markdown.
- Se PROHÍBE usar CSS, JavaScript, `<style>` o atributos que GitHub elimina.
- Solo se permite este HTML: `<p align="center">`, `<div align="center">`, `<img>`, `<picture>`,
  `<source>`, `<details>`, `<summary>`, `<kbd>`, `<sub>`, `<sup>`, `<br>` y `<table>` con sus
  filas y celdas.
- Se PUEDEN usar diagramas Mermaid, alertas de GitHub (`> [!NOTE]`, `> [!TIP]`, `> [!WARNING]`)
  y bloques de código con resaltado de sintaxis.

**Motivo**: lo que GitHub elimina o no interpreta deja el README roto para quien lo visita.

### II. El contenido manda, lo visual lo acompaña (NO NEGOCIABLE)

- Cada elemento visual (banner, badge, GIF, icono, diagrama) DEBE tener un propósito: orientar,
  explicar o dar confianza. Si no cumple ninguno, se elimina.
- Se PROHÍBE la decoración que obligue a hacer scroll antes de entender de qué trata el README.
- En los primeros 5 segundos, quien lo lee DEBE saber quién es Alberto, qué hace y cómo ver su
  trabajo o contactar con él.

**Motivo**: es el equivalente, en un perfil, a «qué es, para qué sirve y cómo empezar».

### III. Modo claro y oscuro (NO NEGOCIABLE)

- Todos los logos, banners y diagramas DEBEN verse bien en ambos temas.
- Cuando un asset no funcione en los dos, se DEBE usar `<picture>` con
  `media="(prefers-color-scheme: dark)"`.
- El contraste DEBE verificarse en ambos modos antes de dar algo por terminado. El mínimo es
  WCAG AA: 4,5:1 en texto normal y 3:1 en texto grande.

**Motivo**: cada visitante ve el perfil con su propio tema, y no podemos elegirlo.

### IV. Accesibilidad (NO NEGOCIABLE)

- Todas las imágenes DEBEN llevar texto alternativo descriptivo y útil.
- Ninguna información PUEDE depender solo del color o de una imagen.
- La jerarquía de encabezados DEBE ser correcta: un único H1 y sin saltos de nivel.
- Los GIF y las animaciones DEBEN ser cortos, no parpadear y tener alternativa textual.

**Motivo**: el README debe servir también a quien usa un lector de pantalla o no carga imágenes.

### V. Estructura y navegación (NO NEGOCIABLE)

- El orden recomendado es: hero (banner, nombre, tagline y badges), descripción breve, stack y
  forma de trabajo, actividad en GitHub, proyectos destacados y contacto.
- Las secciones de instalación, uso, configuración y licencia se omiten porque no aplican a un
  perfil. Las invitaciones a colaborar van en contacto.
- El README DEBE incluir un índice navegable si supera las 6 secciones de nivel H2.
- Las secciones largas o secundarias DEBEN ser plegables con `<details>`.
- Los títulos H2 llevan exactamente un emoji inicial; los niveles inferiores no llevan ninguno.

**Motivo**: un orden previsible permite encontrar lo importante sin leerlo todo.

### VI. Consistencia visual (NO NEGOCIABLE)

- Solo se usa la paleta definida en «Alcance y valores del proyecto», con dos salvedades:
  - Los logos de tecnologías PUEDEN llevar sus colores oficiales.
  - Las ilustraciones PUEDEN usar otros colores, siempre que armonicen con la paleta.
- Todos los badges de shields.io DEBEN usar el estilo `for-the-badge`, con un máximo de 6 en el
  hero.
- Las capturas DEBEN compartir tamaño, bordes y fondo. Las tablas DEBEN seguir un mismo formato.

**Motivo**: la coherencia transmite más cuidado que la suma de efectos sueltos.

### VII. Rendimiento y mantenibilidad (NO NEGOCIABLE)

- Todos los assets DEBEN estar en `.github/assets/`, con nombres descriptivos en kebab-case.
- Se DEBE preferir SVG optimizado. Cada PNG o GIF DEBE pesar menos de 500 KB.
- Se PROHÍBEN los servicios externos frágiles o con rastreo. Solo se admiten shields.io y los
  servicios de GitHub.
- Los badges dinámicos DEBEN apuntar a datos reales del repositorio, nunca a valores inventados.

**Motivo**: un servicio caído deja imágenes rotas en la primera impresión del perfil.

### VIII. Veracidad (NO NEGOCIABLE)

- El README NO DEBE atribuir experiencia, tecnologías, funciones ni proyectos que no existan, ni
  mostrar métricas falsas.
- Si se incluyen comandos, DEBEN poder copiarse y funcionar tal cual.

**Motivo**: un solo dato falso resta credibilidad a todo lo demás.

### IX. Verificación antes de cerrar cualquier cambio (NO NEGOCIABLE)

Ningún cambio se da por terminado hasta completar esta lista:

- [ ] Vista previa en GitHub revisada en modo claro, en modo oscuro y en móvil.
- [ ] Todos los enlaces y, si existe, las anclas del índice funcionan.
- [ ] Texto alternativo y peso de todas las imágenes comprobados.
- [ ] Comparación entre el antes y el después: el nuevo README es más claro, no solo más bonito.

**Motivo**: muchos fallos solo aparecen en GitHub, no en el editor local.

## Alcance y valores del proyecto

El único objetivo del proyecto es rediseñar el `README.md` del repositorio `albergm02/albergm02`,
que GitHub muestra como perfil, para que sea atractivo, moderno y profesional sin perder claridad
ni utilidad. Solo entran en el alcance el README, sus assets y los workflows que los generan.

| Aspecto | Valor |
|---|---|
| Público | Equipos de selección, desarrolladores y posibles colaboradores |
| Idioma | Español |
| Tono | Cercano, sin perder profesionalidad |
| Fondo | `#0D1117` |
| Tarjetas | `#161B22` |
| Bordes | `#30363D` |
| Acento naranja | `#FF9F5A` |
| Detalles dorados | `#FFC857` |
| Texto | `#E6EDF3` |

Los tonos intermedios entre el naranja y el dorado se admiten solo en degradados. Los colores de
texto, naranja y dorado se usan sobre el fondo o las tarjetas oscuras, nunca sobre blanco.

## Flujo de trabajo

1. El plan DEBE contrastar el diseño con los nueve principios en su «Constitution Check».
2. Los cambios se preparan en una rama y se suben a GitHub para revisar el renderizado real.
3. La rama se fusiona en `main` solo cuando la lista del principio IX está completa.

## Governance

- Esta constitución prevalece sobre cualquier preferencia estética puntual.
- Cualquier excepción a un principio DEBE justificarse por escrito en el plan, indicando el
  principio afectado, el motivo y la alternativa descartada.
- **Enmiendas**: se hacen editando este archivo, con la aprobación del propietario del repositorio.
  Cada enmienda DEBE actualizar la versión y la fecha, y explicar el motivo en el commit.
- **Versionado semántico**: MAJOR si se elimina o redefine un principio, MINOR si se añade uno y
  PATCH para aclaraciones.
- **Cumplimiento**: se revisa al aprobar el plan y de nuevo antes de fusionar en `main`.

**Version**: 2.0.0 | **Ratified**: 2026-12-19 | **Last Amended**: 2026-12-19
