# Contexto, meta revision semanal 2026-12-28 a 2027-01-01

Semana partida en dos por un apagon de datos de infraestructura, no de mercado: lunes y martes
(28-29 dic) llegaron con velas reales y calificacion completa, pero desde las 05:15Z del miercoles
30-dic el puente TradingView -> tos-bus-snapshot dejo de escribir y el bus quedo congelado ahi
mismo el resto de la semana (66h09 sin un dato nuevo al cierre del viernes, y sigue congelado hoy
sabado, ya 81h30). El miercoles quedo parcialmente calificado (solo ~6h de Asia), jueves y viernes
sin una sola vela real; viernes ademas fue feriado de Año Nuevo (CME cerrado). Solo 2 de 5 dias con
calificacion automatica completa (`grade_plans.py` con velas reales); los otros 3 se anotan "sin
dato para calificar", no cuentan en la estadistica de zonas/EM/sesgo, siguiendo la regla dura de no
inventar datos.

## Marcador de la semana por instrumento

(De `grades/2026-12-28..29.json`, el hitLog de esos 2 dias unicamente; miercoles/jueves/viernes sin
muestra. "/\" contra la semana pasada 2026-12-21..24.)

- **NQ**: sesgo 20% (1/5) baja fuerte vs 50% · escenario A 60% (3/5) baja vs 67% · zona 33% (1/3)
  igual vs 33% · EM dentro 14% (1/7) baja vs 45%.
- **ES**: sesgo 40% (2/5) baja vs 64% · escenario A 60% (3/5) baja vs 62% · zona 50% (2/4) sube vs
  20% · EM dentro 14% (1/7) baja vs 27%.
- **GC**: sesgo 50% (3/6) sube vs 29% · escenario A 50% (3/6) sube vs 25% · zona 67% (2/3) sube vs
  0% · EM dentro 29% (2/7) baja vs 64%.
- **YM**: sesgo 100% (2/2) sube vs 80% (el mejor del grupo otra vez, muestra minima) · escenario A
  25% (1/4) baja fuerte vs 80% · zona sin dato (0/0) · EM dentro 0% (0/7) baja fuerte vs 64%.
- **CL**: sesgo 75% (3/4) igual vs 75% · escenario A 43% (3/7) baja vs 67% · zona 33% (1/3) igual
  vs 33% · EM dentro 43% (3/7) baja vs 55%.
- **Global**: `predictionScore` ponderado 57.5% (n=3234) baja levemente vs 57.9% (n=3128), solo 106
  muestras nuevas (`predictionScoreLastDate` sigue en 2026-12-29, el apagon no dejo calificar nada
  despues). Zona global (hitLog de la semana) 46% (6/13) sube fuerte vs 17% (4/24), pero con n=13
  (la mitad de la semana pasada) el numero pesa poco: viene casi todo del martes.

## Donde fallo y lo que mejor paga

Blind spots con mas n, casi sin cambio por falta de muestra nueva: zona en `weekday=wed` 11%
(n=28) vs 24% promedio (tercera semana seguida con este patron, pero ningun corte cruza n>=40 con
3 semanas seguidas de umbral claro); sesgo de ES en `calendar=major` 29% (n=21) vs 42% (el mismo
blind spot que sostiene el `convictionCap` vigente, sin cambio); zona en `crossAsset=with` 5%
(n=20) vs 24%, sin muestra nueva. Strengths con mas n: escenario A en `weekday=thu` 72% (n=39) vs
62%; escenario A de CL con `crossAsset=mixed` 80% (n=25) vs 60%.

## Expectativa en R

`python3 method/weekly_r.py`: plan **+1.17R** (n=13, 46% ganan), el mejor numero de varias semanas,
frente a -0.40R (n=24) la semana pasada, aunque con menos de la mitad de la muestra (solo el martes
dejo zonas calificables con gatillo real, el resto de la semana sin velas). Ejecucion real **-0.03R**
(n=15, 27% ganan), las 15 posiciones clasifican `against` (ninguna `in-plan` ni `off-zone` esta
semana); el journal solo trae completo el 29-dic. Brecha **+1.20R por trade** (el plan gana mas que
la ejecucion, al reves de las ultimas semanas donde la ejecucion iba mejor o parejo). Plan cripto
-0.23R (n=5, 60% ganan), empeora vs +0.02R la semana pasada.

## Plan vs ejecucion

De `scorecard.execution.planFit` (acumulado historico, esta semana no sumo clasificacion nueva
`in-plan`/`off-zone`, solo `against`): `against` NQ sigue en n=186 (27.4% ganador, -5.67pts) y
`off-zone` NQ n=201 (24.9% ganador, -10.04pts); `in-plan` NQ se mantiene en n=9 (22.2% ganador,
+5.59pts), sin crecer esta semana. Misma lectura de varias semanas: `in-plan` sigue siendo la celda
mas chica pero con puntos promedio positivos contra las otras dos negativas, aunque la ejecucion
real de esta semana (arriba) fue 100% `against`, sin dato propio para comparar `in-plan` vs
`off-zone` dentro de la ventana.

## Contexto fuera del grafico

Lunes-martes: un shock geopolitico no calendarizado (escalada Cuba mas controles de chips) partio
ambos dias en dos sin aviso en el calendario macro; el sesgo corto medido por la 24h funciono
mientras duro y se volvio inservible en cuanto llego el titular. GC no reacciono como refugio frente
al shock (deberia subir, cayo los dos dias): el regimen de correlacion con el complejo de riesgo
(y un DXY fuerte) peso mas que la narrativa de safe-haven. Del miercoles en adelante no hay dato de
mercado ni de noticias que cruzar, bus congelado.

## Ejecucion de la semana

`live/journal.json` solo trajo dato en **1 de 5 dias** (29-dic; el 28-dic tiene hueco de journal
pese a ser dia normal de mercado, y 30/31-dic y 1-ene no tienen journal ni mercado calificable por
el mismo apagon). Con una sola muestra: disciplinado 0% (0/1 dia), `overtrade` si, `revenge` si,
racha de perdidas de **7 seguidas** (la peor cifra de varias semanas). `fullStopRate` de la semana
60% (9/15), `scratchRate` 0% (0/15), sin dato de parciales. La guarda de datos de la seccion 6 sigue
activa (`graded=0` en el acumulado): no se puede hablar de contra-sesgo ni fuera de zona especifico.
Con n=1 dia no hay comparacion honesta contra los 4 dias de la semana pasada.

## Que se repitio

1. ES volvio a dejar pasar movimiento real en WAIT/AVOID: 3 oportunidades perdidas el mismo dia
   (29-dic: `sweep_onh` Londres +2R, `fade_vah` NY +1.18R, mas `bounce_val` de CL en NY +1.58R).
   `missedOps` alto en Londres/NY de ES es patron de varias semanas, no un dia suelto.
2. El arquetipo `bounce_val` sigue divergiendo del prior vigente: winRate agregado ahora 0.472
   (winN=53, subio de winN=50) vs prior 0.58, diverge -0.108 (>0.10): tercera vez que este
   arquetipo rinde menos de lo que su propio override asume.
3. GC no reacciono como refugio frente a dos shocks geopoliticos seguidos (lunes y martes): segunda
   semana donde el oro se mueve con el complejo de riesgo en vez de cubrirse, apunte para el modelo.
4. La hipotesis `trial-cont-against-aplus` (`zoneEdge continuation|against`) paso a avgR=-0.05 con
   n=49 (>=45): cumple su `refuteWhen` por primera vez desde que se abrio el 14-nov. No se aplica
   el reverso en la 8e esta corrida porque la 6.1 limita los escritos del weekly a `state.overrides`
   y `state.reviews`; queda marcado abajo para que Jesus lo revise.

## Cambios de la semana

**Aplicados** (auto-aplicables, clase segura, solo `state.overrides`):
- `overrides.zonePriors.bounce_val`: 0.58 -> **0.53** (winRate agregado 0.472, winN=53>=30, diverge
  -0.108 > 0.10 segun `method/zone_type_rates.py`; ajuste de -0.05 por la regla de 6.1).

Sin cambios en `predictionSkip` (ningun kind bajo 0.40 esta semana) ni en `convictionCap`
(ES|calendar=major sigue con el mismo blind spot, n=21 por debajo de 40, sin motivo para retirarlo).

**Estructurales** (bajo revision de Jesus, no aplicados):
1. `trial-cont-against-aplus` cumplio su `refuteWhen` (`zoneEdge continuation|against`: n=49,
   avgR=-0.05, sobre el umbral n>=45 con avgR<0). La hipotesis original autoriza al weekly a
   devolver la continuacion against a tope B en la 8e si se refuta, pero el guardrail de 6.1
   restringe los escritos de este run a overrides/reviews: se deja aqui para que Jesus aplique el
   reverso en `method/contexto-plan.md` y en `state.hypotheses`.
2. CL lleva 3 dias seguidos sin sesgo que se sostenga una sesion entera (reversiones completas
   lunes-martes-miercoles); el review del 28-dic propone subir el liston de GO en CL hasta que el
   patron de barridas se calme. Sin muestra suficiente todavia para una regla dura, queda como
   propuesta.
3. ES sostuvo ALIGN 4 dias con friccion extrema (9 toques en el cumulo VAH/EMA/VWAP) antes de ceder
   el 30-dic; el review de esa fecha propone degradar ES a EVOLVING mas temprano cuando la friccion
   se mantiene varias sesiones, en vez de dejarlo en ALIGN hasta la ruptura.

## Leccion de la semana

Con el bus congelado 3 de 5 dias, el numero de la semana (plan +1.17R, zona 46%) pesa mucho menos
de lo que parece: nacio casi todo de un solo martes con shock geopolitico, no de una semana completa
de muestra. La leccion real es operativa, no de calibracion: el apagon sigue activo hoy sabado
(81h30) y sin que Jesus toque el puente TradingView, la pre-asia del domingo para el lunes puede
repetir el mismo snapshot congelado.

## Regimen

- **NQ**: entra la semana EVOLUCIONANDO dia 3 alcista, aguanta el shock del martes (dia 4,
  EVOLVING), pero el miercoles rompe con cierres de 1h sostenidos bajo el ONL: reinicia en dia 1
  bajista, congelado ahi desde entonces.
- **ES**: mismo patron, EVOLVING dia 4 tras el shock del martes, pero el miercoles baja a EVOLVING
  con daño severo (tesis casi rota, minimo intradia bajo el PDL sin confirmar cierre 1h): sostener
  ALIGN 4 dias con friccion extrema fue `sesgo_mal_leido`, congelado ahi desde el miercoles.
- **GC**: entra CONFLICT (marcos 1h/4h reabiertos), y el miercoles resuelve a la baja sin
  ambiguedad, CONFIRMADO bajista, sin reaccionar como refugio a dos shocks seguidos; congelado ahi.
- **YM**: sigue EVOLVING, 5a sesion seguida en la misma banda 50755-50943, patron
  `extreme_range_unresolved` (banda que se expande sin resolver, no banda que se resuelve);
  congelado ahi.
- **CL**: CONFLICT toda la semana, narrativa rota 3 veces sin sostener direccion mas de una sesion;
  el miercoles confirma bajista dia 2 con alineacion sostenida (el squeeze nunca se confirmo);
  congelado ahi desde entonces, el simbolo mas dificil del bus otra vez.

## Perfil del trader

`state/trader-profile.json` bloque `observed` reescrito con la ventana 2026-12-28..2027-01-01
(1 de 5 dias con dato real en `live/journal.json`: solo el 29-dic; falta el 28-dic por hueco de
journal, y 30/31-dic y 1-ene no tienen journal por el mismo apagon de infraestructura que rompio el
bus). Disciplinado 0% (0/1 dia), `overtrade` si, `revenge` si, racha de perdidas 7 (la peor de
varias semanas), `fullStopRate` de la semana 60% (9/15, mejor que el 64% de la semana pasada pero
sobre muestra minima), `scratchRate` 0% (0/15), sin dato de parciales. Contra-sesgo y fuera de zona
siguen en `null` (guarda de datos activa, `graded=0`). `exitBaseline` se deja igual: este
contenedor sigue sin `../scalp-cc-bus` clonado, no hay `exit-baseline.json` que leer.
