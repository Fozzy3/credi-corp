<p align="center"><img src="docs/assets/banner.svg" width="100%" alt="Data Hackathon: Python + SQL kit, first used at Credicorp Value Finders"></p>

**data-hackathon** is a ready-made environment for **data hackathons** (Python + SQL): EDA in minutes, a defensible baseline in half an hour, a pitch in an hour. It was built for 6-hour challenges with real business data, a leaderboard and a "twist along the way". Its first use was **Value Finders**, the Data Hackathon of Credicorp Capital (Bogotá, 18 September 2026), and the repo also holds what was built that day: a data-to-decision pipeline, a decision dashboard and a website with a chatbot. The event sheet, a reading between the lines and checklists are in [`eventos/`](eventos/2026-09-18-credicorp-value-finders.md).

> **Status:** finished in 2026. Kept as an archive; not maintained.

Live site: **https://fozzy3.github.io/Credi-corp/** (presentation, Monte Carlo simulator and chat) and **https://fozzy3.github.io/Credi-corp/dashboard/** (decision dashboard).

<p align="center"><img src="docs/assets/screenshot-web.jpg" width="85%" alt="The Value Finders proposal page with three client recommendations and the chat panel"></p>

## What it does

- A method for a 6-hour challenge (`playbook/`): schedule, intake, EDA, Credicorp domain, finding to value, pitch, twists and teamwork.
- A small Python toolbox (`src/hack/`): load any file into pandas or DuckDB, profile it, clean Colombian amounts and dates, fit an honest LightGBM baseline with lift, and plot in one style for the deck.
- Six Claude Code agents (`.claude/agents/`) that read the playbook before acting.
- For Value Finders 2026: cleaning and signals in SQL, a decision step that checks portfolios against each client's mandate, an offline decision dashboard and a Marp pitch.
- A static website with KPIs, prices, risk/return, macro, events and client profiles, plus a chat that calls DeepInfra from the browser with the data as context.

```mermaid
flowchart LR
  R[7 raw CSV files] --> C[sql/01_limpieza.sql]
  C --> S[sql/02_senales.sql]
  S --> D[src/hack/decision.py]
  D --> B[dashboard/index.html]
  D --> P[HALLAZGOS.md, deck/]
```

## Stack

Python 3.12 · uv · DuckDB · SQL · pandas · Polars · scikit-learn · LightGBM · SHAP · statsmodels · Matplotlib · Plotly · Marp · HTML/JS · DeepInfra (Llama 3.3 70B) · GitHub Pages

## Run it

Untested since 2026.

### Start (2 minutes)

```bash
git clone <this-repo> && cd data-hackathon
uv sync              # creates .venv with Python 3.12 and everything needed (uv downloads Python if missing)
uv run pytest        # tests green = toolbox ready
make lab             # JupyterLab; or open notebooks/00_plantilla.py in VS Code as a notebook
```

Without `uv`: `pip install uv`. Windows, Mac and Linux work the same.

### Value Finders 2026: from data to decision

```bash
make decision        # ≈10 s: cleans (SQL), computes signals (SQL), decides (Python) and writes everything below
uv run pytest        # tests: cleaning on dirty toy data + mandate and sizing logic
```

| Step | File | What it does |
|---|---|---|
| 1. Cleaning | `sql/01_limpieza.sql` | 7 raw CSV → clean tables + `dq` log (15 problems, each with its rule and count) |
| 2. Signals | `sql/02_senales.sql` | risk, TTM fundamentals and abnormal return per event, at the close of the last day |
| 3. Decision | `src/hack/decision.py` | evidence score → 57,744 portfolios checked against the mandate → size by probability of breaking the maximum drawdown |
| 4. Dashboard | `src/hack/dashboard.py` → `dashboard/index.html` | one offline file, a tab per client, the jury's 5 questions in order |
| 5. Pitch | `HALLAZGOS.md`, `deck/pitch.md`, `deck/qa.md`, `deck/img/*.png` | `make deck` |

The data goes in `data/dataset_start/` (gitignored). The judgement parameters (high-volatility threshold, confidence, caps) are constants at the top of `decision.py`.

### Landing page and chatbot

```bash
make web          # regenerates web/data.js and opens web/index.html (static page, no server)
```

Left: KPIs, prices rebased to 100, risk/return, macro, events and profiles. Right: a chat that calls DeepInfra directly from the browser with `data.js` as context. The API key is asked for the first time and stays in that browser's `localStorage`, never in the file. Model: the `MODEL` constant in `web/index.html` (Llama 3.3 70B).

### With Claude Code

```
claude
> usa el agente explorador sobre data/raw
> usa el agente cazador-de-valor con HALLAZGOS.md
> usa el agente modelador: target <x>, tabla <y>, fecha <z>
> usa el agente narrador para armar deck/pitch.md
> usa el agente jurado sobre deck/pitch.md
```

`CLAUDE.md` has the repo rules; the agents read the playbook before acting.

### Helpers

```python
from hack import load, profile, clean, model, plots

con = load.duck("data/raw")                  # each file = one SQL view
df = load.read("data/raw/clientes.csv")      # csv/xlsx/parquet/json; latin-1 and ';' handled
profile.report(df, "clientes")               # dtypes, nulls, cardinality, ranges, candidate keys
df = clean.dates(clean.columns(df)); df["saldo"] = clean.money(df["saldo"])
r = model.baseline(df, "churn", drop=("id",), time_col="fecha")   # AUC/F1/RMSE per fold + oof
model.lift(df["churn"], r.oof)               # "reviewing 20 % we capture X %"
plots.setup(); plots.save(fig, "01_principal")
```

## The method in five lines

1. **Intake (30 min):** the challenge in one sentence, ten questions for the organiser, roles, table inventory.
2. **EDA (60 min):** grain, keys, validated joins, leakage identified, five base questions with numbers.
3. **Pick one hypothesis (30 min):** value × feasibility × evidence matrix. Only one.
4. **Build (2 h):** analysis or honest baseline, quantified in COP with assumptions and three scenarios.
5. **Pitch (90 min):** 7 slides, one number repeated three times, a decision with an owner, two rehearsals, an attack by the `jurado` agent.

Details in [`playbook/00-cronograma-6h.md`](playbook/00-cronograma-6h.md).

## Deployment (GitHub Pages)

GitHub Pages serves the `main` branch root:

| Published path | What it is | How it is regenerated |
|---|---|---|
| `/` | Redirects to `web/` | — |
| `/web/` | Presentation, Monte Carlo simulator and chat | `make web` |
| `/dashboard/` | Decision dashboard, one tab per client | `make decision` |

`.github/workflows/pages.yml` (deploy through GitHub Actions) is still in the repo from an earlier setup. The DeepInfra key is not in the repo: it is pasted in the browser the first time the chat is used.

## Reuse in the next hackathon

Copy `eventos/` with the new sheet, adapt `playbook/03-dominio-*.md` to the business, and that's it. Everything else is generic.

## Structure

```
playbook/        the method: 6 h schedule, intake, EDA, Credicorp domain, finding→value, pitch, twists, team
.claude/agents/  six Claude Code agents: explorador, analista-sql, cazador-de-valor, modelador, narrador, jurado
src/hack/        load, profile, clean, model, plots, plus decision, dashboard and web for Value Finders
sql/             01_limpieza.sql, 02_senales.sql and recetas.md (Pareto, series, cohorts, RFM, churn, pivots,
                 ASOF join, join validation, Colombian amounts)
notebooks/       template with cells in schedule order, and a robustness notebook
deck/            Marp pitch with script, Q&A and images; `make deck` → PDF
HALLAZGOS.md     the team's living document: challenge in one sentence, inventory, hypotheses, findings with
                 evidence and value
eventos/         one sheet per hackathon
web/             static site and data.js (GitHub Pages)
dashboard/       decision dashboard (GitHub Pages)
tests/           toolbox, decision logic and web data
data/            raw/ and processed/, gitignored
```

Images from the pitch: [architecture](deck/img/arquitectura.png), [dashboard](deck/img/dashboard.png), [prices](deck/img/precios.png), [frontier](deck/img/frontera.png), [divergence](deck/img/divergencia.png).

## Credits

Carlos Mora ([@Fozzy3](https://github.com/Fozzy3)).
