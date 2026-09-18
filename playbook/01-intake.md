# Intake: los primeros 30 minutos

Los equipos que pierden empiezan a programar a los 5 minutos. Los que ganan entienden
primero qué decisión quiere tomar el negocio.

## 1. El reto en una frase (5 min)

Escribir en `HALLAZGOS.md`:

> Credicorp quiere **[decidir/mejorar X]** para **[quién]** porque **[dolor medible]**.
> Sabremos que ganamos si **[métrica]**.

Si no se puede llenar, faltan preguntas.

## 2. Preguntas al organizador (10 min, hacerlas TODAS)

Es legítimo preguntar. Los mentores están para eso y la mayoría de equipos no lo hace.

1. ¿Qué **decisión** toma hoy el negocio con esto y quién la toma?
2. ¿Cómo se mide el éxito de la solución para ustedes? ¿Existe una métrica actual?
3. ¿Qué **grano** tiene cada tabla? ¿Qué es una fila? ¿Qué periodo cubre?
4. ¿Cómo se relacionan las tablas? ¿Hay diccionario de datos?
5. ¿Hay columnas que **no existirían en producción** en el momento de decidir? (fuga de información)
6. ¿Qué se entrega? ¿Deck, notebook, ambos? ¿Formato y tiempo de pitch? ¿Habrá Q&A?
7. ¿Cuáles son los **criterios de evaluación** y su peso?
8. ¿Se puede usar información externa (TRM, tasas, calendario)?
9. ¿Hay restricciones de herramientas? ¿Nube, Databricks, Power BI?
10. ¿El "giro" viene a una hora fija? (no lo dirán, pero la reacción da pistas)

## 3. Inventario de datos (10 min)

```bash
uv run python -m hack.profile data/raw/*        # o desde el notebook
```

Por cada tabla anotar: nombre, filas, columnas, **grano**, **llave**, periodo, nulos
críticos, y con qué otra tabla se une. Sin esto no hay EDA, hay ruido.

## 4. Roles (5 min)

| Rol | Hace | Entrega |
|---|---|---|
| **Capitán** | Reloj, decisiones de alcance, habla con mentores | Cronograma cumplido, `HALLAZGOS.md` al día |
| **Ingeniero de datos** | Carga, limpieza, joins, tabla maestra | `data/processed/master.parquet` a la 1:15 |
| **Analista** | EDA, hipótesis, cuantificación | Los 3 hallazgos con número y gráfico |
| **Modelador** | Baseline, validación honesta, lift | Métrica defendible + importancia + tabla de lift |
| **Narrador** | Deck, guion, ensayo | `deck/pitch.md` a las 5:00 |

Con 3 personas: capitán = narrador, analista = modelador. Con 5: dos analistas con
hipótesis distintas hasta las 2:00, luego se fusionan.

## 5. Setup técnico (todos, en paralelo)

```bash
git clone <repo> && cd data-hackathon
uv sync                 # descarga Python 3.12 si falta; funciona en Windows/Mac/Linux
uv run pytest           # 6 tests verdes = toolbox lista
make lab                # JupyterLab, o abrir notebooks/*.py en VS Code
```

Los datos van a `data/raw/` (gitignored). Se comparten por USB o Drive, nunca por git.
Cada persona trabaja en `notebooks/<nombre>_<tema>.py`: cero conflictos de merge.
