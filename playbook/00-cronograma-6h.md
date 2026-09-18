# Cronograma de 6 horas (360 min)

Regla de oro: **a las 4:00 se congela el análisis**, pase lo que pase. Los jurados
premian un hallazgo bien contado, no diez a medias. Mínimo 20 % del tiempo es pitch.

| Hora | Bloque | Salida concreta |
|---|---|---|
| 0:00–0:30 | **Intake** ([01-intake](01-intake.md)) | Reto en una frase, preguntas hechas al organizador, inventario de tablas, roles asignados, repo clonado y `uv sync` en todas las máquinas |
| 0:30–1:30 | **EDA** ([02-eda](02-eda.md)) | `profile.report` de cada tabla, grano y llaves confirmados, joins validados, las 5 preguntas base respondidas con números |
| 1:30–2:00 | **Elegir el problema** ([04-de-hallazgo-a-valor](04-de-hallazgo-a-valor.md)) | 3 hipótesis en la matriz valor × factibilidad × evidencia → **una** elegida. Anotada en `HALLAZGOS.md` |
| 2:00–4:00 | **Construir** | Análisis profundo o baseline (`hack.model`). Cuantificación del impacto con supuestos escritos. 2–4 gráficos guardados en `deck/img/` |
| 4:00–4:30 | **Congelar + giro** ([06-errores-y-giros](06-errores-y-giros.md)) | Hallazgos cerrados. Si el "giro" llegó, 20 min máximo para integrarlo |
| 4:30–5:30 | **Pitch** ([05-pitch](05-pitch.md)) | Deck de 7 láminas, guion, **dos ensayos cronometrados** |
| 5:30–6:00 | **Buffer + Q&A** | Preguntas difíciles ensayadas (agente `jurado`), laptop con el deck en PDF y en HTML |

## Ritmo de equipo

- Check-in de 3 minutos **cada 45 min**: qué tengo, qué me bloquea, qué sigue.
- Un solo documento vivo: `HALLAZGOS.md`. Si no está ahí con número y evidencia, no existe.
- A las 3:00 pregunta obligatoria: "¿Con lo que hay hoy, qué pitch daríamos?". Si la respuesta es floja, se recorta alcance, no se acelera.

## Uso de Claude Code durante el reto

```
claude                                  # en la raíz del repo; CLAUDE.md ya sabe las reglas
> usa el agente explorador sobre data/raw
> usa el agente cazador-de-valor con HALLAZGOS.md
> usa el agente modelador: target churn, tabla clientes, fecha corte
> usa el agente narrador para armar deck/pitch.md
> usa el agente jurado sobre deck/pitch.md
```
