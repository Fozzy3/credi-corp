---
marp: true
theme: default
paginate: true
size: 16:9
style: |
  section { font-family: 'Inter', 'Segoe UI', sans-serif; padding: 56px 72px; }
  h1 { font-size: 1.8em; line-height: 1.15; }
  h2 { font-size: 4.2em; font-weight: 800; color: #E4002B; line-height: 1; margin: 0.15em 0 0.1em; }
  .sub { color: #5F6368; font-size: 0.85em; }
  table { font-size: 0.85em; }
  blockquote { font-size: 0.62em; color: #5F6368; border-left: none; padding: 0; margin: 0.6em 0 0; }
  section.tres table, section.tres th, section.tres td, section.tres tr { border: none !important; background: transparent !important; }
  section.tres th { font-size: 2.4em; font-weight: 800; color: #E4002B; text-align: left; padding-right: 48px; }
  section.tres td { vertical-align: top; padding-right: 48px; }
---

<!-- _class: tres -->

<!--
0:00–0:35 · "Somos [equipo]. Tres clientes con tres deseos: alta ganancia, conservar el patrimonio y no meter todos los huevos en la misma canasta. Nuestra respuesta: los tres compran la misma canasta de cinco acciones; lo que cambia es cuánto. 50, 15 y 25 por ciento. El resto, en liquidez en la moneda de cada uno."
-->

# Tres clientes, una canasta, tres tamaños

| 50 % | 15 % | 25 % |
|---|---|---|
| **Alta ganancia** · Crecimiento Global | **Conservar patrimonio** · Patrimonio Estable | **No todos los huevos en una canasta** · Diversificación Regional |

> [Equipo] · Value Finders · Credicorp Capital · % del portafolio en renta variable; el resto en liquidez en la moneda del cliente

---

<!--
0:35–1:20 · "Qué compramos y por qué. Probamos si lo que subió sigue subiendo: en estos datos no, correlación cero. El riesgo sí se repite: 0,95. Así que elegimos por riesgo, por fundamentales y por cómo reaccionó el precio a los eventos. Andes y Atlas cayeron de precio pero su negocio mejora: EBITDA más 11 y más 30 por ciento. Pacifica y Sierra tuvieron choques graves y no se han recuperado: menos 21 y menos 17 por ciento. Esas no."
-->

# La canasta: negocio que mejora y riesgo bajo; fuera lo que no se recupera

| Comprar | % de la canasta | Por qué |
|---|---|---|
| Andes Consumer · Colombia | 30 % | subió +2,7 % en el estrés; EBITDA +11 % |
| Atlas Utilities · EE. UU. | 30 % | la menor volatilidad (15 %); EBITDA +30 % |
| Aurora Health · EE. UU. | 20 % | la menor caída máxima (−14 %) |
| Lima Financial · Perú | 10 % | caída contenida (−17 %) |
| Cordillera Energy · Colombia | 10 % | evento positivo confirmado (+13 %) |

> **Evitar:** Pacifica Digital (−21 % desde su evento) y Sierra Materials (−17 %) · Perseguir ganadores no funciona aquí: el momentum no predice (≈ 0); la volatilidad sí (0,95)

---

<!--
1:20–2:00 · "Cliente uno, alta ganancia: dólares, 18 meses, tolera caer 22 por ciento. Es el que más puede invertir: 50 por ciento. Simulamos 10.000 futuros: por cada 1.000 invertidos espera 1.094, con un rango de 890 a 1.299. Si invierte todo por partes iguales, rompe su propio límite en 38 de cada 100 futuros. Si acepta 27 por ciento de caída, sube a 65."
-->

# Alta ganancia: 50 % en acciones, el máximo que su límite de −22 % soporta

## 50 %

- Por cada 1.000 invertidos espera **1.094** en 18 meses (rango 890 – 1.299)
- Todo invertido rompe su límite en **38 de cada 100** futuros
- Si acepta −27 % de caída, sube a **65 %**

> CL_01 · Crecimiento Global · USD · 18 meses · 10.000 futuros simulados

---

<!--
2:00–2:45 · "Cliente dos, conservar patrimonio: pesos, 36 meses, tolera caer solo 10 por ciento. Ninguna de las ocho acciones cayó menos de 13,5 en el último año. Con todo invertido rompe su límite en más de 99 de cada 100 futuros. Por eso 15 por ciento, y 85 en liquidez en pesos. En el estrés de febrero, por cada 1.000 millones, eso fue perder 4 millones en vez de 79. Y no sacrifica casi nada: espera 1.143 contra 1.131 de quedarse en liquidez."
-->

# Conservar patrimonio: 15 % en acciones; con todo invertido rompe su límite en > 99 % de los futuros

## 15 %

- En el estrés de feb-2026 perdió **4 M** por cada 1.000 M; partes iguales, **79 M**
- Espera **1.143** en 36 meses (rango 1.051 – 1.236); solo liquidez: 1.131
- Si se exige más certeza o vuelve el estrés, baja a **10 %**

> CL_02 · Patrimonio Estable · COP · 36 meses · límite de caída −10 %

---

<!--
2:45–3:25 · "Cliente tres, no meter todos los huevos en la misma canasta: soles, 24 meses, exige al menos tres países y tres sectores. La canasta tiene tres países, cinco sectores y ningún emisor pasa de 30 por ciento. Pero diversificar no basta: repartir todo por partes iguales entre las ocho rompe su límite de 15 por ciento en 85 de cada 100 futuros. Diversificado y del tamaño correcto: 25 por ciento."
-->

# No todos los huevos en una canasta: 3 países, 5 sectores y solo 25 % en acciones

## 25 %

- Colombia, EE. UU. y Perú · 5 sectores · ningún emisor pesa más de 30 %
- Repartir todo por igual entre las 8 rompe su límite en **85 de cada 100** futuros
- Espera **1.106** en 24 meses (rango 989 – 1.225)

> CL_03 · Diversificación Regional · PEN · 24 meses · límite de caída −15 %

---

<!--
3:25–3:45 · "El recorrido de datos a decisión, en capas: los CSV crudos entran sin tocar, SQL los limpia y los relaciona con 15 reglas explícitas, encima calculamos señales y simulación, y de ahí salen el dashboard, el chat y tablas listas para Power BI. Un comando, 10 segundos."
-->

# De datos a decisión: Raw → Bronze → Silver → Gold → dashboard

![w:1100](img/arquitectura.png)

> Python + SQL (DuckDB) · `make decision` · 17 pruebas automáticas · cada número del pitch tiene su consulta al lado

---

<!--
3:45–4:20 · "Qué nos haría cambiar: si vuelve el estrés, bajan a 30, 10 y 20. Y un hallazgo de datos: los dos archivos de precios no coinciden desde agosto de 2025; decidimos con el que sí reacciona al mercado y a los eventos. Todo se reproduce con un comando en 10 segundos. Pasamos al dashboard."
DEMO 60 s · dashboard/index.html · pestaña por cliente · recorrer secciones 1 a 5 y la tabla Monte Carlo.
-->

# Qué cambiaría la recomendación

| Si pasa esto… | Alta ganancia | Conservar | Diversificar |
|---|---|---|---|
| **Hoy** | **50 %** | **15 %** | **25 %** |
| Vuelve el estrés (volatilidad ×1,5) | 30 % | 10 % | 20 % |
| Se exige 90 % de confianza | 40 % | 10 % | 20 % |
| El cliente tolera 5 puntos más de caída | 65 % | 20 % | 40 % |

> Supuestos: aceptamos hasta 20 % de probabilidad de romper el límite · los valores esperados suponen tasa libre de riesgo 4,1 % + beta × 5 % · las dos fuentes de precios no concilian (correlación 0,07): usamos la diaria · `make decision`: SQL + Python, 10 s, 17 pruebas
