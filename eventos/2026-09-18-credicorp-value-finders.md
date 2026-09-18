# Value Finders · Data Hackathon de Credicorp Capital · 18 sep 2026

## Ficha

| | |
|---|---|
| **Fecha** | Viernes 18 de septiembre de 2026 |
| **Horario** | 8:00 a. m. – 2:00 p. m. (6 horas de reto) |
| **Lugar** | Credicorp Capital, Tv. 23 #94a-1, Bogotá |
| **Formato** | Presencial, individual en la inscripción; **equipos armados en el registro** |
| **Perfil buscado** | Junior / semisenior / senior con Python, SQL, ingeniería de datos; deseable nube, Databricks, Power BI |
| **Traer** | Laptop + cargador (el correo dejó vacío el campo de "requisitos técnicos finales") |
| **Premio** | Bono de tecnología de **600.000 COP por integrante** del equipo ganador; reconocimientos por competencias; sorteo de iPad Air 11" entre quienes completen; certificado a todos; posible proceso de reclutamiento |
| **Organiza** | Credicorp Capital Colombia (comisionista de bolsa + fiduciaria del grupo Credicorp Ltd.) |
| **Sitio** | https://hackathon.credicorpcapital.com.co/ |

## ⚠️ Contradicción en el correo

El correo dice evento **8:00–14:00** y a la vez "te recomendamos llegar a las **12:30 p. m.**
para registro". Lo más probable es un error de plantilla y sea **7:30 a. m.**
**Acción:** responder el correo hoy preguntando la hora de registro. Mientras tanto, plan
para llegar **7:15 a. m.**

## Qué dicen que va a pasar (texto del correo y del sitio)

- "Recibirás un desafío real de negocio y trabajarás junto con tu equipo para explorar
  los datos, identificar una oportunidad, riesgo o comportamiento relevante y convertirlo
  en una solución con valor."
- "Tendrás 6 horas para encontrarlo, construirlo y defenderlo. Y sí: prepárate para
  algún **giro en el camino**."
- "Presenta tu propuesta ante un panel de líderes y expertos de Credicorp Capital."
- "No vengas buscando la respuesta correcta. Ven preparado/a para **encontrar el problema
  que vale la pena resolver**."
- Definición oficial: "Un Value Finder lee los datos con intención, descubre conexiones
  que abren nuevas posibilidades y entiende cómo llevar un hallazgo hacia una decisión
  relevante para el negocio."
- Es la **primera edición** (no hay retos anteriores públicos para calibrar).

## Lectura entre líneas (lo que esto implica para la estrategia)

1. **"Identificar una oportunidad, riesgo o comportamiento"** = el reto es abierto. No
   dan un target; hay que elegirlo. Quien elige mejor el problema gana. Ver
   `playbook/04-de-hallazgo-a-valor.md`.
2. **"Convertirlo en una solución con valor"** = cuantificar en COP con supuestos. Un
   notebook sin número de negocio no compite.
3. **"Defenderlo" + "panel de líderes"** = el pitch y el Q&A pesan tanto como el
   análisis. 20 %+ del tiempo al pitch. Ensayar con el agente `jurado`.
4. **"Giro en el camino"** = dataset nuevo, cambio de pregunta o restricción a mitad.
   Código modular y hallazgos escritos. Ver `playbook/06-errores-y-giros.md`.
5. **"Reconocimientos a distintas competencias"** = hay premios secundarios (mejor
   análisis, mejor pitch, mejor ingeniería…). Cubrir todos los frentes razonablemente,
   no solo uno.
6. **"Perfiles destacados → reclutamiento"** = comportamiento en equipo y claridad al
   explicar también se observan. Ser el que hace preguntas inteligentes al mentor cuenta.
7. **Databricks / Power BI** en el perfil buscado = probablemente los datos vienen como
   extractos tabulares (CSV/Excel/Parquet) de su lakehouse. Posible que el reto tenga
   sabor a BI: dashboards no, pero **una tabla de acción** exportable sí.
8. **Sin criterios públicos de evaluación.** Preguntarlos en el intake. Hipótesis por
   defecto (típica en hackathons corporativos): impacto de negocio 30–40 %, rigor
   técnico 25–30 %, presentación 20–25 %, trabajo en equipo / creatividad 10–15 %.

## Contexto de negocio (resumen; detalle en `playbook/03-dominio-credicorp.md`)

Cuatro líneas: Asset Management (FICs, mandatos), Wealth Management (asesoría
patrimonial), Mercado de Capitales (intermediación, banca de inversión), Negocios
Fiduciarios (fiducia de administración, garantía, inmobiliaria). En Colombia: ~7,8 % del
mercado de FICs, 26 % entre comisionistas, ~20,8 billones COP administrados (abr-2026).
Retos probables: fuga/redenciones, cross-sell, segmentación, flujos netos, anomalías,
eficiencia fiduciaria, rentabilidad por cliente/asesor.

## Checklist la noche anterior

- [ ] Responder el correo por la hora de registro
- [ ] Laptop cargada, cargador, cédula
- [ ] `git clone` del repo + `uv sync` + `uv run pytest` verde
- [ ] `make lab` abre JupyterLab; VS Code abre `notebooks/00_plantilla.py` como notebook
- [ ] Node instalado para `make deck` (o Marp para VS Code como respaldo)
- [ ] Claude Code autenticado; probar `claude` en la raíz del repo
- [ ] Leer `playbook/00` a `06` (40 min). Releer `03-dominio` en el transporte
- [ ] Hotspot del celular por si el wifi falla
- [ ] Llegar 7:15 a. m.

## Checklist al llegar

- [ ] Nombres y perfiles del equipo → asignar roles ([01-intake](../playbook/01-intake.md))
- [ ] Compartir el repo (link + QR) y los datos por USB
- [ ] Hacer las 10 preguntas del intake al organizador
- [ ] Reloj visible con el cronograma de `playbook/00`

## Fuentes

- Sitio oficial: https://hackathon.credicorpcapital.com.co/
- Correo "Falta muy poco" de Value Finders (17 sep 2026)
- Credicorp Capital Colombia, gestión de activos: https://www.credicorpcapitalcolombia.com/Gestion_de_Activos/Fondos_Colectiva
- Credicorp Capital, productos FIC: https://www.credicorpcapital.com/Colombia/Neg/GA/Paginas/FIC.aspx
- Credicorp Ltd. (Wikipedia): https://en.wikipedia.org/wiki/Credicorp
- Criterios típicos de jurados de hackathon: https://info.devpost.com/blog/hackathon-judging-tips , https://eventornado.com/blog/how-to-judge-a-hackathon-5-criteria-to-pick-winners
