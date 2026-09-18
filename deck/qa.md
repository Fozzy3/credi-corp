# Q&A · Value Finders · CL_02 Patrimonio Estable

Regla: **número primero, luego la explicación, máximo 20 segundos**. Si no se sabe:
«No lo medimos; lo mediríamos así: …». Nunca inventar. Todos los números salen de
`HALLAZGOS.md`. Durante las preguntas queda visible la lámina 6.

## 1. ¿Por qué solo 15 %? ¿No es demasiado conservador?

**Número:** con 20 % invertido la probabilidad de romper el mandato sube a **40 %**; con 15 % es **19,8 %** (historia 2020–2025) y **0,4 %** (12 meses).

**Respuesta:** «Con 20 % la probabilidad de romper el mandato es 40 %; con 15 % es 19,8 % en el escenario exigente. 15 % es la mayor exposición con P ≤ 20 % en los dos escenarios: no lo fija nuestra opinión, lo fija el límite de 10 % de caída del cliente. Si el cliente tolera 15 % de caída, la respuesta sube a 20 %; si se invalida el intradía, a 25 %.»

Fuente: H1 · tabla de sensibilidad · `decide()['sens']`.

## 2. ¿Por qué no proyectan retornos ni usaron un modelo de ML?

**Número:** IC del momentum 3/6/12 m → retorno siguiente: **−0,04 / +0,02 / −0,01** (|t| < 1, 54–63 meses). IC de la volatilidad 6 m → volatilidad siguiente: **+0,95**.

**Respuesta:** «Lo probamos: el momentum tiene IC de −0,04, +0,02 y −0,01 en 2020–2025; no predice. La volatilidad sí, 0,95. Con 12 meses y 8 activos no hay muestra para proyectar retornos; el riesgo sí se puede medir. Evaluamos 57.744 portafolios uno por uno con una regla transparente: cero caja negra, más defendible que un LightGBM sobre 8 activos.»

Fuente: H3 · `decision.signal_check()` · log de decisiones.

## 3. ¿Por qué la misma canasta para los tres clientes?

**Número:** misma canasta, distinto tamaño: **15 %** (CL_02), **25 %** (CL_03), **50 %** (CL_01). Todo invertido, P(romper mandato): 99,9 % / 85 % / 38 %.

**Respuesta:** «Cambia el tamaño, no la canasta: 15 % para CL_02, 25 % para CL_03 y 50 % para CL_01. La canasta tiene 3 países y 5 sectores, así que cumple las restricciones de CL_01 y CL_03. Es el resultado clásico de separación: una sola canasta de riesgo bien construida, y el perfil del cliente decide cuánto de ella tener.»

Fuente: sección «Los otros dos clientes» · pestañas del dashboard.

## 4. ¿Por qué confían en el archivo diario y no en el intradía?

**Número:** correlación de retornos diarios entre las dos fuentes: **0,07**; **2.138 de 2.168** cierres difieren (Aurora +32 % en el diario vs −15 % en el intradía).

**Respuesta:** «Las dos fuentes solo coinciden el 2025-08-01; después la correlación es 0,07. El diario tiene correlación 0,28–0,49 con el factor de mercado, contra 0,03–0,19 del intradía, y reacciona a los 5 eventos. El intradía lo usamos solo antes de 2025-08-01, como historia larga de riesgo, y gobierna el escenario más exigente: si el organizador lo invalida, la recomendación sube de 15 % a 25 %. Nuestra elección es la prudente.»

Fuente: H5 · `data/processed/dq.csv`.

## 5. ¿De dónde sale el 20 % de probabilidad aceptada y el umbral de 30 % de alta volatilidad?

**Número:** 20 % = confianza **80 %**; con **90 %** de confianza la respuesta baja a **10 %**. Umbral 30 %: deja en alta volatilidad a Pacifica **45 %**, Sierra **38 %**, Cordillera **35 %** y Norte **34 %**.

**Respuesta:** «Son supuestos nuestros, visibles en la lámina 6. El 20 % equivale a 80 % de confianza; si se exige 90 %, la recomendación baja a 10 %. El perfil dice "máx. 25 % en alta volatilidad" en texto libre, sin definir el umbral; fijamos 30 %, que clasifica a Pacifica (45 %), Sierra (38 %), Cordillera (35 %) y Norte (34 %), y con eso solo 3.701 de 57.744 portafolios cumplen. La sensibilidad al umbral de 30 % no la medimos; la mediríamos corriendo `decide()` con 25 % y 35 %.»

Fuente: H1 (supuestos) · H2 («Cómo se eligió») · tabla de sensibilidad.

## 6. ¿Qué pasa con el riesgo cambiario de un cliente en COP?

**Número:** el dólar aporta **5,5 %** de volatilidad y su correlación con el mercado es **≈ 0**; con cobertura USD/COP la recomendación sigue en **15 %**.

**Respuesta:** «Todo se mide en pesos: el −17,2 % del portafolio por partes iguales ya está en COP. El dólar suma 5,5 % de volatilidad y no amortigua, porque su correlación con el mercado es cercana a cero; con cobertura la respuesta sigue siendo 15 %. Y el 85 % del portafolio está en liquidez en COP, sin exposición cambiaria.»

Fuente: tabla de sensibilidad (fila de cobertura) · H1.

## 7. ¿Por qué compran Atlas y Andes si cayeron?

**Número:** Atlas: precio **−14 %**, EBITDA **+30 %**. Andes: precio **−10 %**, EBITDA **+11 %**, utilidad **+26 %**.

**Respuesta:** «Cayó el precio, no el negocio: Atlas −14 % con EBITDA +30 %; Andes −10 % con EBITDA +11 % y utilidad +26 %. Además son los de menor riesgo: Atlas tiene la menor volatilidad, 15 %, y caja neta (deuda neta/EBITDA −0,2x); Andes subió +2,7 % en el estrés, con beta 0,42. El contraste es Cordillera, que cae −26 % con EBITDA −3 %: por eso pesa solo 1,5 % del portafolio.»

Fuente: H2 · tabla `signals` · dashboard §2.

## 8. ¿Qué haría falta para llevar esto a producción?

**Número:** hoy corre en **≈ 10 s** con **16 pruebas** y escribe tablas planas para Power BI / Excel; la brecha principal es de datos: correlación **0,07** entre las dos fuentes de precios.

**Respuesta:** «El recorrido ya es reproducible: `make decision`, unos 10 segundos, 16 pruebas, y tablas planas para Power BI. Faltan tres cosas: una fuente de precios oficial y conciliada (hoy la correlación entre las dos es 0,07); las restricciones del cliente como campos y no como texto libre; y la tasa real de la liquidez, que hoy suponemos en 0 %. Con acciones en circulación y capitalización se agregaría valoración, que hoy no se puede calcular.»

Fuente: tabla de entregables · inventario de datos · log de decisiones.
