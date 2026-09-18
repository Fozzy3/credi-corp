# data-hackathon

Entorno listo para **hackathons de datos** (Python + SQL): EDA en minutos, baseline
defendible en media hora, pitch en una hora. Hecho para retos de 6 horas con datos de
negocio reales, panel de líderes y un "giro en el camino".

Primer uso: **Value Finders**, el Data Hackathon de Credicorp Capital (Bogotá, 18 sep 2026).
Ficha del evento, lectura entre líneas y checklists en [`eventos/`](eventos/2026-09-18-credicorp-value-finders.md).

## Arranque (2 minutos)

```bash
git clone <este-repo> && cd data-hackathon
uv sync              # crea .venv con Python 3.12 y todo lo necesario (uv descarga Python si falta)
uv run pytest        # 6 tests verdes = toolbox lista
make lab             # JupyterLab; o abrir notebooks/00_plantilla.py en VS Code como notebook
```

Sin `uv`: `pip install uv`. Windows, Mac y Linux funcionan igual.

## Qué hay

```
playbook/      el método: cronograma 6 h, intake, EDA, dominio Credicorp, hallazgo→valor, pitch, giros, equipo
.claude/agents/  seis agentes de Claude Code: explorador, analista-sql, cazador-de-valor, modelador, narrador, jurado
src/hack/      load (cualquier archivo → pandas/DuckDB), profile (perfil + llaves), clean (montos COP, fechas dd/mm, columnas),
               model (baseline LightGBM + validación honesta + lift), plots (un estilo para el deck)
sql/recetas.md Pareto, series, cohortes, RFM, churn, pivots, ASOF join, validación de joins, montos colombianos
notebooks/     plantilla con las celdas en el orden del cronograma
deck/pitch.md  Marp, 7 láminas con guion; `make deck` → PDF
HALLAZGOS.md   el documento vivo del equipo: reto en una frase, inventario, hipótesis, hallazgos con evidencia y valor
eventos/       ficha por hackathon
data/          raw/ y processed/, gitignored
```

## El método en cinco líneas

1. **Intake (30 min):** el reto en una frase, diez preguntas al organizador, roles, inventario de tablas.
2. **EDA (60 min):** grano, llaves, joins validados, fuga identificada, cinco preguntas base con números.
3. **Elegir una hipótesis (30 min):** matriz valor × factibilidad × evidencia. Una sola.
4. **Construir (2 h):** análisis o baseline honesto, cuantificación en COP con supuestos y tres escenarios.
5. **Pitch (90 min):** 7 láminas, un número repetido tres veces, decisión con dueño, dos ensayos, ataque del `jurado`.

Detalle en [`playbook/00-cronograma-6h.md`](playbook/00-cronograma-6h.md).

## Con Claude Code

```
claude
> usa el agente explorador sobre data/raw
> usa el agente cazador-de-valor con HALLAZGOS.md
> usa el agente modelador: target <x>, tabla <y>, fecha <z>
> usa el agente narrador para armar deck/pitch.md
> usa el agente jurado sobre deck/pitch.md
```

`CLAUDE.md` tiene las reglas del repo; los agentes leen el playbook antes de actuar.

## Helpers

```python
from hack import load, profile, clean, model, plots

con = load.duck("data/raw")                  # cada archivo = una vista SQL
df = load.read("data/raw/clientes.csv")      # csv/xlsx/parquet/json; latin-1 y ';' resueltos
profile.report(df, "clientes")               # dtypes, nulos, cardinalidad, rangos, llaves candidatas
df = clean.dates(clean.columns(df)); df["saldo"] = clean.money(df["saldo"])
r = model.baseline(df, "churn", drop=("id",), time_col="fecha")   # AUC/F1/RMSE por fold + oof
model.lift(df["churn"], r.oof)               # "revisando el 20 % capturamos el X %"
plots.setup(); plots.save(fig, "01_principal")
```

## Landing + chatbot

En línea: **https://fozzy3.github.io/Credi-corp/** (GitHub Pages publica `web/` en cada push a `main`).

```bash
make web          # regenera web/data.js y abre web/index.html (página estática, sin servidor)
```

Izquierda: KPIs, precios base 100, riesgo/retorno, macro, eventos y perfiles. Derecha: chat
que llama a DeepInfra directo desde el navegador con `data.js` como contexto. La API key se
pide la primera vez y queda en el `localStorage` de ese navegador, nunca en el archivo.
Modelo: constante `MODEL` en `web/index.html` (Llama 3.3 70B).

## Reusar en el próximo hackathon

Copiar `eventos/` con la ficha nueva, ajustar `playbook/03-dominio-*.md` al negocio, y
listo. Todo lo demás es genérico.

## Value Finders 2026 · de datos a decisión

```bash
make decision        # ≈10 s: limpia (SQL), calcula señales (SQL), decide (Python) y escribe todo lo de abajo
uv run pytest        # 16 pruebas: limpieza sobre datos sucios de juguete + lógica de mandato y tamaño
```

| Paso | Archivo | Qué hace |
|---|---|---|
| 1. Limpieza | `sql/01_limpieza.sql` | 7 CSV crudos → tablas limpias + bitácora `dq` (15 problemas, cada uno con su regla y conteo) |
| 2. Señales | `sql/02_senales.sql` | riesgo, fundamentales TTM y retorno anormal por evento, al cierre del último día |
| 3. Decisión | `src/hack/decision.py` | puntaje de evidencia → 57.744 portafolios contra el mandato → tamaño por probabilidad de romper la caída máxima |
| 4. Dashboard | `src/hack/dashboard.py` → `dashboard/index.html` | un archivo offline, pestaña por cliente, las 5 preguntas del jurado en orden |
| 5. Pitch | `HALLAZGOS.md`, `deck/pitch.md`, `deck/qa.md`, `deck/img/*.png` | `make deck` |

Los datos van en `data/dataset_start/` (gitignored). Los parámetros de juicio (umbral de alta volatilidad, confianza, topes) son constantes al inicio de `decision.py`.

## Despliegue (GitHub Pages)

Cada `git push` a `main` que toque `web/` o `dashboard/` publica el sitio con `.github/workflows/pages.yml`:

| Ruta publicada | Qué es | Cómo se regenera |
|---|---|---|
| `/` | Presentación, simulador Monte Carlo y chat (`web/`) | `make web` |
| `/dashboard/` | Decision dashboard, una pestaña por cliente | `make decision` |

Una sola vez en GitHub: *Settings → Pages → Source: GitHub Actions*. La clave de DeepInfra no va en el repo: se pega en el navegador la primera vez que se usa el chat.
