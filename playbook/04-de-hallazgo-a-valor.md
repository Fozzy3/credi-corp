# De hallazgo a valor: el marco que evalúan

"Value Finder" lo dice el nombre: no premian el modelo, premian el **hallazgo llevado a
una decisión con valor**. Cada hallazgo debe pasar por las cinco casillas.

## La cadena

```
Evidencia  →  Así que  →  Decisión  →  Valor  →  Supuestos y riesgos
(número +     (qué        (quién hace   (COP/año   (qué tendría que
 gráfico)     significa)  qué el lunes)  o %, rango) ser cierto)
```

Plantilla de una frase, la que va en la lámina y en la primera respuesta del Q&A:

> Los **[segmento]** (N = …, **…% del AUM/ingresos**) muestran **[patrón con número]**.
> Si **[acción concreta, responsable]**, esperamos **[efecto]** bajo el supuesto de **[…]**,
> lo que vale **≈ … COP/año (rango … a …)**.

## Matriz para elegir UNA hipótesis (minuto 90)

Puntuar 1–5 cada hipótesis. Gana la de mayor producto, no la más interesante.

| Hipótesis | Valor para el negocio | Factibilidad en 4 h | Solidez de evidencia | Producto |
|---|---|---|---|---|
| H1 … | | | | |
| H2 … | | | | |
| H3 … | | | | |

- **Valor**: ¿mueve AUM, ingresos, costo o riesgo de forma visible? ¿Le importa a un líder de línea?
- **Factibilidad**: ¿los datos ya lo permiten? ¿Se puede en SQL + un baseline?
- **Evidencia**: ¿el número es robusto? ¿Sobrevive a quitar un outlier o un mes?

## Recetas de cuantificación (siempre con rango y supuestos escritos)

| Tipo | Fórmula | Supuestos que declarar |
|---|---|---|
| **Retención** | clientes en riesgo × AUM promedio × fee anual × Δ prob. retención | Fee (p. ej. 1–2 % AUM en FICs, 0,5–1 % en wealth), Δ retención de la acción (5–15 %), horizonte |
| **Cross-sell** | elegibles × tasa de conversión × ticket promedio × margen | Conversión (2–10 %), ticket del producto destino, canibalización |
| **Flujos** | AUM protegido por anticipación × fee | Cuánto se puede evitar con aviso de 1 mes |
| **Operativo** | horas ahorradas × costo hora cargado × 12 | Costo hora (60–120 mil COP), % automatizable |
| **Riesgo** | casos detectados × pérdida promedio evitada − costo de revisar falsos positivos | Precisión del top-k del modelo (tabla de lift), costo de revisión |

Presentar **tres escenarios** (conservador / base / optimista). El conservador debe seguir
siendo un número que valga la pena. Si no lo es, la hipótesis está mal.

## Del modelo al valor sin exagerar

- La **tabla de lift** (`model.lift`) es el puente: "revisando el 20 % más riesgoso, capturamos el 61 % de las fugas". Eso es operable; un AUC no.
- Métrica en lenguaje de negocio: "de cada 10 que marcamos, 4 se van (vs. 1 de 10 al azar)".
- Un baseline honesto con **validación temporal** vale más que un modelo complejo con fuga.

## Errores de valor que los jurados cazan

- Número sin supuesto. → Siempre "asumiendo X".
- Valor total en vez de valor **incremental** (lo que cambia por la acción).
- Contar el AUM como si fuera ingreso. El ingreso es el fee sobre el AUM.
- Acción sin dueño ("se debería…"). → "El equipo comercial de wealth llama a estos 120 clientes en octubre".
- Hallazgo que el negocio ya sabe (p. ej. "los clientes grandes concentran el AUM") sin la capa de **qué hacer distinto**.
