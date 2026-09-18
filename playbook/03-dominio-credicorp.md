# Dominio: Credicorp Capital y qué retos son probables

Hablar el idioma del negocio vale puntos. Un equipo que dice "redenciones netas por
FIC" gana al que dice "salidas de dinero de los fondos".

## Quién es Credicorp Capital

Brazo de inversiones de **Credicorp Ltd.** (grupo financiero peruano, dueño del BCP,
Pacífico, Mibanco). Opera en Chile, Colombia, Perú, Panamá, México y EE. UU.
En Colombia: comisionista de bolsa + sociedad fiduciaria. Cifras públicas (abr-2026):
~7,8 % del mercado de fondos de inversión colectiva, 26 % entre comisionistas,
~20,8 billones COP administrados, más de 40 alternativas de inversión.

## Las cuatro líneas de negocio

| Línea | Qué hace | Cliente típico | Cómo gana dinero | KPI que les duele |
|---|---|---|---|---|
| **Asset Management** | Administra FICs (fondos de inversión colectiva) y mandatos discrecionales | Institucional, corporativo, alto patrimonio | Comisión de administración (% del AUM) + éxito | AUM, flujos netos (suscripciones − redenciones), rentabilidad vs. benchmark, tracking error |
| **Wealth Management** | Asesoría patrimonial, portafolios personalizados | Personas de alto patrimonio y sus familias | Fee sobre activos asesorados, comisiones de producto | Retención de clientes, share of wallet, cross-sell, NPS, productividad por asesor |
| **Mercado de Capitales** | Intermediación (acciones, renta fija, divisas), banca de inversión, estructuración | Institucionales, corporativos, emisores | Comisiones por transacción, spreads, fees de estructuración | Volumen negociado, market share, rentabilidad por mesa, riesgo (VaR) |
| **Negocios Fiduciarios** | Fiducia de administración, garantía, inmobiliaria, patrimonios autónomos | Constructoras, entes públicos, empresas | Comisión fiduciaria mensual | Tiempos de proceso, cumplimiento, concentración por fideicomiso, rentabilidad por negocio |

## Glosario mínimo

- **AUM** (assets under management): activos administrados. La métrica reina.
- **FIC**: fondo de inversión colectiva. Tiene **valor de unidad** (como el NAV), tipo (abierto/cerrado), pacto de permanencia, perfil de riesgo.
- **Suscripción / redención**: entrada / salida de dinero de un FIC. **Flujo neto** = suscripciones − redenciones. Redención masiva = pánico o competencia.
- **Rentabilidad** (E. A. = efectiva anual), **benchmark**, **alfa** (exceso sobre benchmark), **tracking error**, **volatilidad**, **Sharpe**, **drawdown**.
- **Duración** (sensibilidad de renta fija a tasas), **spread**, **TES** (deuda pública colombiana), **CDT**, **IBR / DTF** (tasas de referencia), **TRM** (tasa de cambio COP/USD), **inflación / IPC**.
- **Perfil de riesgo**: conservador / moderado / agresivo. Cliente en producto fuera de perfil = riesgo regulatorio.
- **Cross-sell / share of wallet**: cuántos productos tiene el cliente / qué parte de su patrimonio está con nosotros.
- **Churn / attrition**: cliente que se va (saldo → 0 o sin movimientos N meses). Definirlo es la mitad del trabajo.
- **Fideicomiso / patrimonio autónomo / encargo fiduciario**: vehículos fiduciarios. **Fideicomitente** (quien entrega), **beneficiario**.
- **KYC / SARLAFT**: conocimiento del cliente / prevención de lavado. Anomalías en transacciones son tema regulatorio, no solo analítico.
- **Asesor comercial / gestor / banquero**: la persona que tiene la relación. Productividad y concentración de cartera por asesor es un análisis clásico.

## Retos probables y cómo atacarlos en 6 horas

| Reto probable | Target / pregunta | Features típicas | Cómo se vuelve valor |
|---|---|---|---|
| **Fuga de clientes / redenciones** | Cliente que redime > X % en los próximos 3 meses | Antigüedad, # productos, rentabilidad reciente vs. benchmark, frecuencia de contacto, cambios de saldo, edad, perfil | Clientes en riesgo × AUM × fee × Δ retención. Lista priorizada para el asesor |
| **Cross-sell / next best product** | Cliente con 1 producto que podría tener 2 | Productos actuales, patrimonio, perfil, similitud con clientes de 2+ productos | Elegibles × conversión × ticket × margen |
| **Segmentación de clientes** | Grupos accionables (no k-means por k-means) | RFM sobre transacciones, AUM, productos, canal | Estrategia distinta por segmento con tamaño y valor de cada uno |
| **Predicción de flujos netos** | Suscripciones − redenciones por FIC y mes | Rentabilidad rezagada, mercado (TRM, tasas), estacionalidad, calendario tributario | Liquidez del fondo, campañas comerciales anticipadas |
| **Anomalías / fraude / SARLAFT** | Transacción atípica para ese cliente | z-score por cliente, horario, monto vs. histórico, cambios de datos de contacto | Casos priorizados para el oficial de cumplimiento; falsos positivos evitados |
| **Eficiencia operativa fiduciaria** | Tiempo de ciclo de un proceso | Etapas, responsables, tipo de negocio, mes | Horas ahorradas × costo hora; SLA cumplidos |
| **Rentabilidad por cliente / asesor** | Margen real por relación | Ingresos por comisiones − costo de servir | Reasignación de cartera, pricing, foco comercial |
| **Experiencia / NPS** | Detractor vs. promotor | Reclamos, tiempos de respuesta, canal, producto | Drivers accionables del NPS |

**Regla**: sea cual sea el reto, la respuesta que gana tiene la forma
"**estos** clientes/fondos/procesos (N, valor), **por esto** (evidencia), **hagan esto** (acción concreta),
**vale tanto** (COP con supuestos)". Ver [04-de-hallazgo-a-valor](04-de-hallazgo-a-valor.md).

## Datos externos legítimos (si permiten)

TRM y tasas: Banco de la República (datos abiertos). IPC: DANE. Calendario de festivos
Colombia: `holidays` (pip) o tabla manual. Rentabilidad de FICs del mercado: Superfinanciera.
Solo si suman al hallazgo en menos de 20 minutos.
