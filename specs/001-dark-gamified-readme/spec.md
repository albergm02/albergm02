# Feature Specification: Rediseño oscuro, ilustrado y gamificado del README de perfil

**Feature Branch**: `001-dark-gamified-readme`

**Created**: 2026-12-19

**Status**: Draft

**Input**: User description: "Rediseñar el README de mi perfil de GitHub (repo albergm02/albergm02) para pasar del diseño actual, minimalista en tonos melocotón, a un diseño oscuro, ilustrado y «gamificado» con acento naranja, que transmita personalidad, origen (Salamanca) y perfil técnico de backend de un vistazo."

**Referencia visual**: [target-design.png](../../.github/assets/reference/target-design.png). Es una
maqueta: guía la estructura y el estilo, pero sus textos y cifras NO se copian, porque contienen
erratas y datos inventados.

## Contexto

El README actual es correcto pero genérico: banner plano en tonos melocotón, una animación de texto
que se corta («Junior Backen»), una lista de viñetas en «Sobre mí» y badges pequeños para el stack.
El objetivo es que quien entre al perfil entienda en menos de 5 segundos quién es Alberto, dónde
está, qué hace y con qué tecnologías trabaja, y que además lo recuerde.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Entender el perfil de un vistazo (Priority: P1)

Como reclutador, quiero ver de inmediato el rol, la empresa y el stack principal de Alberto para
decidir si contacto con él.

**Why this priority**: es la razón de ser del perfil. El hero y «Sobre mí» ya aportan valor por sí
solos, aunque el resto no cambie.

**Independent Test**: se publica solo el hero y «Sobre mí», se enseñan 5 segundos a alguien que no
conoce a Alberto y se le pregunta quién es, dónde está, qué hace y con qué tecnologías trabaja.

**Acceptance Scenarios**:

1. **Given** un visitante en escritorio, **When** abre el perfil, **Then** ve sin hacer scroll el
   nombre, el rol, las tecnologías principales y la relación con Salamanca.
2. **Given** un visitante que lee «Sobre mí», **When** recorre las cuatro tarjetas, **Then**
   encuentra la formación, el puesto en Insurea Technologies, la especialidad y los intereses, cada
   uno en 1 o 2 líneas.
3. **Given** un visitante interesado, **When** quiere saber más, **Then** encuentra en «Sobre mí» un
   enlace visible a albertogm.dev que funciona.
4. **Given** un reclutador que decide escribir a Alberto, **When** llega a «Contacto», **Then**
   encuentra su correo y su LinkedIn con enlaces que funcionan.
5. **Given** alguien que usa un lector de pantalla o no carga las imágenes, **When** recorre el
   README, **Then** recibe la misma información que transmiten el banner y las tarjetas.

---

### User Story 2 - Valorar las tecnologías por áreas (Priority: P2)

Como desarrollador visitante, quiero ver las tecnologías agrupadas por área para valorar rápidamente
la experiencia de Alberto.

**Why this priority**: completa la decisión de contactar, pero solo después de entender el perfil.

**Independent Test**: se pide a un visitante que localice una base de datos, una herramienta y una
metodología concretas usando solo la sección de stack.

**Acceptance Scenarios**:

1. **Given** la sección de stack, **When** el visitante la consulta, **Then** ve cuatro grupos con
   subtítulo: Backend, Bases de datos, Herramientas y Metodología.
2. **Given** cualquier tecnología, **When** el visitante la mira, **Then** ve su logo y su nombre
   escrito, de modo que no depende de reconocer el logo.
3. **Given** «Proyectos destacados», **When** el visitante elige un proyecto, **Then** entiende de
   qué trata por su descripción y llega al repositorio con un clic.

---

### User Story 3 - Comprobar la actividad real (Priority: P3)

Como desarrollador visitante, quiero ver la actividad real de Alberto en GitHub para valorar su
experiencia con datos.

**Why this priority**: aporta confianza, pero depende de datos que cambian y es la parte más costosa.

**Independent Test**: se comparan las cifras mostradas con las de la cuenta en GitHub y se comprueba,
tras nueva actividad, que cambian sin intervención manual.

**Acceptance Scenarios**:

1. **Given** la sección de estadísticas, **When** el visitante la consulta, **Then** ve tres tarjetas
   del mismo estilo: estadísticas generales, lenguajes más usados y «Activity Board».
2. **Given** nueva actividad en la cuenta, **When** pasan como máximo 24 horas, **Then** las cifras la
   reflejan sin que nadie las edite.
3. **Given** un fallo en la actualización, **When** un visitante abre el perfil, **Then** ve los
   últimos datos válidos y nunca una imagen rota ni cifras vacías.

---

### User Story 4 - Mantener el perfil sin rehacerlo (Priority: P3)

Como dueño del perfil, quiero actualizar textos y tecnologías fácilmente, sin rehacer las imágenes
enteras.

**Why this priority**: no la perciben los visitantes, pero evita que el perfil quede desactualizado.

**Independent Test**: Alberto cambia el texto de una tarjeta, añade una tecnología y quita otra
siguiendo solo la documentación del repositorio.

**Acceptance Scenarios**:

1. **Given** un cambio de puesto, **When** Alberto edita el texto de la tarjeta de experiencia,
   **Then** la ilustración no tiene que volver a crearse.
2. **Given** una tecnología nueva, **When** Alberto la añade a un grupo, **Then** aparece con el mismo
   aspecto que las demás y el resto no se descoloca.

---

### Edge Cases

- **Modo claro**: las piezas oscuras deben conservar su contorno y ningún texto puede perderse sobre
  el fondo blanco.
- **Pantallas estrechas**: las cuadrículas y las filas de tarjetas no pueden obligar a hacer scroll
  horizontal ni reducir el texto hasta hacerlo ilegible.
- **Imágenes que no cargan**: el texto alternativo debe bastar para entender cada sección.
- **Poca actividad o datos a cero**: las tarjetas muestran el valor real, sin huecos ni adornos que
  lo disimulen.
- **Muchos lenguajes**: los minoritarios se agrupan como «Otros» y los porcentajes suman 100 %.
- **Textos largos o con tildes y «ñ»**: no se cortan ni se sustituyen caracteres.

## Requirements *(mandatory)*

### Functional Requirements

**Hero**

- **FR-001**: El README DEBE abrir con un banner a todo el ancho, con una ilustración nocturna de
  estilo pixel-art o isométrico: a la izquierda, el casco histórico de Salamanca con la catedral y
  los tejados iluminados; a la derecha, un rincón de desarrollador con monitores con código, lámpara
  cálida, plantas, estantería y un cohete.
- **FR-002**: El banner DEBE mostrar «✨ ¡HOLA, SOY ✨» en blanco, «ALBERTO GARCÍA!» en grande con
  degradado de naranja a dorado y el subtítulo «Junior Backend Developer • Python • MongoDB •
  Node.js • FastAPI».
- **FR-003**: El banner DEBE incluir una píldora de estilo videojuego con tres bloques separados:
  «📍 Salamanca, España», «Backend Explorer 🚀» y «Universidad de Salamanca 🎓».
- **FR-004**: La animación de texto escrito actual DEBE eliminarse.
- **FR-005**: El README DEBE tener un único título principal en texto real con el nombre de Alberto.

**Sobre mí**

- **FR-006**: La sección DEBE mostrar una cuadrícula de 2×2 tarjetas oscuras con borde sutil. Cada
  una lleva un icono ilustrado a la izquierda, un título con emoji y una descripción de 1 o 2 líneas.
- **FR-007**: Las tarjetas DEBEN contener:
  - 🎓 Formación: graduado en Ingeniería Informática por la Universidad de Salamanca.
  - 💼 Experiencia: Junior Backend Developer en Insurea Technologies (Python, Node.js), en equipo con
    Scrum y Kanban.
  - ⚡ Backend & APIs: desarrollo de APIs rápidas, microservicios y arquitectura de datos.
  - 🤝 Comunidad: interés por el código abierto, las metodologías ágiles y los nuevos retos.
- **FR-008**: A la derecha de la cuadrícula DEBE aparecer una ilustración isométrica de un
  desarrollador entre servidores y pantallas de neón, con un gato como detalle.
- **FR-009**: La sección DEBE incluir un enlace visible a https://albertogm.dev/.

**Stack tecnológico**

- **FR-010**: La sección DEBE agrupar las tecnologías en cuatro bloques con subtítulo:
  - Backend: Python (FastAPI, Flask), Node.js, JavaScript, TypeScript, C#, C++ y Linux.
  - Bases de datos: MongoDB, PostgreSQL y Redis.
  - Herramientas: Docker, Git, GitHub, Postman, VS Code y Jira.
  - Metodología: Scrum, Kanban y Agile.
- **FR-011**: Solo DEBEN aparecer tecnologías que Alberto use o haya usado de verdad.
  La lista de FR-010 está confirmada por él. C y Java, que figuran en el README actual, dejan de
  mostrarse.
- **FR-012**: Cada tecnología DEBE mostrarse como una baldosa oscura con su logo a color y su nombre
  escrito.
- **FR-013**: Las baldosas NO DEBEN mostrar barras, porcentajes ni otros indicadores de nivel de
  dominio.

**Estadísticas de GitHub**

- **FR-014**: La sección DEBE mostrar tres tarjetas en fila con el mismo estilo y acento naranja:
  - Estadísticas generales: commits totales, PRs, repositorios en los que ha contribuido y un
    indicador de nivel con anillo.
  - Lenguajes más usados: gráfico de donut con los nombres y porcentajes escritos. Se titula
    «Lenguajes en mis repos públicos» y muestra el reparto real, sin excluir ninguno a mano.
  - «Activity Board»: la cuadrícula de contribuciones presentada como una máquina arcade.
- **FR-015**: Todas las cifras DEBEN proceder de la cuenta real y actualizarse solas al menos una vez
  al día. Ninguna se escribe a mano.
- **FR-016**: El indicador de nivel DEBE calcularse con una regla fija y documentada a partir de esos
  datos. NO DEBE mostrar categorías subjetivas como «Intermediate Backend Dev».
- **FR-017**: Las estadísticas NO DEBEN depender de servicios ajenos a GitHub.
- **FR-018**: Si una actualización falla, DEBEN seguir visibles los últimos datos válidos.

**Elementos actuales**

- **FR-019**: Los separadores de puntos, el badge de visitas y el pie ondulado DEBEN eliminarse.
- **FR-020**: El badge de ubicación DEBE eliminarse, ya que su información pasa a la píldora del hero.
- **FR-021**: «Activity Board» DEBE sustituir a la serpiente de contribuciones, y los trofeos, la
  racha y el gráfico de actividad actuales DEBEN eliminarse.
- **FR-022**: Las secciones actuales «Proyectos destacados» y «Contacto» DEBEN mantenerse con el
  nuevo estilo, en ese orden y después de las estadísticas.

**Proyectos destacados y contacto**

- **FR-031**: «Proyectos destacados» DEBE mostrar una tarjeta por cada proyecto actual:
  Formula1_Fantasy, FastAPI-build-production-grade, SQLPlus-MongoDB y ThePerchRoute. Cada una lleva
  el nombre, una descripción de 1 o 2 líneas fiel al repositorio y un enlace a él.
- **FR-032**: «Contacto» DEBE ofrecer los canales actuales: correo, LinkedIn, Instagram y web. Cada
  uno lleva su nombre escrito y un enlace que funciona.

**Estilo y calidad**

- **FR-023**: El diseño DEBE ser coherente con el modo oscuro de GitHub, con acento naranja o ámbar y
  detalles dorados.
- **FR-024**: Todas las tarjetas DEBEN compartir familia tipográfica, radio de borde y grosor de
  borde.
- **FR-025**: El README DEBE ser legible en modo oscuro y claro, con un contraste mínimo de 4,5:1 en
  texto normal y 3:1 en texto grande.
- **FR-026**: El README DEBE leerse en móvil (360 px de ancho) sin scroll horizontal ni necesidad de
  ampliar.
- **FR-027**: Todas las imágenes DEBEN tener un texto alternativo que transmita su información.
- **FR-028**: Todo el contenido DEBE estar en español, salvo los nombres propios, los términos
  técnicos y las etiquetas elegidas por Alberto («Backend Explorer», «Activity Board»).
- **FR-029**: Cada imagen DEBE pesar menos de 500 KB, y todas juntas menos de 2 MB.
- **FR-030**: Los textos y las tecnologías DEBEN poder cambiarse sin volver a crear las
  ilustraciones, siguiendo unas instrucciones breves incluidas en el repositorio.

### Key Entities

- **Tarjeta de presentación**: icono, título y descripción breve. Hay cuatro en «Sobre mí».
- **Tecnología**: nombre, logo y grupo al que pertenece.
- **Proyecto destacado**: nombre, descripción breve y enlace al repositorio.
- **Canal de contacto**: nombre y enlace.
- **Estadísticas de la cuenta**: commits, PRs, repositorios con contribuciones, reparto de lenguajes,
  contribuciones por día y fecha de la última actualización.
- **Ilustración**: imagen original sin datos que caduquen. Son el banner, la escena del desarrollador
  y los iconos de las tarjetas.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Al menos 4 de 5 personas que no conocen el perfil dicen, tras verlo 5 segundos, el rol,
  la ubicación y dos tecnologías de Alberto.
- **SC-002**: Las mismas personas consideran el nuevo README más claro que el actual en al menos 4 de
  5 casos.
- **SC-003**: Una revisión completa en escritorio y móvil, en modo claro y oscuro, encuentra 0 textos
  cortados, 0 erratas, 0 enlaces rotos y 0 imágenes sin cargar.
- **SC-004**: El 100 % de las cifras coincide con los datos de la cuenta en el momento de la última
  actualización, que nunca tiene más de 24 horas en funcionamiento normal.
- **SC-005**: El 100 % de las imágenes tiene texto alternativo y, leyendo solo el texto, se obtienen
  el rol, la empresa, la formación y el stack completo.
- **SC-006**: Alberto cambia el texto de una tarjeta o añade una tecnología en menos de 10 minutos.
- **SC-007**: El hero, «Sobre mí», el stack y las estadísticas aparecen en el mismo orden y con la
  misma distribución que en la referencia al verlos en escritorio.
- **SC-008**: El contenido del hero se ve en menos de 3 segundos con una conexión 4G.

## Assumptions

- **Formación**: se usa «graduado», como en el README actual. La maqueta dice «estudiante».
- **Píldora del hero**: el primer bloque muestra la ubicación en vez de «Level 21», porque un nivel
  numérico sin base sería un dato inventado.
- **Datos contabilizados**: las estadísticas reflejan lo que la cuenta muestra públicamente, sin
  revelar nombres ni contenido de repositorios privados.
- **Modo claro**: las tarjetas e ilustraciones pueden seguir siendo oscuras en modo claro si
  cumplen el contraste y su borde se distingue.
- **Orden de las secciones**: hero, sobre mí, stack, estadísticas, proyectos y contacto. Es el orden
  recomendado por la constitución v2.0.0.
- **Móvil**: la distribución puede pasar a menos columnas; la fidelidad a la referencia se exige solo
  en escritorio.
- **Imagen de referencia**: es material de trabajo. Pesa 1,2 MB, no se enlaza desde el README y se
  retira antes de fusionar en `main`.

## Dependencies

- **Ilustraciones**: el banner, la escena del desarrollador y los iconos deben ser originales o tener
  una licencia que permita su uso. El plan debe decidir cómo se obtienen.
- **Constitución**: el diseño usa la paleta de la v2.0.0, que también admite logos oficiales a color
  e ilustraciones con colores propios.

## Out of Scope

- Cambiar la foto de perfil, la bio o los datos del lateral de GitHub.
- Crear una web externa.
- Añadir secciones que no aparezcan en la referencia, salvo «Proyectos destacados» y «Contacto», que
  ya existen.
