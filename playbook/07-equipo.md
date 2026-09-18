# Equipo: trabajar con desconocidos y no chocar

El equipo se arma en el registro. Cinco personas que no se conocen tienen 6 horas.
Lo que evita el caos son tres acuerdos en los primeros 10 minutos.

## Acuerdo 1: roles y capitán

Ver tabla en [01-intake](01-intake.md). El capitán no es el que más sabe; es el que
cuida el reloj y decide alcance. Se elige en 2 minutos, se acepta, no se discute.

## Acuerdo 2: un repo, un ambiente, una regla por archivo

```bash
git clone <repo> && cd data-hackathon && uv sync && uv run pytest
```

- Quien no tenga `uv`: `pip install uv` (o `pip install -e .` como último recurso).
- Datos en `data/raw/` por USB/Drive. **Nunca en git.**
- Cada persona: `notebooks/<nombre>_<tema>.py`. Funciones reutilizables van a `src/hack/`.
- Commits pequeños, mensajes tipo `feat: tabla maestra clientes`. Sin ramas: `main` y `git pull --rebase` antes de cada push.
- `HALLAZGOS.md`: solo lo edita el capitán, a partir de lo que cada uno reporta en el check-in.

## Acuerdo 3: comunicación

- Check-in de 3 minutos cada 45: qué tengo, qué me bloquea, qué sigue. De pie.
- Bloqueo > 15 min → se pide ayuda. El orgullo cuesta láminas.
- Desacuerdo de alcance → decide el capitán con la matriz de [04](04-de-hallazgo-a-valor.md). Sin votaciones largas.
- Todo hallazgo se anuncia con su número: "el 23 % de los clientes wealth no tiene movimientos en 6 meses" y no "hay clientes inactivos".

## Perfiles comunes en el equipo y cómo aprovecharlos

| Perfil | Fortaleza | Ponerlo en |
|---|---|---|
| Ingeniero de datos | Joins, limpieza, SQL | Tabla maestra, calidad, `sql/` |
| Científico de datos | Modelos, validación | Baseline honesto, lift, importancia |
| Analista de negocio / financiero | Sabe qué le importa al negocio | Hipótesis, valor en COP, guion del pitch |
| BI / Power BI | Visualización, narrativa | Gráficos del deck, diseño de láminas |
| Junior con energía | Velocidad | Preguntas al mentor, export de gráficos, ensayos con cronómetro |

## Si el equipo es de 3

Capitán = narrador. Analista = modelador. Ingeniero de datos. Se recorta: un solo
hallazgo de apoyo, cinco láminas, baseline solo si sale en 30 minutos.
