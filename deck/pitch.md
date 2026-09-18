---
marp: true
theme: default
paginate: true
size: 16:9
style: |
  section { font-family: 'Inter', 'Segoe UI', sans-serif; padding: 56px 72px; }
  h1 { font-size: 1.9em; line-height: 1.15; }
  h2 { font-size: 1.5em; line-height: 1.2; }
  .big { font-size: 4.5em; font-weight: 800; color: #E4002B; line-height: 1; margin: 0.1em 0; }
  .sub { color: #5F6368; font-size: 0.85em; }
  .assump { font-size: 0.6em; color: #5F6368; position: absolute; bottom: 40px; left: 72px; right: 72px; }
  table { font-size: 0.8em; }
  img { max-height: 470px; }
---

<!-- Lámina 1 · 20 s · guion: "Somos [equipo]. En los datos de [X] encontramos que [hallazgo con número]…" -->

# [Equipo]

<div class="big">[NÚMERO PRINCIPAL]</div>

## [La oportunidad en una frase, con ese número]

<p class="sub">Value Finders · Credicorp Capital · 18 sep 2026</p>

---

<!-- Lámina 2 · 40 s · El problema en una cifra: qué duele, cuánto cuesta, quién lo sufre -->

# [Qué duele hoy, en una frase]

<div class="big">[CIFRA DEL DOLOR]</div>

[una frase: a quién le pasa y desde cuándo]

---

<!-- Lámina 3 · 45 s · Qué hicimos con los datos: grano, periodo, validación -->

# De [N] tablas a una lista de acción

```
[tabla A] ─┐
[tabla B] ─┼─► tabla maestra ([grano], [periodo]) ─► [análisis/modelo] ─► [lista/decisión]
[tabla C] ─┘
```

- Grano: [qué es una fila] · Periodo: [desde–hasta] · Validación: [temporal / k-fold]
- Sin columnas posteriores al momento de decidir

---

<!-- Lámina 4 · 75 s · Hallazgo principal: un gráfico, el número en el título -->

# [Conclusión con el número principal]

![](img/01_principal.png)

---

<!-- Lámina 5 · 45 s · Hallazgo de apoyo: segmento, lift o el porqué -->

# [Conclusión de apoyo con número]

![](img/02_apoyo.png)

---

<!-- Lámina 6 · 75 s · Decisión y valor. Esta lámina queda visible durante el Q&A -->

# [Quién] hace [qué] en [cuándo]

| Escenario | Supuesto clave | Valor anual |
|---|---|---|
| Conservador | [ ] | [COP] |
| **Base** | [ ] | **[COP]** |
| Optimista | [ ] | [COP] |

<div class="big">[VALOR BASE]</div>

<p class="assump">Supuestos: fee [x %] · conversión/retención [y %] · horizonte [z meses] · [otro]. Valor incremental, no total.</p>

---

<!-- Lámina 7 · 40 s · Cómo se implementa, qué falta, qué NO sabemos -->

# Primer paso en 30 días

- **Piloto:** [n] clientes/casos con [equipo], medir [métrica] en 60 días
- **Datos que faltan:** [1–2 concretos]
- **Riesgos:** [1–2]
- **Lo que no sabemos:** [1 frase honesta]
