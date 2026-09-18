# data-hackathon

Entorno para hackathons de datos (Python + SQL). El evento dura 6 horas: todo lo que
hagas aquí se mide en minutos ahorrados y en claridad para el pitch.

## Reglas

- Idioma de documentos, hallazgos y deck: **español** (el panel es colombiano). Código y comentarios en inglés.
- Stack: `uv`, DuckDB para SQL, pandas/polars para transformar, LightGBM para baseline, matplotlib para el deck. No agregar dependencias sin motivo concreto.
- Datos solo en `data/raw/` (gitignored). Nunca imprimir filas con datos personales en documentos.
- Helpers en `src/hack/` (`load`, `profile`, `clean`, `model`, `plots`). Antes de escribir una función, mirar si ya existe ahí o en `sql/recetas.md`.
- Todo número que va a `HALLAZGOS.md` o al deck lleva su query o celda al lado.
- Fuga de información es descalificatoria: ninguna feature posterior al momento de la decisión.
- Un hallazgo fuerte > tres flojos. A las 4:00 se congela el análisis.
- KISS: notebooks cortos, funciones en `src/`, cero abstracciones especulativas.

## Flujo y agentes (`.claude/agents/`)

| Minuto | Agente | Qué produce |
|---|---|---|
| 0:30 | `explorador` | Inventario, grano, llaves, fuga, primeros números → `HALLAZGOS.md` |
| 0:30–4:00 | `analista-sql` | Preguntas de negocio → SQL → tablas con número e interpretación |
| 1:30 | `cazador-de-valor` | 3 hipótesis puntuadas → 1 elegida con plan de prueba y fórmula de valor |
| 2:00–4:00 | `modelador` | Baseline honesto, lift, importancia, traducción a negocio |
| 4:30 | `narrador` | `deck/pitch.md` + guion + `deck/qa.md` |
| 5:15 | `jurado` | Ataque al deck: 5 preguntas, 3 arreglos, veredicto |

Playbook completo en `playbook/` (leer `00-cronograma-6h.md` primero). Ficha del evento
en `eventos/`.

## Comandos

```bash
uv sync && uv run pytest                     # ambiente listo
uv run python -m hack.profile data/raw/*     # perfil de todos los archivos
make lab                                     # JupyterLab
make deck                                    # deck/pitch.pdf (Marp vía npx)
```
