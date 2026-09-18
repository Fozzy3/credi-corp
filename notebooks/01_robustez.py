# %% Robustness of the CL_02 recommendation to our own judgement calls (threshold of "alta volatilidad", pillar weights).
# Run: uv run python notebooks/01_robustez.py
from hack import decision as d

con = d.build()
cl = con.sql("select * from clients where client_id = 'CL_02'").df().iloc[0]


def show(label: str) -> None:
    x = d.decide(con, cl)
    w = x["weights"][x["weights"] > 0].sort_values(ascending=False)
    print(f"{label:34s} renta variable {x['share']:.0%} | cumplen {x['n_ok']:>6,} | " + ", ".join(f"{a} {v:.0%}" for a, v in w.items()))


for hv in (0.25, 0.30, 0.35):
    d.HIGH_VOL = hv
    show(f"alta volatilidad > {hv:.0%}")
d.HIGH_VOL = 0.30
for label, pw in [("riesgo 40 / calidad 40 / evento 20", {"calidad": 0.4, "riesgo": 0.4, "evento": 0.2}),
                  ("riesgo 60 / calidad 20 / evento 20", {"calidad": 0.2, "riesgo": 0.6, "evento": 0.2}),
                  ("riesgo 60 / calidad 40 / sin eventos", {"calidad": 0.4, "riesgo": 0.6, "evento": 0.0})]:
    d.PILLARS["CL_02"] = pw
    show(label)
