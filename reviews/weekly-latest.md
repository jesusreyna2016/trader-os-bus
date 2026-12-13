# Review semanal - 2026-W50 (7-13 dic)

## Marcador de disciplina

**0 de 7 días con proceso limpio (0%).** Los siete días cerraron ROTO, el mismo
resultado que las dos semanas previas (W48 y W49). Pero el dato no es parejo: lunes a
jueves (7-10) hay registro completo (trader.json del día, con lista de trades y P&L);
viernes y sábado (11-12) solo sobreviven los nudges del coach, sin lista de trades ni
P&L total (brecha de dato real, no días sin operar); domingo (hoy, 13) está parcial, con
la sesión todavía en curso al momento de escribir esto (17:15 CT).

- **R1 (revancha / reentrada sin pausa): al menos 63 casos** (lunes 33 de 41 trades,
  martes al menos 17, miércoles 5, jueves 6, viernes y sábado 0 registrados -aunque sin
  lista completa de trades no se puede descartar que hubiera más-, domingo 2 hasta ahora).
- **Entradas sin stop (NO_STOP): al menos 20 casos** repartidos en casi todos los días
  (lunes 3, martes 4 -dos de ellas con sobretamaño de 10.7x-26.9x-, miércoles y jueves
  varias mencionadas sin tag formal en cada trade, viernes 1 que terminó liquidando una
  cuenta, domingo 1 hasta ahora).
- **Cuentas fondeadas perdidas: al menos 7** (lunes 1 - Direct 10K Funded-, martes 4
  -Elite 5K y tres Elite 10K-, miércoles 1 -Funded 10K-, viernes/sábado 1 -Direct 2.5K
  Funded, perdida la madrugada del sábado tras una posición de BTC sin stop sostenida casi
  una hora-, domingo 1 hasta ahora -Elite 3% DLL 25K-).
- **Tope de 5 trades/día superado todos los días con dato** (lunes 41, martes 21,
  miércoles 14, jueves 13; viernes/sábado sin dato de conteo; domingo 3 hasta ahora, aún
  dentro del tope pero con la sesión abierta).
- **maxLossStreak** más alto de la semana con dato: 6 (martes).
- **pnlR con dato disponible: -39.05R** (lunes -24.37R, martes -27.43R, miércoles +11.04R,
  jueves +1.55R, domingo -13.84R hasta ahora; viernes y sábado sin dato de P&L).

Comparado con la semana previa (W49: 0% de días limpios, -68.74R, al menos 138 casos de
R1): el conteo de R1 baja de 138 a al menos 63, pero esa baja es sospechosa, no
necesariamente una mejora real, porque coincide exactamente con los dos días (viernes y
sábado) donde se perdió la lista completa de trades. Las cuentas perdidas, en cambio, suben
de forma clara: de "al menos 18 incidentes de salto de cuenta" la semana pasada a **al
menos 7 cuentas fondeadas perdidas por completo** esta semana, contadas una por una.

## Brecha de dato adicional: el plan dejó de publicarse

Lunes a jueves hubo plan de NY publicado cada día (aunque a veces tarde, como el lunes, que
llegó a las 08:04 CT). Desde el viernes 11 a mediodía no se volvió a publicar ningún plan
nuevo, ni de futuros ni de cripto: el plan de futuros que sigue activo en `live/plan.json`
es el "pre-asia" del 11, y el plan cripto vigente en `plans/crypto-latest.json` venció el
11 a las 14:45 UTC. Todas las entradas de viernes en la tarde, sábado y lo que va del
domingo se marcaron "sin plan" por partida doble: porque no había plan vigente a esa hora,
y porque no se publicó nada nuevo en casi tres días. Esto no es una falla de Jesús; es un
corte en la tubería de planes que hay que resolver aparte de esta review.

## Patrón recurrente

El mismo de las tres semanas anteriores: perseguir una pérdida saltando de cuenta en vez de
parar. Esta semana el patrón cobró su forma más cara hasta ahora: no solo saltar de cuenta,
sino perder la cuenta completa, siete veces contadas, incluida una posición de BTC que se
dejó sin stop casi una hora el viernes/sábado hasta que el mercado la liquidó solo. El
acuerdo firmado hace una semana ("una sola cuenta abierta a la vez; mientras una esté
bloqueada no se abre otra") se rompió el lunes (3 cuentas nuevas tras perder una), el
martes (6 cuentas en total) y hoy mismo domingo (al menos una cuenta nueva abierta después
de perder otra esta madrugada). Se marca roto.

## ¿Mejora o empeora?

**No se puede decir que mejora, aunque el conteo de R1 baje, porque la baja coincide con
una brecha de dato, no con una sesión más limpia.** Lo que sí es comparable entre semanas
-cuentas fondeadas perdidas- empeora: de una mención genérica de "salto de cuenta" la
semana pasada a 7 cuentas completas perdidas esta semana, una de ellas por dejar una
posición sin stop casi una hora. El acuerdo de "una sola cuenta a la vez" lleva dos semanas
seguidas roto desde el día en que se firmó.

## Ajuste propuesto (1)

Dejar de escribir promesas y usar lo que ya existe: el freno automático (`brake`) lleva
toda la semana corriendo en modo sombra, registrando con precisión lo que debería haber
pasado -reducir el tamaño cuando pasa de 3x la cuenta, poner stop cuando pasan más de
280 segundos sin uno, cerrar todo cuando se toca el día-stop, cerrar la posición si se
reabre dentro de la pausa de R1- y acertando las cuatro veces que se probó esta semana.
El problema ya no es si el freno sabe detectar la fuga; es que nunca actúa. Pasar el freno
de modo sombra a modo activo (que realmente reduzca, ponga el stop o cierre, no solo que lo
registre) es el único cambio que no depende de que Jesús se acuerde de una promesa en medio
del impulso.

## Nota aparte, hoy

Al momento de escribir esto (domingo, 17:15 CT) sigue abierta una posición larga de NQ en
la cuenta Elite 3% DLL 25K (FP-18778108), abierta dentro de la pausa de R1 tras la pérdida
de las 23:03 UTC, y el freno en sombra ya marcó dos veces que la habría cerrado. Resolverla
con el plan en la mano -si lo hay- antes de seguir operando hoy.
