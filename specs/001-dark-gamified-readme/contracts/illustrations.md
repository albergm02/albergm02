# Contract: Ilustraciones generadas con IA

Qué debe entregar Alberto y cómo. Sirve cualquier herramienta cuyos términos permitan publicar el
resultado.

## Reglas comunes

- **Sin texto**: ni letras, ni números, ni logos, ni firmas. El código de los monitores se representa
  con líneas de colores.
- Sin marcas de agua visibles y sin parecido con personas reales.
- Las siete imágenes se generan en la misma conversación, con la primera aprobada como referencia de
  estilo.
- Se entrega el original sin recortar, en PNG y a la máxima resolución. La reducción a WebP la hace el
  proyecto.

## Entregables

| Archivo | Proporción | Original mínimo | WebP final | Peso máximo |
|---|---|---|---|---|
| `banner-salamanca` | 16:9 | 1280×720 | 960×540 | 110 KB |
| `banner-escritorio` | 16:9 | 1280×720 | 960×540 | 110 KB |
| `escena-desarrollador` | 1:1 | 1024×1024 | 640×640 | 120 KB |
| `icono-formacion` | 1:1 | 1024×1024 | 160×160 | 12 KB |
| `icono-experiencia` | 1:1 | 1024×1024 | 160×160 | 12 KB |
| `icono-backend` | 1:1 | 1024×1024 | 160×160 | 12 KB |
| `icono-comunidad` | 1:1 | 1024×1024 | 160×160 | 12 KB |

Los originales se dejan en `.github/profile/originals/`, carpeta ignorada por git.

## Prompts

Están en inglés porque la mayoría de herramientas lo interpretan mejor. Cada uno se envía con el
bloque de estilo delante.

### Bloque de estilo

```text
Detailed pixel-art / isometric illustration, cozy night mood, deep navy and dark violet shadows
(#0D1117, #161B22), warm orange and golden light accents (#FF9F5A, #FFC857), clean edges, soft glow,
consistent 3/4 top-down lighting. Absolutely no text, letters, numbers, logos, signatures or
watermarks anywhere in the image.
```

### banner-salamanca

```text
Wide 16:9 night view of the historic old town of Salamanca, Spain: the New Cathedral with its tall
bell tower and dome, sandstone buildings and tiled rooftops lit by warm street lights, starry sky
with a few clouds. The cathedral sits in the left half. The right third fades smoothly into plain
dark navy #0D1117 with no detail.
```

### banner-escritorio

```text
Wide 16:9 cozy developer corner at night: wooden desk with several monitors showing abstract colored
code lines, mechanical keyboard, warm desk lamp, potted plants, bookshelf, window with night sky, and
a small cartoon rocket flying near the window. The desk sits in the right half. The left third fades
smoothly into plain dark navy #0D1117 with no detail.
```

### escena-desarrollador

```text
Square isometric 3D scene: a generic software developer seen from behind, working at a desk with
several screens, surrounded by server racks with neon cyan and orange lights, cables and floating
holographic panels with abstract shapes, and an orange cat sleeping on the floor. Scene centered, with
wide empty margins of plain dark background #0D1117.
```

### Iconos

Los cuatro usan el mismo encuadre. Solo cambia el objeto.

```text
Single isometric 3D icon, centered, filling 80% of the frame, on a plain flat dark background
#161B22, soft orange rim light. Object: <OBJETO>.
```

| Archivo | `<OBJETO>` |
|---|---|
| `icono-formacion` | `a graduation cap resting on a stack of three books` |
| `icono-experiencia` | `a brown leather briefcase with golden clasps` |
| `icono-backend` | `a glowing golden lightning bolt above a small server block` |
| `icono-comunidad` | `two hands shaking above a small round platform with tiny plants` |

## Criterios de aceptación

- [ ] No hay ningún carácter legible, ni siquiera en las pantallas o los libros.
- [ ] La catedral es reconocible como la de Salamanca, sin torres duplicadas ni deformes.
- [ ] Manos, gato y persona no tienen deformidades visibles.
- [ ] Las siete comparten luz, paleta y grado de detalle.
- [ ] Las zonas lisas de los banners permiten leer texto encima.
- [ ] Se ha anotado la herramienta, la fecha y el enlace a sus términos.
