# Guía de mantenimiento del perfil

El README del perfil no se escribe a mano: se **genera** a partir de un único archivo de contenido,
`content.toml`. Cambias un texto, ejecutas un comando y se actualizan las imágenes, el texto
alternativo y la versión en texto de cada sección. Las ilustraciones no se tocan.

```text
content.toml ─┐
logos/        ├─► build.py ─► .github/assets/generated/*.svg  +  README.md
ilustraciones ┤
stats.json   ─┘        ▲
                       └── el workflow actualiza stats.json cada 12 horas
```

## Antes de empezar

Un workflow guarda cambios automáticos en `main` cada 12 horas. **Haz siempre `git pull` antes de editar**
o tendrás conflictos.

```powershell
git pull
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r .github/profile/requirements-dev.txt
```

## Qué se edita y qué no

| Se edita | No se edita a mano |
|---|---|
| `.github/profile/content.toml` | `README.md`, entre los comentarios `<!-- perfil:… -->` |
| Logos en `.github/assets/logos/` | `.github/assets/generated/` (SVG generados) |
| Originales en `.github/profile/originals/` | `.github/profile/stats.json` |

Fuera de los comentarios `<!-- perfil:… -->`, el README sí se puede editar con libertad.

## Cómo cambiar cada cosa

Después de cualquier cambio: `python .github/profile/build.py` y revisa `git status`.

### El texto de una tarjeta de «Sobre mí»

Edita `descripcion` en la tabla `[[tarjetas]]` correspondiente. En la versión ancha caben **2 líneas**.
Si no caben, el generador falla y nombra la tarjeta: acorta el texto.

### Añadir o quitar una tecnología

1. Añade su logo en SVG a `.github/assets/logos/` (con un nombre en minúsculas, por ejemplo `rust.svg`).
   Apunta su origen y licencia en `.github/assets/logos/LICENSES.md`.
2. En `content.toml`, añádela al grupo que toque:

   ```toml
   { nombre = "Rust", logo = "rust.svg" },
   ```

3. Para quitarla, borra su línea. Los nombres no se pueden repetir.

**No se admiten niveles de dominio** (barras, porcentajes o estrellas): el generador los rechaza.
Los cuatro grupos son fijos: Backend, Bases de datos, Herramientas y Metodología.

### Proyectos destacados

Edita `[[proyectos]]`. El `nombre` debe ser igual al del repositorio y la `url`, exactamente
`https://github.com/albergm02/<nombre>`. La descripción (2 líneas) debe ser fiel al repositorio.

### Banner, píldora y datos de contacto

- Banner y píldora: tabla `[perfil]`. El saludo se escribe sin emojis (`¡HOLA, SOY`): el generador añade los ✨.
- Contacto: `[[contacto]]`. Hay cuatro canales; la URL empieza por `https://` o `mailto:`.

### Cambiar una ilustración

1. Genérala con los prompts de `specs/001-dark-gamified-readme/contracts/illustrations.md` (siempre
   **sin texto** dentro de la imagen).
2. Guarda el original en `.github/profile/originals/` con el nombre exacto de la ilustración
   (`banner-salamanca`, `banner-escritorio`, `escena-desarrollador`, `icono-formacion`,
   `icono-experiencia`, `icono-backend` o `icono-comunidad`), en `.png`, `.jpg` o `.webp`.
3. `python .github/profile/prepare_illustrations.py` recorta al centro y convierte a WebP.
4. `python .github/profile/build.py`
5. Actualiza `.github/assets/illustrations/ORIGEN.md` con la herramienta, la fecha y el plan usado.

La carpeta `originals/` no se sube a git.

## Comandos

| Comando | Qué hace | Red |
|---|---|---|
| `python .github/profile/build.py` | Regenera imágenes y README con las últimas estadísticas guardadas | No |
| `python .github/profile/build.py --check` | Comprueba todo sin escribir nada | No |
| `python .github/profile/build.py --stats` | Además, consulta GitHub y actualiza `stats.json` (necesita `GITHUB_TOKEN`) | Sí |
| `python .github/profile/build.py --draft` | Escribe aunque queden avisos. Solo para ver el diseño en local | No |
| `python .github/profile/prepare_illustrations.py` | Convierte los originales de las ilustraciones | No |
| `pytest .github/profile/tests` | Ejecuta las pruebas | No |

Con `--stats` en local:

```powershell
$env:GITHUB_TOKEN = gh auth token
python .github/profile/build.py --stats
Remove-Item Env:GITHUB_TOKEN
```

## Estadísticas y nivel

Solo cuentan los datos **públicos** de la cuenta. Se actualizan solas cada 12 horas.

- **Puntos** = commits + pull requests.
- **Nivel** = parte entera de `√(puntos / 10)`. El nivel N empieza en `10·N²` puntos.
- El anillo muestra el avance hasta el siguiente nivel.
- **Lenguajes**: bytes en los repositorios públicos propios, sin forks. Se muestran los 5 primeros y
  el resto como «Otros».

Si falla la consulta a GitHub, no se modifica ningún archivo y siguen publicados los últimos datos válidos.

## El workflow automático

`.github/workflows/profile.yml` se ejecuta cada 12 horas, a mano (pestaña Actions) y cuando cambias el
generador, el contenido o los recursos en `main`. Pasa las pruebas, regenera, valida y, si hay cambios,
guarda **un único commit** firmado por `github-actions[bot]`.

## Si algo falla

| Mensaje | Qué hacer |
|---|---|
| `El texto ocupa 3 líneas y el máximo es 2` | Acorta esa descripción |
| `no cabe en … px` | Acorta el texto o el nombre que indica |
| `no existe .github/assets/logos/…` | Añade el logo o corrige el nombre del archivo |
| `solo se admiten nombre y logo (no se muestran niveles)` | Quita el campo extra de esa tecnología |
| `Queda una ilustración provisional` | Falta una ilustración: ver «Cambiar una ilustración» |
| `HTML no permitido` o `Imagen de un servicio no permitido` | Se ha editado el README fuera de los marcadores con algo que GitHub o la constitución no permiten |
| `El README no está al día` | Ejecuta `python .github/profile/build.py` sin `--check` |
| `GitHub respondió 401` | El token no es válido |
| `Falta stats.json` | Ejecuta `build.py --stats` |

## Reglas del proyecto

El diseño obedece a la constitución (`.specify/memory/constitution.md`): solo HTML permitido por GitHub,
paleta fija, texto alternativo en todas las imágenes, menos de 500 KB por imagen y nada de servicios
externos. `build.py --check` comprueba todo lo que se puede comprobar automáticamente.

## Licencias y origen de los recursos

- Fuentes (Inter): `.github/profile/fonts/OFL.txt`.
- Logos y emojis: `.github/assets/logos/LICENSES.md`.
- Ilustraciones: `.github/assets/illustrations/ORIGEN.md`.
