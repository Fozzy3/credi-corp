# EDA en 60 minutos

Objetivo: salir con **números**, no con gráficos bonitos. Todo hallazgo se anota en
`HALLAZGOS.md` con la query o celda que lo produce.

## Checklist de calidad (20 min)

- [ ] **Grano**: ¿qué es una fila? Confirmar con `profile.keys(df)`. Sin llave → hay duplicados o la tabla es un log.
- [ ] **Duplicados** exactos y por llave de negocio.
- [ ] **Nulos**: ¿faltan al azar o por regla? (p. ej. nulo = "no aplica" = información).
- [ ] **Fechas**: formato `dd/mm/yyyy` (usar `clean.dates`), zona horaria, fechas futuras, `1900-01-01`, `9999-12-31`.
- [ ] **Montos**: `$ 1.234.567,89` (usar `clean.money`), ceros que son nulos, negativos que son reversos, moneda (COP vs USD, TRM).
- [ ] **Categorías**: mayúsculas/tildes/espacios ("Bogotá", "BOGOTA ", "Bogota"). Normalizar antes de agrupar.
- [ ] **Outliers**: p99 vs max. Un cliente con 40 % del AUM no es outlier, es el hallazgo.
- [ ] **Periodo**: ¿el último mes está completo? Un mes parcial parece caída.
- [ ] **Encoding**: `load.read` ya intenta latin-1; si ves `Ã±`, el archivo se leyó dos veces mal.
- [ ] **Joins**: contar filas antes y después. Si crece, el join duplica. `sql/recetas.md` tiene la query.

## Fuga de información (leakage), la trampa que más descalifica

Cualquier columna que **se conoce después** del momento de la decisión no puede ser
feature: `fecha_cancelacion` para predecir cancelación, `saldo_final` para predecir
redención, `estado = "moroso"` para predecir mora. Pregúntale al organizador cuáles
son. Si el AUC da > 0.97 en la primera corrida, hay fuga, no genialidad.

## Las cinco preguntas que siempre valen (30 min)

| Pregunta | Query base | Lo que suele salir |
|---|---|---|
| **¿Quién concentra el valor?** | Pareto por cliente / producto / asesor / oficina | 20 % de clientes = 80 % de AUM; la retención de 200 clientes vale más que la captación de 5.000 |
| **¿Qué cambió en el tiempo?** | Serie mensual + variación vs. mismo mes año anterior | Un quiebre en una fecha = un evento de negocio que preguntar |
| **¿Qué segmento se comporta distinto?** | Tasa de X por segmento vs. promedio | Un segmento pequeño con tasa 3× es un target de acción |
| **¿Dónde se pierde valor?** | Embudo o flujo: entradas, salidas, netos | Redenciones concentradas en un producto/canal/mes |
| **¿Qué predice X?** | Solo si X es una decisión que alguien toma mañana | Baseline con `hack.model` en 30 min |

## Dos reglas para gráficos

1. Un gráfico, un mensaje, un número grande en el título ("Los 50 clientes top son el 62 % del AUM").
2. Gris para todo, **un** color de acento para lo que importa (`plots.setup()` ya lo hace).

## Lo que NO se hace en EDA

- Pairplots de 30 columnas. Correlaciones sin pregunta. Limpiar columnas que nadie va a usar.
- Modelar antes de tener el grano y la fuga claros.
- Más de 60 minutos. Si a la 1:30 no hay tres números interesantes, el problema es la pregunta, no los datos.
