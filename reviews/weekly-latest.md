# Review semanal - 2026-W52 (21-27 dic)

## Marcador de disciplina

**0 de 7 días con proceso limpio (0%)**, igual que las seis semanas anteriores.

- Lunes 21: ROTO. 21 trades (tope 5), 13 R1_REVENGE, 9 NO_STOP, 5 DAY_STOP_HIT, 1 cuenta
  perdida (Direct 25K Funded, no se reabrió), racha de 6, -88.11R.
- Martes 22: ROTO. 57 trades, 37 R1_REVENGE, 31 NO_STOP, 52 OVER_MAX_TRADES, 26
  DAY_STOP_HIT, 8 de 12 cuentas marcadas LOST_ACCOUNT, racha de 12, -66.11R. Cero
  capturas manuales.
- Miércoles 23: ROTO. 43 trades, 38 OVER_MAX_TRADES, 33 DAY_STOP_HIT, 27 R1_REVENGE, 27
  NO_STOP, 4 cuentas perdidas (siempre en Ascent 5K - Level 2), racha de 13, -27.61R. Se
  operó NQ fuera de plan casi todo el día.
- Jueves 24: ROTO. 27 trades, 21 OVER_MAX_TRADES, 18 NO_STOP, 14 DAY_STOP_HIT, 13
  R1_REVENGE, las 6 cuentas tocadas terminaron en LOST_ACCOUNT, -32.99R. Nochebuena:
  plan de futuros y cripto en WAIT/sin zona todo el día; se operó igual.
- Viernes 25: ROTO. 16 trades, 8 R1_REVENGE, 5 NO_STOP, 14 DAY_STOP_HIT, 4 cuentas
  perdidas, racha de 9, -59.33R. Navidad (NYSE cerrado): la cuenta nueva abierta 3
  minutos después de perder la anterior rompe de forma directa el acuerdo del 20 de
  diciembre.
- Sábado 26: ROTO. 19 trades, 4 cuentas perdidas (Elite 10K, dos Ascent 5K - Level 3,
  Elite 3% DLL 25K), al menos 10 trades sin stop, -47.12R. **Brecha de dato:** no quedó
  guardada la foto de `live/trader.json` de ese día, así que no hay conteo confiable de
  R1_REVENGE/OVER_MAX_TRADES/DAY_STOP_HIT para el sábado; se reconstruyó con el libro de
  trades y los nudges en vivo, que sí persistieron. Ahí aparece por primera vez AFTER_LOST:
  una reentrada ganadora (+4.56R) ejecutada 4 minutos después de perder una cuenta,
  **dentro** de la ventana de 12 horas que el sistema ya había anunciado como bloqueada.
- Domingo 27 (hoy, parcial, sesión aún abierta a las 16:40 CT): 18 trades cerrados, 8
  R1_REVENGE, 9 NO_STOP, 13 OVER_MAX_TRADES, 17 DAY_STOP_HIT, 2 cuentas perdidas (Elite
  3% DLL 25K FP-89042397, Ascent 5K FP-80289782), racha de 6, -49.44R hasta ahora. 6
  nudges de AFTER_LOST en lo que va del día, el más de toda la semana. Hay una posición
  de BTC abierta sin stop en este momento (Ascent 5K - Level 2, desde las 16:20 CT),
  justo después de cerrar otro trade en rojo en la misma cuenta.

**Totales de la semana (lunes a lo que va del domingo): al menos 98 R1_REVENGE (sin dato
confiable del sábado), 109 NO_STOP, 29 cuentas marcadas perdidas, los 7 de 7 días sobre
el tope de 5 trades, pnlR -370.71 (parcial, domingo sigue abierto).**

Comparado con la semana previa (W51: 94 R1, 56 NO_STOP, 14 cuentas perdidas, 6 de 7 días
sobre tope, -178.22R): todo empeora y por mucho. NO_STOP casi se duplica (56 a 109), las
cuentas perdidas también casi se duplican (14 a 29), el P&L cae de -178R a -371R, y esta
semana los 7 días estuvieron sobre el tope (la semana pasada fue 6 de 7). R1_REVENGE se
mantiene parecido en número (94 a 98), pero con un hueco real de dato el sábado, así que
el número real probablemente es mayor, no menor.

## Patrón recurrente

El mismo de las últimas siete semanas: perseguir una pérdida sin pausa. Pero esta semana
se ve una escalada clara en los últimos dos días: ya no hace falta abrir otra cuenta para
romper el acuerdo del 20 de diciembre, ahora se vuelve a entrar directamente dentro de la
ventana de 12 horas que el propio sistema ya anunció como bloqueada (AFTER_LOST): 1 vez
el sábado, 6 veces hoy domingo. El acuerdo de la semana pasada (bloqueo automático a
nivel de cuenta) no evitó esto porque el problema ya no es reabrir la cuenta perdida, es
seguir operando durante el tiempo de pausa mismo, muchas veces sin stop y sin ticket de
plan a la vez.

## ¿Mejora o empeora?

**Empeora, y de forma clara en el dato duro.** NO_STOP y cuentas perdidas casi se
duplican, el P&L cae de -178R a -371R, y los 7 días de la semana terminaron sobre el
tope de trades (antes 6 de 7). El ajuste de la semana pasada sobre bloqueo automático de
cuenta, si se implementó, no se nota en el comportamiento: la fuga simplemente se movió
un paso antes, a operar durante la ventana de bloqueo anunciada en vez de esperar a
reabrir la cuenta.

## Ajuste propuesto (1)

Que el bloqueo no dependa de que Jesús reaccione al nudge AFTER_LOST: mientras la ventana
de 12 horas post-pérdida esté activa, que cualquier orden nueva se rechace o se ignore de
verdad (no solo se avise), igual que se pidió la semana pasada para la cuenta recién
perdida. Esta semana deja claro que el problema ya no es "abrir otra cuenta", es "seguir
operando durante el tiempo que el sistema ya marcó como pausa".

## Nota aparte, hoy

Al momento de escribir esto (domingo, 16:40 CT) hay una posición de BTC abierta sin stop
en la cuenta Ascent 5K - Level 2, abierta a las 16:20 CT justo después de cerrar otro
trade en rojo (-5.36R) en la misma cuenta. Resolver esto antes de seguir operando hoy.
