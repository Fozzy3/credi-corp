# %% [markdown]
# # Reto: <nombre>  ·  Equipo: <nombre>
# **Pregunta de negocio (una frase):** ...
# **Decisión que habilita:** quién hace qué distinto el lunes.
#
# Convención: un archivo por persona (`notebooks/<nombre>_<tema>.py`) para no pelear en git.
# Se abre como notebook en VS Code / Jupyter (celdas `# %%`).

# %%
import pandas as pd
import matplotlib.pyplot as plt
from hack import clean, load, model, plots, profile

plots.setup()
pd.set_option("display.max_columns", 100)
pd.set_option("display.width", 200)

# %% [markdown]
# ## 1. Inventario (min 0-20): ¿qué tablas hay, qué es una fila, cuál es la llave?

# %%
con = load.duck("data/raw")
con.sql("show tables")

# %%
for t in con.sql("show tables").df()["name"]:
    profile.report(con.table(t).df(), t)

# %% [markdown]
# ## 2. Limpieza mínima (min 20-40): solo lo que bloquea las preguntas

# %%
# df = clean.dates(clean.columns(con.table("ventas").df()))
# df["valor"] = clean.money(df["valor"])

# %% [markdown]
# ## 3. Cinco preguntas que siempre valen (min 40-90)
# 1. ¿Quién concentra el valor? (Pareto 80/20 por cliente/producto/asesor)
# 2. ¿Qué cambió en el tiempo? (tendencia, estacionalidad, quiebres)
# 3. ¿Qué segmento se comporta distinto? (y por qué importa)
# 4. ¿Dónde se pierde valor? (embudo, fuga, redenciones, errores)
# 5. ¿Qué predice X? (solo si X es una decisión que alguien toma)

# %%
# con.sql("""
# SELECT cliente, sum(valor) AS total,
#        sum(valor) / sum(sum(valor)) OVER () AS share
# FROM ventas GROUP BY 1 ORDER BY 2 DESC
# """).df().assign(acum=lambda d: d["share"].cumsum()).head(20)

# %% [markdown]
# ## 4. Hipótesis elegida (min 90-120) -> anotar en HALLAZGOS.md con evidencia

# %% [markdown]
# ## 5. Construcción (min 120-240): análisis profundo o baseline

# %%
# r = model.baseline(df, target="churn", drop=("id_cliente",), time_col="fecha")
# r.importance.head(15)
# model.lift(df["churn"], r.oof)

# %% [markdown]
# ## 6. Gráficos para el deck (uno por hallazgo, un número grande por gráfico)

# %%
# fig, ax = plt.subplots()
# ...
# plots.save(fig, "01_concentracion")
