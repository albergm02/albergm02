# Tasks: Rediseño oscuro, ilustrado y gamificado del README de perfil

**Input**: Design documents from `/specs/001-dark-gamified-readme/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: se incluyen pocos y concretos, porque el plan y quickstart.md exigen pytest para cálculos,
textos y validaciones. No se sigue TDD.

**Organization**: las tareas se agrupan por historia de usuario para poder entregar y probar cada una
por separado.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: se puede hacer en paralelo (archivos distintos, sin dependencias pendientes)
- **[Story]**: historia a la que pertenece (US1, US2, US3, US4)
- **(Alberto)**: necesita su intervención o su visto bueno

## Path Conventions

- Generador en `.github/profile/`, recursos en `.github/assets/` y README en la raíz, según plan.md.
- `contracts/…`, `data-model.md`, `research.md` y `quickstart.md` están en
  `specs/001-dark-gamified-readme/`.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: rama, estructura y dependencias

- [X] T001 Crear la rama `001-dark-gamified-readme` desde `main` actualizada y cambiar su estado en la cabecera de `specs/001-dark-gamified-readme/spec.md` y `specs/001-dark-gamified-readme/plan.md`
- [X] T002 [P] Crear `.gitignore` en la raíz con `.venv/`, `__pycache__/`, `.pytest_cache/`, `.github/profile/originals/` y `.github/assets/reference/`
- [X] T003 [P] Eliminar el comentario Sync Impact Report de `.specify/memory/constitution.md`
- [X] T004 [P] Crear la estructura de `.github/profile/` según plan.md, con `generator/__init__.py`, `generator/sections/__init__.py`, `tests/`, `requirements.txt` (fontTools) y `requirements-dev.txt` (Pillow y pytest), con versiones fijadas
- [X] T005 [P] Descargar Inter 400 y 700 en TTF estático a `.github/profile/fonts/`, junto con su licencia OFL

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: confirmar que la técnica funciona en GitHub y construir el núcleo del generador

**⚠️ CRITICAL**: ninguna historia puede empezar hasta completar esta fase

### Prueba técnica

- [X] T006 Crear `.github/profile/prueba.md` con los patrones de `contracts/readme-and-generator.md` y dos SVG mínimos con WebP incrustado, `.github/assets/generated/prueba-ancho.svg` y `.github/assets/generated/prueba-estrecho.svg`
- [X] T007 (Alberto) Autorizar la subida de la rama y comprobar `.github/profile/prueba.md` en GitHub con los puntos 1 y 2 de `research.md` §8: Chrome, Firefox, Edge y un móvil, en ambos temas — revisado escritorio oscuro, móvil y modo claro; Firefox y Edge sin verificar
- [X] T008 Medir la columna real del README en `https://github.com/albergm02`, anotar los resultados en `research.md` §8, ajustar el ancho base en `contracts/readme-and-generator.md` o aplicar el plan alternativo, y borrar los tres archivos de prueba

### Núcleo del generador

- [X] T009 [P] Definir en `.github/profile/generator/style.py` la paleta de la constitución y los valores de «Estilo de las imágenes» de `contracts/readme-and-generator.md`
- [X] T010 [P] Implementar en `.github/profile/generator/text.py` la medición, el salto de línea y la conversión de texto a trazados con Inter, con error si el texto no cabe o falta un carácter
- [X] T011 [P] Implementar en `.github/profile/generator/content.py` la lectura de `content.toml`, los errores en español que nombran el campo y la entidad Perfil, validando según `data-model.md` `Perfil.usuario`, `Perfil.nombre`, `Perfil.saludo`, `Perfil.nombre_banner`, `Perfil.subtitulo`, `Perfil.pildora`, `Perfil.rol`, `Perfil.empresa`, `Perfil.ciudad` y `Perfil.web`
- [X] T012 [P] Implementar en `.github/profile/generator/readme.py` la escritura entre marcadores, el patrón `<picture>`, las tarjetas con enlace y los bloques `<details>` de `contracts/readme-and-generator.md`
- [X] T013 Implementar en `.github/profile/generator/svg.py` las tarjetas, los logos y emojis incrustados con identificadores únicos, y las ilustraciones WebP con panel provisional si faltan, según `data-model.md` `Ilustración.Archivo` (depende de T009 y T010)
- [X] T014 Implementar en `.github/profile/generator/checks.py` todas las validaciones de «Qué valida `--check`» de `contracts/readme-and-generator.md` (depende de T011 y T012)
- [X] T015 Implementar `.github/profile/build.py` con la generación y `--check`, escribiendo primero en una carpeta temporal y reemplazando solo si todo es válido (depende de T013 y T014)
- [X] T016 [P] Crear `.github/profile/tests/test_text.py`: tildes, «ñ», salto de línea y error por texto demasiado largo (depende de T010)
- [X] T017 [P] Crear `.github/profile/tests/test_checks.py`: HTML prohibido, imagen sin texto alternativo, dos H1, exceso de peso y contraste mínimo de 4,5:1 en las combinaciones de `style.py` (depende de T009 y T014)

**Checkpoint**: el generador funciona con contenido de prueba y la técnica está confirmada en GitHub

---

## Phase 3: User Story 1 - Entender el perfil de un vistazo (Priority: P1) 🎯 MVP

**Goal**: hero, «Sobre mí» y contacto con el nuevo diseño. El resto del README actual se queda como está
hasta que lo sustituya su historia.

**Independent Test**: con la rama en GitHub, alguien que no conoce a Alberto ve el README 5 segundos y
dice quién es, dónde está, qué hace y con qué tecnologías trabaja. Con las imágenes bloqueadas se
obtiene la misma información.

### Implementation for User Story 1

- [X] T018 [P] [US1] (Alberto) Generar las siete ilustraciones con los prompts de `contracts/illustrations.md`, comprobar sus criterios de aceptación y dejar los originales en `.github/profile/originals/`
- [X] T019 [P] [US1] Copiar a `.github/assets/logos/` los emojis de Twemoji ✨ 📍 🚀 🎓 💼 ⚡ 🤝 y los logos de correo, LinkedIn, Instagram y web, y guardar las licencias en la misma carpeta
- [X] T020 [P] [US1] Implementar `.github/profile/prepare_illustrations.py` para convertir los originales según `data-model.md` `Ilustración.Archivo` y `Ilustración.Medidas y peso`
- [X] T021 [US1] Añadir a `.github/profile/generator/content.py` las tarjetas, según `data-model.md` `Tarjeta de presentación.titulo`, `Tarjeta de presentación.emoji`, `Tarjeta de presentación.descripcion` y `Tarjeta de presentación.icono`, y los canales, según `data-model.md` `Canal de contacto.nombre`, `Canal de contacto.url` y `Canal de contacto.logo`
- [X] T022 [US1] Crear `.github/profile/content.toml` con el perfil, las cuatro tarjetas (FR-002, FR-003 y FR-007) y los cuatro canales del README actual (FR-032)
- [X] T023 [P] [US1] Implementar el hero ancho y estrecho en `.github/profile/generator/sections/hero.py`: dos ilustraciones fundidas, nombre en degradado y píldora de tres bloques (FR-001 a FR-003)
- [X] T024 [P] [US1] Implementar «Sobre mí» en `.github/profile/generator/sections/sobre_mi.py`: cuadrícula 2×2 con la escena a la derecha, y una columna en la variante estrecha (FR-006 a FR-008)
- [X] T025 [P] [US1] Implementar los botones de contacto en `.github/profile/generator/sections/contacto.py` (FR-032)
- [X] T026 [US1] Sustituir en `README.md` el hero, «Sobre mí» y «Contacto» por los bloques del contrato, con el H1 y la línea de texto real, el enlace a albertogm.dev y la invitación a colaborar. Eliminar la animación de texto, los separadores, los badges de visitas y ubicación y el pie ondulado (FR-004, FR-005, FR-009, FR-019 y FR-020)
- [X] T027 [US1] Registrar las tres secciones en `.github/profile/build.py`, generar las imágenes en `.github/assets/generated/` y corregir lo que no encaje a 846 y 360 px
- [X] T028 [US1] Ejecutar `prepare_illustrations.py`, regenerar con las ilustraciones de `.github/assets/illustrations/` y comprobar que el texto del banner se lee sobre ellas (depende de T018)

**Checkpoint**: historia 1 completa. `--check` solo debe señalar las secciones antiguas pendientes

---

## Phase 4: User Story 2 - Valorar las tecnologías por áreas (Priority: P2)

**Goal**: 19 tecnologías en cuatro grupos y cuatro proyectos con descripción y enlace.

**Independent Test**: un visitante localiza una base de datos, una herramienta y una metodología usando
solo el stack, y llega a un repositorio con un clic desde su tarjeta.

### Implementation for User Story 2

- [X] T029 [P] [US2] Copiar a `.github/assets/logos/` los logos de Devicon de las tecnologías de FR-010, con la versión clara de GitHub, y su licencia
- [X] T030 [P] [US2] Dibujar `.github/assets/logos/scrum.svg`, `.github/assets/logos/kanban.svg` y `.github/assets/logos/agile.svg` en naranja y dorado, según `research.md` §9
- [X] T031 [US2] Añadir a `.github/profile/generator/content.py` los grupos, según `data-model.md` `Grupo y tecnología.grupos.titulo`, `Grupo y tecnología.tecnologias.nombre` y `Grupo y tecnología.tecnologias.logo`, y los proyectos, según `data-model.md` `Proyecto destacado.nombre`, `Proyecto destacado.descripcion` y `Proyecto destacado.url`
- [X] T032 [US2] Añadir a `.github/profile/content.toml` las 19 tecnologías de FR-010 y los cuatro proyectos con los textos de `contracts/readme-and-generator.md`
- [X] T033 [P] [US2] Implementar el stack en `.github/profile/generator/sections/stack.py`, con salto de fila automático de las baldosas y sin indicadores de nivel (FR-010, FR-012 y FR-013)
- [X] T034 [P] [US2] Implementar las tarjetas de proyecto en `.github/profile/generator/sections/proyectos.py` (FR-031)
- [X] T035 [US2] Sustituir en `README.md` las secciones de stack y proyectos por los bloques del contrato, con los proyectos después de las estadísticas (FR-022)
- [X] T036 [US2] Registrar ambas secciones en `.github/profile/build.py`, generar las imágenes y comprobar que las cuatro URL de proyectos responden

**Checkpoint**: historias 1 y 2 completas

---

## Phase 5: User Story 3 - Comprobar la actividad real (Priority: P3)

**Goal**: tres tarjetas con datos públicos reales que se actualizan solas.

**Independent Test**: las cifras coinciden con la cuenta pública según la sección 2 de quickstart.md, y un
token inválido da error sin modificar archivos.

### Tests for User Story 3

- [X] T037 [P] [US3] Crear `.github/profile/tests/test_stats.py` con los cálculos de `contracts/stats.md`: ejemplo de 388 de experiencia, cuenta a cero, porcentajes que suman 100, repositorios privados excluidos y respuesta parcial rechazada

### Implementation for User Story 3

- [X] T038 [P] [US3] Implementar las consultas en `.github/profile/generator/github_api.py` según `contracts/stats.md`, filtrando siempre lo público y fallando ante errores o datos parciales
- [X] T039 [US3] Implementar los cálculos en `.github/profile/generator/stats.py` y la lectura y escritura de `.github/profile/stats.json`, según `data-model.md` `Estadísticas de la cuenta.commits`, `Estadísticas de la cuenta.prs`, `Estadísticas de la cuenta.repos_contribuidos`, `Estadísticas de la cuenta.lenguajes`, `Estadísticas de la cuenta.dias`, `Estadísticas de la cuenta.total_anual` y `Estadísticas de la cuenta.actualizado` (depende de T038)
- [X] T040 [US3] Implementar en `.github/profile/generator/sections/estadisticas.py` las tres tarjetas: cifras con anillo de nivel, donut «Lenguajes en mis repos públicos» y «Activity Board» como máquina arcade, con la fecha de actualización (FR-014 y FR-016)
- [X] T041 [US3] Añadir `--stats` a `.github/profile/build.py`, sin tocar ningún archivo si falla la consulta (FR-018)
- [X] T042 [US3] Sustituir en `README.md` las estadísticas, los trofeos y la serpiente por el bloque del contrato, con las cifras y la regla del nivel en texto (FR-021)
- [X] T043 [P] [US3] Crear `.github/workflows/profile.yml` según «Workflow» de `contracts/stats.md`, con `--check`, pytest, rebase previo y un único commit solo si hay cambios, y eliminar `.github/workflows/snake.yml`
- [X] T044 [US3] Generar las estadísticas reales y completar la sección 2 de `quickstart.md`, incluida la prueba con token inválido

**Checkpoint**: todo el README usa el nuevo diseño y `--check` termina sin errores

---

## Phase 6: User Story 4 - Mantener el perfil sin rehacerlo (Priority: P3)

**Goal**: Alberto puede cambiar textos y tecnologías sin ayuda.

**Independent Test**: Alberto cambia una tarjeta, añade una tecnología y quita otra en menos de 10
minutos, siguiendo solo la guía.

### Implementation for User Story 4

- [X] T045 [P] [US4] Escribir la guía `.github/profile/README.md`: instalación, `git pull` previo, cómo cambiar textos, tecnologías, proyectos e ilustraciones, comandos, licencias y procedencia según `data-model.md` `Ilustración.Origen`
- [X] T046 [P] [US4] Crear `.github/profile/tests/test_maintenance.py`: al cambiar una tarjeta o añadir una tecnología solo cambian las imágenes y los bloques afectados, y las ilustraciones quedan intactas
- [ ] T047 [US4] (Alberto) Seguir la sección 3 de `quickstart.md` solo con `.github/profile/README.md`, y corregir en la guía lo que no quede claro

**Checkpoint**: las cuatro historias funcionan por separado

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: verificación del principio IX, publicación y limpieza

- [X] T048 Ejecutar la sección 1 de `quickstart.md` y anotar el peso de cada imagen y el total por visita en `specs/001-dark-gamified-readme/quickstart.md`
- [ ] T049 (Alberto) Completar la revisión visual de la sección 4 de `quickstart.md` en la rama subida: 3 anchos, 2 temas, enlaces, imágenes bloqueadas y comparación con la referencia
- [ ] T050 (Alberto) Mostrar el README a cinco personas y anotar los resultados de SC-001 y SC-002 en `specs/001-dark-gamified-readme/quickstart.md`
- [X] T051 Corregir en `.github/profile/` lo detectado en T048 a T050 y repetir las comprobaciones afectadas
- [X] T052 (Alberto) Aprobar la fusión en `main`, ejecutar `.github/workflows/profile.yml` y completar la sección 5 de `quickstart.md` en `https://github.com/albergm02`
- [X] T053 (Alberto) Aprobar la limpieza, y entonces eliminar la carpeta `assets/` y la rama remota `output` (depende de T052)

---

## Dependencies & Execution Order

### Phase Dependencies

```text
Setup → Foundational → US1 → US2 → US3 → US4 → Polish
                         └── US2 y US3 pueden ir en cualquier orden ──┘
```

- **Foundational** bloquea todas las historias. T008 decide si se mantiene la técnica prevista.
- **US1, US2 y US3** solo dependen de Foundational. Comparten `content.py`, `content.toml`, `build.py` y
  `README.md`, así que las tareas que tocan esos archivos se hacen de una en una.
- **US4** necesita las secciones de US1 y US2 para probar el mantenimiento.
- **Polish** necesita todas las historias y las ilustraciones definitivas (T028).

### Within Each User Story

- Recursos y modelo de contenido, después `content.toml`, secciones, README y generación.
- T018 no bloquea a nadie salvo a T028: mientras tanto se usan paneles provisionales.

### Parallel Opportunities

- **Setup**: T002 a T005.
- **Foundational**: T009 a T012. Después, T016 y T017.
- **US1**: T018 a T020, y más tarde T023 a T025.
- **US2**: T029 y T030, y más tarde T033 y T034.
- **US3**: T037, T038 y T043.
- **US4**: T045 y T046.

---

## Parallel Example: User Story 1

```text
Task: "T023 Hero en .github/profile/generator/sections/hero.py"
Task: "T024 Sobre mí en .github/profile/generator/sections/sobre_mi.py"
Task: "T025 Contacto en .github/profile/generator/sections/contacto.py"
```

## Parallel Example: User Story 2

```text
Task: "T033 Stack en .github/profile/generator/sections/stack.py"
Task: "T034 Proyectos en .github/profile/generator/sections/proyectos.py"
```

## Parallel Example: User Story 3

```text
Task: "T037 Pruebas de cálculo en .github/profile/tests/test_stats.py"
Task: "T038 Consultas en .github/profile/generator/github_api.py"
Task: "T043 Workflow en .github/workflows/profile.yml"
```

## Parallel Example: User Story 4

```text
Task: "T045 Guía en .github/profile/README.md"
Task: "T046 Pruebas de mantenimiento en .github/profile/tests/test_maintenance.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Completar Setup y Foundational.
2. Completar la historia 1 y validarla en la rama.
3. El MVP sirve para revisar el diseño, pero **no se fusiona solo**: convivirían dos estilos y seguirían
   los servicios externos que prohíbe el principio VII.

### Incremental Delivery

1. Historia 1: primera revisión del estilo con Alberto.
2. Historia 2: stack y proyectos.
3. Historia 3: datos reales. Desde aquí `--check` debe pasar completo.
4. Historia 4: guía de mantenimiento.
5. Verificación, fusión y limpieza.

---

## Notes

- Cada subida a GitHub es pública, incluso en una rama. La primera necesita el visto bueno de Alberto.
- Conviene hacer un commit al cerrar cada tarea o grupo lógico.
- Si una tarea contradice un contrato, manda el contrato.
