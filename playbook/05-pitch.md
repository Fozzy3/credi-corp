# El pitch: 7 láminas, un número, una decisión

Formato esperado: 5–7 minutos frente a un panel de líderes de Credicorp + Q&A. Si dan
otro tiempo, se recorta desde la lámina 5 hacia atrás, nunca la 4 ni la 6.

## Estructura (deck/pitch.md, Marp)

| # | Lámina | Contenido | Tiempo |
|---|---|---|---|
| 1 | **Título** | Nombre del equipo + **la oportunidad en una frase** con el número más grande ("120 clientes concentran 4,1 billones en riesgo de fuga") | 20 s |
| 2 | **El problema en una cifra** | Qué duele hoy, cuánto cuesta, quién lo sufre. Una cifra grande, una frase | 40 s |
| 3 | **Qué hicimos con los datos** | Un diagrama: tablas → tabla maestra → análisis/modelo → lista de acción. Mencionar grano, periodo, validación | 45 s |
| 4 | **Hallazgo principal** | **Un gráfico, un número en el título**. La evidencia que sostiene todo | 75 s |
| 5 | **Hallazgo de apoyo** | Segmento, tabla de lift, o el "por qué" del hallazgo 4 | 45 s |
| 6 | **Decisión y valor** | Quién hace qué el lunes + valor en tres escenarios con supuestos visibles | 75 s |
| 7 | **Cómo se implementa** | Primer paso en 30 días, datos que faltan, riesgos, qué NO sabemos | 40 s |

Total ≈ 5:40. Deja aire para el Q&A, que es donde se gana.

## Guion de apertura (memorizar, 30 s)

> "Somos [equipo]. En los datos de [X] encontramos que [hallazgo con número]. Eso
> significa que [consecuencia de negocio]. Proponemos [acción concreta], que vale
> alrededor de [COP] al año. En cinco minutos les mostramos la evidencia y cómo se
> ejecuta."

Regla: el número principal se dice **tres veces**: apertura, lámina 4, cierre.

## Reglas de lámina

- Máximo **12 palabras por lámina** fuera del gráfico. Los jurados leen o escuchan, no ambas.
- Un gráfico por lámina, título = conclusión ("El 18 % de los clientes redimió el 71 % del AUM salido"), no descripción ("Redenciones por cliente").
- Nada de notebooks en vivo. PNG exportados con `plots.save`. La demo en vivo se cae siempre.
- Supuestos **en la lámina**, en letra pequeña, no escondidos. Transparencia = credibilidad.
- Última lámina visible durante el Q&A: la 6 (decisión y valor), no un "Gracias".

## Reparto

Dos voces máximo. Quien hizo el análisis responde lo técnico; el narrador lleva el hilo.
El capitán controla el reloj con la mano. Ensayar **dos veces completas** cronometradas;
la segunda con interrupciones del agente `jurado`.

## Q&A: las preguntas que van a hacer

| Pregunta | Respuesta modelo |
|---|---|
| ¿Cómo validaron esto? | "Validación temporal: entrenamos hasta [mes], probamos en [mes]. Métrica X. Sin columnas posteriores a la decisión." |
| ¿Y si el supuesto de [fee/conversión] es la mitad? | "Escenario conservador: [COP]. Sigue valiendo la pena porque [razón]." |
| ¿Qué datos les faltaron? | Lista corta y concreta. Muestra criterio, no debilidad. |
| ¿Por qué no algo más simple? | "Empezamos por lo simple (regla/SQL). El modelo agrega [Δ] sobre esa regla; si no agregara, propondríamos la regla." |
| ¿Cómo se opera esto? | "Lista semanal a [rol], en [herramienta que ya usan]. Piloto con [n] clientes, medir [métrica] en 60 días." |
| ¿Esto ya lo sabíamos? | "Sabían la tendencia; lo nuevo es [segmento/tamaño/momento] y la lista accionable." |

Regla de respuesta: **número primero, luego la explicación, máximo 20 segundos**. Si no
se sabe: "No lo medimos; lo mediría así: …". Nunca inventar.

## Exportar

```bash
make deck        # deck/pitch.pdf (Marp vía npx; requiere Node)
make deck-html   # respaldo en HTML por si el PDF se ve mal en el proyector
```

Llevar el PDF también en el celular. Los proyectores fallan.
