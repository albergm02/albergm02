# Quickstart: Validar el rediseño

Comprobaciones para demostrar que el rediseño funciona. Los comandos son para PowerShell, desde la raíz
del repositorio, y estarán disponibles cuando se implemente el plan.

## Requisitos

- Python 3.13 y GitHub CLI con la sesión iniciada.
- Rama `001-dark-gamified-readme` activa.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r .github/profile/requirements-dev.txt
```

## 1. Generación y comprobaciones automáticas

```powershell
python .github/profile/build.py
python .github/profile/build.py --check
pytest .github/profile/tests
```

**Esperado**: los tres terminan sin errores, y `git status` no muestra cambios al repetir el primero.

**Resultado verificado (2026-12-19)**: los tres terminan bien (84 pruebas pasan, 1 se omite porque ya existen las
ilustraciones) y repetir el generador no cambia nada.

| Imagen generada | Peso | | Imagen generada | Peso |
|---|---|---|---|---|
| `hero-ancho.svg` / `hero-estrecho.svg` | 218 KB | | `stack-ancho.svg` / `stack-estrecho.svg` | 139 KB |
| `sobre-mi-ancho.svg` | 255 KB | | `estadisticas-ancho.svg` / `-estrecho.svg` | 154 KB |
| `sobre-mi-estrecho.svg` | 256 KB | | `proyecto-*.svg` (4) | 41 a 49 KB |
| `contacto-*.svg` (4) | 3 a 7 KB | | **Total por visita** | **964 KB de 2.048 KB** |

La imagen más pesada es `sobre-mi-estrecho.svg` (256 KB), menos de la mitad del límite de 500 KB. El total
cuenta de cada `<picture>` solo la variante más pesada, porque una visita descarga una.

## 2. Estadísticas reales (historia 3)

```powershell
$env:GITHUB_TOKEN = gh auth token
python .github/profile/build.py --stats
Remove-Item Env:GITHUB_TOKEN
```

**Esperado**: las cifras siguen las reglas de [contracts/stats.md](contracts/stats.md) y los PRs
coinciden con esta búsqueda pública:
`https://github.com/search?q=author%3Aalbergm02+is%3Apublic&type=pullrequests`

**Prueba de fallo**: con `$env:GITHUB_TOKEN = "invalido"`, el comando da error y `git status` no muestra
cambios nuevos.

**Resultado verificado (2026-12-19)**:

| Comprobación | Resultado |
|---|---|
| Commits, PRs y repos | 382, 6 y 10: coinciden con una consulta independiente a la API |
| Nivel | 6 (388 de 490 puntos, 22 % de avance), como en `contracts/stats.md` |
| Token inválido | Sale con código 3 y «GitHub respondió 401»; `git status` idéntico y sin `stats.json` |
| Sin `GITHUB_TOKEN` | Sale con código 2 y pide la variable |
| Repos privados | Descartados en `stats.compute`, con pruebas que usan repos privados simulados |

Pendiente de comprobar en GitHub tras fusionar: la ejecución del workflow (sección 5) y que su token
reproduce las mismas cifras públicas.

## 3. Mantenimiento (historia 4)

1. Cambia la descripción de una tarjeta en `content.toml` y añade una tecnología.
2. Ejecuta el generador.

**Esperado**: cambian la imagen, el texto alternativo y el bloque en texto, sin tocar las
ilustraciones. Con una descripción demasiado larga, el error indica qué campo acortar.

## 4. Revisión visual en GitHub (historias 1 y 2)

Con la rama subida, abre
`https://github.com/albergm02/albergm02/blob/001-dark-gamified-readme/README.md`.

| Pantalla | Modo oscuro | Modo claro |
|---|---|---|
| Escritorio, 1440 px | [ ] | [ ] |
| Tableta, 800 y 1024 px | [ ] | [ ] |
| Móvil, 360 px | [ ] | [ ] |

En cada casilla: nada cortado, sin scroll horizontal, bordes visibles y textos legibles sin ampliar. La
vista de archivo no tiene la barra lateral del perfil, así que la columna es más ancha que en
producción.

Además:

- [ ] Todos los enlaces abren su destino.
- [ ] Con las imágenes bloqueadas se entienden el rol, la empresa, la formación y el stack.
- [ ] El diseño coincide con la referencia en orden y distribución.
- [ ] Cinco personas lo ven 5 segundos: al menos 4 aciertan el rol, la ubicación y dos tecnologías, y al
      menos 4 lo ven más claro que el actual.

## 5. Después de fusionar en `main`

```powershell
gh workflow run profile.yml
gh run watch
```

**Esperado**: el workflow termina bien y, si los datos han cambiado, crea un único commit. Abre
`https://github.com/albergm02` y repite la tabla del punto 4, ya con la barra lateral.

**Si algo se ve roto**: `git revert` de la fusión devuelve el README anterior. Por eso la rama `output`
y los assets antiguos no se borran hasta completar esta comprobación.

**Resultado verificado (2026-12-19)**:

| Comprobación | Resultado |
|---|---|
| Ejecución del workflow tras la fusión (`push` a `main`) | Termina bien en 26 s: pruebas, consulta, generación y validación |
| Commit automático | Uno solo, firmado por `github-actions[bot]`, con las cifras nuevas |
| Cifras del workflow frente a las locales | Difieren solo por la actividad del propio día (+11 commits, +1 PR): las reglas coinciden |
| Perfil publicado, escritorio, tema oscuro | Las seis secciones se ven con la barra lateral real |
| Perfil publicado, 500 px | Variante estrecha, sin texto cortado ni scroll horizontal |
| Pendiente de revisión manual (T049) | Modo claro, tableta, móvil real a 360 px y enlaces |

**Limpieza (T053)**: tras confirmar que nada los usa, se eliminaron la carpeta `assets/` (banner, ilustración y
separador del diseño anterior) y la rama `output` (último commit `310db62`, con la serpiente de
contribuciones). Para recuperar la rama: `git push origin 310db62:refs/heads/output`, mientras GitHub conserve
ese commit; los archivos de `assets/` siguen en el historial anterior a `e750c69`.
