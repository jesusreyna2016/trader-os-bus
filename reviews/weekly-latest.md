# Review semanal - 2026-W49 (30 nov - 6 dic)

## Marcador de disciplina

**0 de 6 días con dato limpio (0%).** `live/trader.json` no registró nada el lunes 30
(brecha de dato, no hay evidencia de que no se operara, solo que no quedó registro), así
que el marcador real cubre martes 1 a domingo 6, los seis días con dato, y los seis
cerraron ROTO.

- **R1 (revancha / reentrada sin pausa): al menos 138 casos** en la semana (martes 15 de
  23 trades marcados R1_REVENGE; miércoles 26 re-entradas a <15 min de una pérdida; jueves
  30; viernes 55; sábado 0, el único día sin persecución; domingo 12 marcados exactos).
- **Salto de cuenta/símbolo para evadir el day-stop: al menos 13 incidentes nuevos** esta
  semana (martes 2 cuentas, miércoles 2, jueves 3, viernes 5 cuentas y primer salto de
  símbolo NQ→ETH→BTC, domingo 4 cuentas), sobre un acumulado que ya venía con tendencia al
  alza.
- **NO_STOP: al menos 27 entradas** sin stop colocado (martes al menos 1, miércoles 22,
  sábado 1, domingo 3; jueves lo menciona sin número exacto, brecha de dato).
- **Tope de 5 trades/día superado 5 de 6 días** (martes 23, miércoles 41, jueves 40,
  viernes 88, domingo 20; el único día dentro del tope fue el sábado, con 1 trade).
- **maxLossStreak** más alto de la semana: 18 (martes y jueves).
- **pnlR con dato disponible: al menos -68.74R** (martes -48.4R, miércoles -11.8R, jueves
  +32R, viernes -11.7R, sábado -4.21R, domingo -24.63R). Lunes queda fuera por la brecha de
  dato.

Comparado con la semana previa (2026-W48: 0% de días limpios, -213R, 76 casos de R1): el
marcador de días limpios se mantiene igual de mal (0%), pero el conteo de R1 casi se
duplica (76 → al menos 138) y el salto de cuenta pasa de ser un patrón ocasional a aparecer
en 5 de los 6 días con dato.

## Patrón recurrente

El mismo de hace dos semanas, sin variación: al perder una cuenta o tocar el stop del día,
**saltar a otra cuenta (y en viernes, a otro símbolo) para seguir persiguiendo la misma
pérdida**, en vez de parar. El acuerdo firmado el domingo pasado ("perder cuenta bloquea
TODA la plataforma 24h") se escribió explícitamente y se rompió los cinco días en que fue
puesto a prueba (martes, miércoles, jueves, y hoy domingo; viernes también). El único día
sin esta fuga, el sábado, tuvo una fuga distinta y más simple: entrar sin stop fuera de
horario, sin revancha de por medio. Eso dice algo importante: cuando no hay persecución, el
hábito de "sin stop" sigue ahí solo, suelto.

## ¿Mejora o empeora?

**Empeora, con el dato en contra, no por sensación.** El % de días limpios sigue en 0%,
igual que la semana pasada, pero el volumen de R1 casi se duplicó (76 a al menos 138) y el
salto de cuenta, que la semana pasada se mencionaba como fuga secundaria, esta semana
apareció en 5 de 6 días con dato. El único punto a favor real: el sábado fue el primer día
en semanas sin una sola re-entrada de venganza, pero domingo volvió a la peor forma de la
semana (12 R1 en una sola sesión, 4 cuentas tocadas). No es una mejora sostenida, es un
respiro de un día. El acuerdo de la semana pasada no se cumplió ni un día; se marca como
roto.

## Ajuste propuesto (1)

Escribir otra vez "cerrar la plataforma al tocar el day-stop" no va a funcionar: ya se
escribió, dos veces, y se rompió siempre de la misma forma, abriendo una cuenta nueva. El
problema no es la regla, es que la vía de escape (otra cuenta disponible) siempre está
ahí. Se cambia el candado de la promesa a la plataforma misma: **una sola cuenta abierta a
la vez en toda la sesión.** Mientras una cuenta esté en day-stop o bloqueada, no se abre
ninguna otra hasta que termine el bloqueo de 24 horas. Si la tentación es "pruebo en otra
cuenta", ya no hay otra cuenta disponible que probar.

## Nota aparte, hoy

Sigue abierta una posición de BTC corto (Direct 10K, con stop) al momento de escribir
esta review, en la quinta cuenta tocada del domingo. Resolverla con el plan en la mano, no
con el impulso de seguir operando.
