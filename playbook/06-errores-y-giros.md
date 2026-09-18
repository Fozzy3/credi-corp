# Errores que descalifican y cómo sobrevivir al "giro"

## Los diez errores clásicos

1. **Modelar sin entender el grano.** Un join que duplica filas infla todo lo que sigue.
2. **Fuga de información.** AUC de 0,99 = una columna del futuro. El jurado técnico lo ve en segundos.
3. **Cuatro horas limpiando.** Se limpia solo lo que la pregunta elegida necesita.
4. **Tres hallazgos flojos en vez de uno fuerte.** El deck de "muchas cosas" no se recuerda.
5. **No cuantificar.** "Mejoraría la retención" no es valor; "≈ 2.300 M COP/año, escenario base" sí.
6. **Deck de 20 láminas.** Siete. Con apéndice si sobra tiempo, nunca en el cuerpo.
7. **No ensayar.** El primer pitch completo no puede ser el de verdad.
8. **Demo en vivo.** Se cae. PNG y PDF.
9. **Supuestos escondidos.** Los descubre el jurado en el Q&A y ahí se pierde la confianza.
10. **Ignorar al mentor.** Los organizadores dan pistas de lo que el negocio quiere. Preguntar y escuchar.

## Señales de que el equipo va mal (y el remedio)

| Señal | Hora | Remedio |
|---|---|---|
| Nadie sabe qué es una fila de la tabla principal | 1:00 | Parar todo, `profile.report`, preguntar al mentor |
| Hay 6 hipótesis abiertas | 2:00 | Matriz de [04](04-de-hallazgo-a-valor.md), elegir una, las demás al apéndice |
| El "modelo" lleva 90 min y no hay número de negocio | 3:30 | Cerrar con lo que da el baseline, pasar a lift + valor |
| No hay ni un gráfico guardado en `deck/img/` | 4:00 | Narrador toma el mando; los demás producen exactamente los gráficos que pide |
| El pitch dura 11 minutos | 5:00 | Cortar láminas 5 y 7 a una frase cada una |

## El "giro en el camino"

El correo lo anuncia: "prepárate para algún giro". Los giros típicos en hackathons de
datos corporativos y la respuesta preparada:

| Giro | Respuesta (máximo 20 min) |
|---|---|
| **Llega un dataset nuevo** | `load.duck` lo expone como vista al instante. Preguntar: ¿confirma, contradice o extiende el hallazgo? Una lámina extra como mucho. No rehacer nada |
| **Cambia la pregunta de negocio** | Reencuadrar: la tabla maestra y el EDA sirven; cambia el target o el segmento. Volver a la matriz de hipótesis 10 min |
| **Restricción nueva** (sin ML, sin cierta columna, "explicable") | Tener siempre la **versión solo SQL/regla** del hallazgo. Un modelo que no se puede explicar en una frase no debió estar en el deck |
| **Menos tiempo** | Congelar de inmediato. El deck con lo que hay. Un hallazgo bien contado |
| **Cambian el público** (de técnico a directivo o al revés) | Dos versiones de la lámina 3: una con diagrama, otra con la métrica técnica. Se intercambian |
| **Un dato del reto era falso / había ruido inyectado** | Mostrar que lo detectamos en EDA (outliers, rangos, duplicados). Si no lo detectamos, decirlo con honestidad y explicar cómo afecta el número |

Regla general: **el giro premia a quien tiene el código modular y el hallazgo escrito**.
Funciones en `src/hack`, queries en `sql/`, hallazgos en `HALLAZGOS.md`. Un notebook de
400 celdas no sobrevive a un giro.
