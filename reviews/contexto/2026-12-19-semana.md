# Contexto, meta revision semanal 2026-12-14 a 2026-12-18

Semana con dos gaps de infraestructura: el jueves 18-12 los feeds (`live/feeds.json`, `market.json`,
`news.json`, `edge.json`) se congelaron a las 15:01 UTC (09:01 CT) y las corridas `pre-london`/`pre-ny`
de ese dia no corrieron (limite de cuenta), asi que Londres y NY del jueves quedan **sin plan**. El
viernes la pre-asia SI corrio pero con el mismo apagon ya en 506 min: los 5 simbolos quedaron fuera del
plan (sin niveles frescos, regla de la seccion 2) y por tanto **sin review ni calificacion** ese dia
completo. Los 4 dias restantes (lunes a jueves Asia) tienen `reviews/contexto/<fecha>.md` y calificacion
automatica (`grade_plans.py`) con velas reales. Semana dominada por dos reversiones violentas en NY
(lunes y martes, bajistas) seguidas de dos dias de short-squeeze alcista generalizado (miercoles y
jueves) que rompieron la narrativa de fondo de NQ/ES/YM.

## Marcador de la semana por instrumento

(De `grades/2026-12-14..17.json`, el hitLog de esos 4 dias; viernes sin calificar, no cuenta. "/\" contra
la semana pasada 2026-12-07..11.)

- **NQ**: sesgo 57% (4/7) sube vs 44% · escenario A 100% (10/10) sube vs 75% · zona 9% (1/11) cae fuerte
  vs 40%, las zonas against se tocaron y rompieron todas en las dos reversiones violentas · EM dentro 70%
  (7/10) sube vs 45%.
- **ES**: sesgo 43% (3/7) estable vs 40% · escenario A 89% (8/9) sube vs 56% · zona 10% (1/10) cae vs 25%
  · EM dentro 40% (4/10) baja vs 55%.
- **GC**: sesgo 67% (6/9) sube vs 62% · escenario A 57% (4/7) baja vs 60% · zona 17% (1/6) cae vs 50%
  (muestra chica) · EM dentro 60% (6/10) sube vs 36%.
- **YM**: sesgo 75% (6/8) sube vs 50% · escenario A 75% (6/8) igual · zona 22% (2/9) estable vs 20% · EM
  dentro 60% (6/10) sube vs 36%.
- **CL**: sesgo 67% (4/6) sube vs 50% · escenario A 25% (1/4) cae fuerte vs 86%, las 3 zonas de
  poc_reversion/bounce_val nunca se tocaron en 3 de 4 sesiones · zona 0% (0/3) cae vs 60% · EM dentro 70%
  (7/10) sube vs 64%.
- **Global**: `predictionScore` ponderado 57.8% (n=2939), sube apenas vs 57.5% (n=2740) la semana pasada
  con 199 muestras nuevas (confirma otra vez que `update_scorecard.py` acumula bien). Zona global
  (hitLog de la semana) 13% (5/39) cae fuerte vs 38% (8/21): el sesgo y el escenario A acertaron mejor
  que nunca esta semana, pero las zonas tacticas de entrada (el stop ajustado) fueron arrasadas por la
  violencia del movimiento, no por mala lectura direccional.

## Donde fallo y lo que mejor paga

Blind spots con mas n (`scorecard.blindSpots`): zona en `weekday=wed` 10% (n=20) vs 23% promedio; escenario
A en `weekday=fri` 32% (n=19) vs 64%; sesgo de ES en `crossAsset=mixed` 24% (n=17) vs 36%. Ninguno llega a
n>=40 (umbral para proponer `convictionCap` nuevo). Strengths con mas n: sesgo en `crossAsset=against` 66%
(n=35) vs 49% promedio (justo lo que paso el miercoles: risk-on fuerte con sesgo a favor); escenario A los
jueves 77% (n=30) vs 64%; sesgo de CL con `news=medium` 67% (n=18) vs 56%.

## Expectativa en R

`python3 method/weekly_r.py`: plan **-0.40R** (n=26, 19% ganan), cae fuerte vs +1.17R (n=21) la semana
pasada: las zonas against de la 8e, la base del metodo, fueron la peor celda posible esta semana. Ejecucion
real **-0.08R** (n=54, 35% ganan), mejora vs -0.74R la semana pasada: against -0.34R (n=28, 29% ganan),
off-zone +0.20R (n=26, 42% ganan, la unica celda positiva), 18 posiciones sin stop del plan vigente para
medir. Brecha **-0.32R por trade** (el plan pierde mas que la ejecucion real, al reves de las ultimas
semanas donde el plan ganaba y la ejecucion perdia). Plan cripto -0.06R (n=9, 56% ganan) vs +0.98R la
semana pasada.

## Plan vs ejecucion

De `scorecard.execution.planFit` (acumulado historico, no solo esta semana): in-plan NQ sigue en n=2 (0%
ganador, -12.75pts, sin trade nuevo clasificado in-plan esta semana), against NQ n=164 (27.4% ganador,
-5.73pts, subio de n=136), off-zone NQ n=197 (23.9% ganador, -10.58pts, subio de n=172). La muestra
in-plan sigue demasiado chica para concluir nada; against y off-zone de NQ siguen perdiendo en promedio
por igual, sin que ninguno gane claramente mas que el otro.

## Contexto fuera del grafico

Lunes: rally en Asia/Londres revertido con fuerza en NY por venta de tech/IA + miedo a mas subida de
tasas (sin dato calendarizado), explico la reversion de los 5. Martes: titular de Trump (16:44 CT) + VIX
+3.2% rompiendo el maximo de ayer + PPI de la manana aceptado, explico la segunda reversion bajista.
Miercoles: Retail Sales suave + VIX -6.4% volviendo a contango + COT crowded-short en ES/GC/CL + SMH
liderando (+5.5%, NVDA +3.4%) explico el short-squeeze generalizado. Jueves: el squeeze continuo con mas
fuerza aun (NQ +3.60%) pero sin lectura de titulares posible (feeds congelados desde las 15:01 UTC, sin
EIA real ni titulares de la tarde). Viernes: sin plan, sin lectura. El tono cruzado (`crossAsset.tone`)
fue un buen proxy toda la semana, cosa inusual: risk-off lunes/martes coincidio con las reversiones
bajistas, risk-on miercoles coincidio con el squeeze alcista.

## Ejecucion de la semana

Mejora real de cobertura: `live/journal.json` trajo dato en los **5 de 5 dias** de la semana (vs 2 de 5
la semana pasada), primera semana completa en mas de dos meses. Disciplinado **0%** (0/5 dias), 4/5 con
`overtrade` y 4/5 con `revenge` marcados (el miercoles, dia de solo 2 posiciones, fue el unico limpio de
ambos), racha de perdidas mas larga 7 seguidas (lunes). `fullStopRate` de la semana 53% (38/72
posiciones), mejor que el 76% de la semana pasada pero todavia por encima del acumulado de 45 dias (~40%);
`scratchRate` 1% (1/72); sin dato de parciales (`partials` null los 5 dias). La guarda de datos de la
seccion 6 sigue activa (`graded=0` en los 5 dias): no se puede hablar de contra-sesgo ni fuera de zona
especifico, solo conteos y calidad de salida.

## Que se repitio

1. Segunda semana seguida con un gap de cobertura por limite de cuenta/apagon de feed (la semana pasada
   fue el lunes 16h y el viernes completo; esta vez jueves tarde + viernes completo, mas de 29h seguidas).
2. Las zonas against de la 8e, que la semana pasada pagaron fuerte (+1.17R), esta semana fueron la peor
   celda: una reversion violenta y repetida (2 dias bajistas + 2 dias de squeeze alcista) rompe cualquier
   zona tocada sin importar cuan bien leido estuviera el sesgo.
3. `predictionSkip` de `GC|range` cruzo 0.40 por primera vez desde que se activo el 2026-09-12 (41.8%,
   n=67, vs 37.1% la semana pasada); si se mantiene sobre 0.40 la proxima semana corresponde retirarlo.
4. La hipotesis `H-2026-11-09-nq-es-giro-confirma-o-fakea` llego a confirmada (5a ocurrencia a favor,
   4/5=0.80): NQ y ES rompieron su invalidacion con cierre de 1h el miercoles y Asia del jueves continuo
   en vez de fadear. Se abrio una nueva, `H-2026-12-17-asia-post-squeeze-continua` (1/1): tras un dia de
   squeeze generalizado la Asia siguiente no hace el fade default de la 8e.

## Cambios de la semana

Sin cambios auto-aplicables esta semana, ningun umbral se cruzo de verdad:
- `predictionSkip`: ningun `<SYM>|<kind>` nuevo cruzo <0.40 con n suficiente; `GC|range` (ya activo desde
  2026-09-12) subio a 41.8% (n=67), primera vez sobre el umbral, se vigila la proxima semana.
- `zonePriors`: `method/zone_type_rates.py` no marco ningun arquetipo con divergencia > 0.10 y
  `winN>=30` esta semana (`retest_break` diverge 0.003, `bounce_val` -0.085, `golden_zone` -0.079, todos
  dentro de banda); los 3 overrides vigentes (`bounce_val` 0.63, `golden_zone` 0.32, `retest_break` 0.45)
  se mantienen sin cambio.
- `convictionCap`: `ES|calendar=major` sigue vigente (hipotesis `trial-es-calendar-major-cap` ya
  confirmada el 2026-12-16, sin motivo para retirarla). Ningun blind spot de sesgo nuevo llego a n>=40
  esta semana (el de mas muestra, zona `weekday=wed`, n=20).
- Hipotesis `trial-cont-against-aplus` sigue abierta: `zoneEdge continuation|against` n=45, avgR=0.04 (no
  confirma, falta n>=60; no refuta, avgR no es <0). `trial-golden-zone-tope-b` sigue abierta, sin zonas
  `golden_zone|against` nuevas esta semana (n=6, insuficiente para confirmar o refutar). `lastChecked`
  actualizado a hoy en ambas.

## Propuestas de metodo

1. Nueva: considerar un "modo squeeze confirmado" que suprima el fade de 24h de la 8e en la sesion
   siguiente cuando coincidan VIX cayendo >=5% intradiario, COT crowded en 2+ simbolos y liderazgo fuerte
   de semiconductores/SMH: el miercoles las 6 zonas against disparadas fallaron el 100% y el sesgo SHORT
   de NY fallo 0/3 esa noche. Solo 1 semana de evidencia (y la nueva hipotesis `H-2026-12-17-...` recien
   abierta la mide); no aplicar todavia. Campo: `method/instructions.md` seccion 8e.
2. Reafirmada: el blind spot de zona en dias normales de calendario sigue sin revisar con muestra fresca
   suficiente esta semana (no aparecio entre los de mas n); se mantiene la propuesta de bajar el peso del
   score de confluencia en zonas sin catalizador de calendario, pendiente de revisarla cuando vuelva a
   tener muestra nueva.

## Leccion de la semana

Dos dias de reversion violenta seguidos de dos dias de squeeze alcista borraron en una sola semana buena
parte de la calibracion de zonas against (zona global de 38% a 13%, plan de +1.17R a -0.40R), justo
cuando la cobertura se redujo por el segundo apagon de feed seguido (jueves tarde y viernes completo): el
sesgo y el escenario A siguieron leyendo bien la direccion (ambos subieron), la fuga estuvo en el stop
ajustado de las zonas tacticas frente a un movimiento demasiado grande y direccional para cualquier fade.

## Regimen

- **NQ**: entra la semana en corto dia1 (reiniciado el domingo) EVOLVING, whipsaw 0.20; el corto se rompe
  con violencia el miercoles en NY, reinicia LARGO dia1; sale la semana (ultimo dato valido, jueves) en
  largo dia2 CONFIRMADO con fuerza, ALIGN, sin `frameConflict`, whipsaw 0.20.
- **ES**: entra en corto de fondo EVOLVING (dia4), whipsaw 0.45; rompe el miercoles, reinicia LARGO dia1;
  sale en largo dia2 CONFIRMADO, ALIGN, sin `frameConflict`, whipsaw 0.20.
- **GC**: entra en corto de fondo dia1 (reiniciado el lunes en pre-london) ALIGN, whipsaw 0.20; confirma
  dia2 el martes; el miercoles en NY rompe su invalidacion 3718 con 4 cierres de 1h, reinicia
  neutral-alcista dia1 pendiente. El propio plan de la manana del jueves (antes de saber el resultado de
  esa noche) ya marcaba `frameConflict` ON y whipsaw 0.90, el mas alto de toda la semana: el metodo si
  vio venir el riesgo de giro antes de que ocurriera.
- **YM**: entra en corto de fondo dia2 ALIGN, whipsaw 0.20; rompe el miercoles, reinicia LARGO dia1; sale
  en largo dia2 CONFIRMADO con cierre pegado al maximo (98%), pero con `frameConflict` ON y whipsaw 0.55
  en el plan de salida, aviso de posible pausa.
- **CL**: entra en largo dia1 (reclamo de la pre-ny del domingo) ALIGN, whipsaw 0.30; confirma dia2 el
  martes y dia3 el miercoles-jueves (94%, +2.49%); sale en largo dia3, ALIGN, sin `frameConflict`, whipsaw
  0.20, aunque NY del jueves ya no extendio (cerro en 37% de su propia sesion). Fue la unica narrativa
  de la semana que no se rompio en ningun momento.

## Perfil del trader

`state/trader-profile.json` bloque `observed` reescrito con la ventana 2026-12-14..2026-12-18: primera
semana completa (5 de 5 dias) con dato real en el journal en mas de dos meses. Disciplinado 0% (0/5 dias),
4/5 con `overtrade` y `revenge`, racha de perdidas 7 (lunes), `fullStopRate` 53% (38/72, mejor que el 76%
de la semana pasada pero sobre mas muestra), `scratchRate` 1% (1/72), sin dato de parciales. Contra-sesgo
y fuera de zona siguen en `null` (guarda de datos de la seccion 6 activa, `graded=0` los 5 dias).
`exitBaseline` se deja igual: este contenedor no tiene clonado `../scalp-cc-bus`, no hay
`exit-baseline.json` que leer.
