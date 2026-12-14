# Contexto, meta revision semanal 2026-12-07 a 2026-12-11

Corrida fuera de horario (domingo/lunes en vez de sabado, por falta de cuota de la cuenta de Contexto
esos dias), pero la semana a revisar sigue siendo la ultima lunes a viernes cerrada. Los 5 dias tienen
`reviews/contexto/<fecha>.md` y calificacion automatica (`grade_plans.py`), aunque la cobertura no fue
completa: el lunes hubo un apagon de feed/velas de ~16h que bloqueo la calificacion de Londres y NY, y el
viernes la rutina `pre-london`/`pre-ny` nunca corrio (gap de cobertura, otra rutina sin creditos), asi que
solo Asia del viernes quedo calificada. Novedad real esta semana: `live/journal.json` trajo datos reales
por primera vez en un mes, aunque solo para 2 de los 5 dias (lunes y martes).

## Marcador de la semana por instrumento

(De `grades/2026-12-07..11.json` y el `hitLog` reconstruido de esos 5 dias; "/\" contra la semana pasada,
2026-11-30..12-04.)

- **NQ**: sesgo 44% (4/9) sube fuerte vs 25% · escenario A 75% (6/8) sube vs 56% · zona 40% (2/5) sube vs
  25% · EM dentro 45% (5/11) baja fuerte vs 69%, el jueves de shock desbordo la banda en los 5 simbolos.
- **ES**: sesgo 40% (4/10) sube fuerte vs 18% · escenario A 56% (5/9) sube vs 44% · zona 25% (1/4) sube vs
  13% · EM dentro 55% (6/11) igual que 54%.
- **GC**: sesgo 62% (5/8) sube vs 50% · escenario A 60% (6/10) sube vs 55% · zona 50% (1/2) sube vs 29%
  (muestra chica) · EM dentro 36% (4/11) baja vs 46%.
- **YM**: sesgo 50% (3/6) igual que 50% · escenario A 75% (6/8) sube vs 64% · zona 20% (1/5) baja vs 25% ·
  EM dentro 36% (4/11) baja vs 46%.
- **CL**: sesgo 50% (5/10) baja vs 67% · escenario A 86% (6/7) sube muy fuerte vs 44%, la mejor celda de la
  semana · zona 60% (3/5) sube vs 25% · EM dentro 64% (7/11) sube vs 46%.
- **Global**: `predictionScore` ponderado 57.5% (n=2740), practicamente identico al 57.5% (n=2670) de la
  semana pasada pero con 70 muestras nuevas: confirma que `update_scorecard.py` si suma muestra cada
  semana (la duda que dejo abierta el review pasado). Zona global (hitLog de la semana) 38% (8/21) sube
  fuerte vs 23% (9/39), aunque con mucha menos muestra, cuidado con leerlo como mejora limpia.

## Donde fallo y lo que mejor paga

Los `scorecard.blindSpots` con mas n: sesgo en `weekday=tue` 35% (n=31) vs 45% promedio; sesgo en
`crossAsset=with` 29% (n=21) vs 45%; sesgo en `weekday=mon` 30% (n=20) vs 45%. Aparte, con menos n pero
repitiendo: zona en dias `calendar=normal` 6% (n=18) vs 24% promedio, el mismo blind spot de la semana
pasada (6% n=16) con mas muestra, 2a semana seguida sin mejorar. De `scorecard.strengths`: escenario A los
jueves 80% (n=25) vs 61% promedio (el jueves de esta semana fue el dia del shock de CPI, escenario A
acerto casi todo), y escenario A de CL en dias `crossAsset=mixed` 87% (n=15) vs 70% promedio.

## Expectativa en R

`python3 method/weekly_r.py`: plan +1.17R (n=21, 38% ganan), mejora fuerte vs -0.32R (n=39) la semana
pasada, aunque con mas o menos la mitad de muestra. Ejecucion real -0.74R (n=28, 14% ganan), primera
lectura real de brecha en 4 semanas: against -0.45R (n=15, 20% ganan), off-zone -1.07R (n=13, 8% ganan),
10 posiciones sin stop del plan vigente para medir. Brecha +1.91R por trade (plan gana, la ejecucion
pierde). Plan cripto +0.98R (n=3, 100% ganan).

## Plan vs ejecucion

De `scorecard.execution.planFit` (acumulado, no solo esta semana, es el unico dato disponible): in-plan
NQ apenas n=2 (0% ganador, -12.75pts promedio), against NQ n=136 (27.2% ganador, -4.28pts), off-zone NQ
n=172 (21.5% ganador, -12.82pts). La muestra in-plan es demasiado chica para decir si gana mas que
off-zone; lo unico claro es que against y off-zone siguen perdiendo en promedio por igual.

## Contexto fuera del grafico

Lunes: apagon de feed/velas de ~16h bloqueo la calificacion de Londres y NY. Martes: el freno del metodo
se prendio (avgR -0.69) tras 5 zonas A+/B disparadas y las 5 en -1R. Miercoles: las zonas de reversion de
GC siguieron rompiendo de lado sin reclamo limpio, 2a sesion seguida. Jueves: CPI de EEUU (core y/y 2.9%
vs 2.6% previo) disparo un shock risk-off cruzado, VIX +26.5%, DXY +0.97%, BTC -7.4%, y los 5 instrumentos
cerraron el dia de futuros corto en 24h (-1.09% a -3.78%); el EM calendarizado (+20-25%) no basto para
ninguno de los 5, pero las zonas de reversion contra el movimiento de 24h si pagaron (7 de 15, incluido YM
fade_vah +14.07R). Viernes: el rebote tactico LONG post-CPI solo funciono limpio en GC; sin
`pre-london`/`pre-ny` ese dia, el giro fuerte de NQ/ES/GC durante Londres/NY del viernes (+380pts NQ,
+31pts ES, +38.8pts GC) nunca quedo calificado formalmente. El tono cruzado fue mixto casi toda la semana,
claramente risk-off solo el jueves.

## Ejecucion de la semana

Por primera vez en 4 semanas medidas, `live/journal.json` trajo datos reales (fuente "mi-mesa"), pero solo
para 2 de los 5 dias (lunes y martes; miercoles a viernes sin entrada `byDay`). Disciplinado 0% (0/2
dias), los dos con `overtrade` y `revenge` marcados, racha de perdidas de hasta 23 seguidas el lunes
(coincide con el apagon de feed). `fullStopRate` de esos 2 dias 76% (29/38 posiciones), muy por encima del
acumulado de 45 dias (39%); `scratchRate` 3% (1/38); sin dato de parciales (`partials` null los 2 dias).
El acumulado de 45 dias sigue en disciplinado 2%, 41/45 dias con overtrade, 42/45 con revenge,
`fullStopRate` 39%, `partialRate` 0%. La guarda de datos de la seccion 6 sigue activa (`graded=0`,
`withBias+againstBias+validEdge=0`): no se puede hablar de contra-sesgo ni fuera de zona todavia, solo
conteos.

## Que se repitio

1. El freno del metodo completo un ciclo entero: se prendio el martes (avgR -0.69) y se apago de nuevo
   para el viernes (avgR 0.31, asOf 2026-12-11), empujado por los ganadores grandes del jueves.
2. El blind spot de zonas en dias `calendar=normal` repite 2a semana seguida con mas muestra (6% n=16 la
   semana pasada, 6% n=18 esta), confirmando la propuesta de la semana pasada.
3. Las zonas de reversion de GC siguen rompiendo de lado sin reclamo limpio, visto el miercoles y otra vez
   el viernes.
4. Segunda semana con un gap de cobertura real por falta de creditos en otra rutina (la semana del
   2026-12-02 tambien perdio Londres/NY por el mismo motivo); esta vez fue el viernes completo.

## Cambios de la semana

Sin cambios aplicados esta semana, ningun umbral se cruzo:
- `predictionSkip`: `GC|range` sigue bajo 0.40 (37.1%, n=58) sin cambio de estado desde 2026-09-12; ningun
  otro `<SYM>|<kind>` con n suficiente cruzo el umbral.
- `zonePriors`: `method/zone_type_rates.py` no marco ningun arquetipo con `winN>=30` esta semana (todos
  por debajo o con divergencia dentro de +-0.10); `bounce_val` (0.63), `golden_zone` (0.32) y
  `retest_break` (0.45) se mantienen sin cambio.
- `convictionCap`: `ES|calendar=major` sigue activo (30% n=20 vs 46% promedio, brecha 16pts, no cerro;
  semana pasada 18% n=11). Ningun blind spot de sesgo llego a n>=40 para proponer uno nuevo (el de mas
  muestra, `weekday=tue`, llego a n=31).

## Propuestas de metodo

1. (reafirmada, 2a semana seguida) Bajar el `winRate` de confianza de zonas de reversion sin catalizador
   en dias `calendar=normal`: el blind spot formal sigue en el mismo nivel (6%) con mas muestra (n=16 ->
   n=18) vs 24% promedio. Campo: `method/instructions.md` seccion 4 (score de confluencia de zonas).
2. Nueva: bucket de calibracion de EM mas agresivo para dias de shock macro simultaneo en los 5 simbolos
   (CPI/FOMC con VIX ya en backwardation): el jueves el ajuste estandar (+20-25%) se quedo corto en los 5
   a la vez, mismo patron visto el lunes (desborde en los 5, sin evento de calendario esa vez). Campo:
   `method/update_scorecard.py` (calculo de `mult` por celda); las celdas mas rezagadas siguen siendo
   `GC|ny` y `YM|ny`, ambas sobre 32% `errPctAtr`.
3. Matizar la propuesta 3 de la semana pasada (tope de conviccion dia-1 en indices en dias `news=high`
   programado): el jueves, dia de CPI programado, el sesgo de dia 1 en NQ/ES/YM acerto en las 3 sesiones,
   justo lo contrario del NFP del viernes anterior. Antes de aplicar el tope conviene distinguir
   CPI/FOMC con estres cruzado confirmado (donde el dia 1 si aguanto) de sorpresas de empleo tipo NFP
   (donde no aguanto). Campo: `method/instructions.md` seccion 8e.

## Leccion de la semana

El metodo volvio a mejorar fuerte esta semana (plan +1.17R, zonas de reversion contra el shock del jueves
pagando grande), pero dos gaps de infraestructura (apagon de feed el lunes, sin Londres/NY el viernes)
siguen comiendo cobertura real, y la primera muestra real de ejecucion en un mes (lunes y martes) muestra
una racha de 23 perdidas seguidas justo durante el apagon: la mejora de calibracion no sirve de nada si la
cobertura y la ejecucion no acompanan.

## Regimen

- **NQ**: entra dia 1 de un corto ALIGN con `frameConflict` activo, whipsaw 0.55; sale dia 2 de un corto
  ALIGN con el conflicto ya resuelto (off), whipsaw 0.40, tras el shock de CPI confirmar el corto de
  fondo.
- **ES**: entra dia 1 de un corto ALIGN sin conflicto, whipsaw 0.20; sale dia 3 EVOLVING con
  `frameConflict` activo, whipsaw 0.50, el rebote del viernes post-CPI desalineo la tesis.
- **GC**: entra dia 4 de la tesis larga, ALIGN sin conflicto, whipsaw 0.20; el shock del jueves gira la
  tesis a corto: sale dia 1 de un corto ALIGN, whipsaw 0.50.
- **YM**: entra dia 10 EVOLVING de un corto, whipsaw 0.30; sale dia 2 de un corto ALIGN, whipsaw 0.45.
- **CL**: entra dia 4 ALIGN (prior neutral, favorece fades de PDH/PDL), whipsaw 0.20; sale dia 7 de un
  corto ALIGN, whipsaw 0.35.

## Perfil del trader

`state/trader-profile.json` bloque `observed` reescrito con la ventana 2026-12-07..2026-12-11: dato real
parcial por primera vez en 4 semanas (lunes y martes, 2 de 5 dias; miercoles a viernes sin entrada en el
journal). Disciplinado 0% (0/2 dias), contra-sesgo y fuera de zona siguen en null (la guarda de datos de
la seccion 6 sigue activa, `graded=0`). Calidad de salida de esos 2 dias: `fullStopRate` 76% (29/38),
`scratchRate` 3% (1/38), sin dato de parciales. `exitBaseline` se deja igual: este bus no tiene clonado
`../scalp-cc-bus` (solo `trader-os-bus` esta presente en este contenedor), no hay `exit-baseline.json` que
leer.
