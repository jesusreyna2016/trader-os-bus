# Contexto, meta revision semanal 2026-12-21 a 2026-12-25

Semana de un solo giro grande: lunes y martes confirmaron una tesis bajista de fondo en NQ/ES/GC/YM
(con CL en squeeze alcista aparte), pero el miercoles los 4 indices/metal revirtieron a la vez en Asia
y NY extendio con fuerza completa (NQ +429.5p, YM +259p en la sola sesion), borrando en un dia buena
parte de la calibracion de zonas against. Jueves confirmo el dia 2 alcista (Nochebuena, cierre
anticipado) y viernes 25-dic fue Navidad: CME cerrado todo el dia, cero barras de futuros, **sin
plan ni calificacion posible** (no se reconstruye, no cuenta en la estadistica). 4 de 5 dias con
`reviews/contexto/<fecha>.md` y calificacion automatica (`grade_plans.py`) con velas reales.

## Marcador de la semana por instrumento

(De `grades/2026-12-21..24.json`, el hitLog de esos 4 dias; viernes sin dato, no cuenta. "/\" contra
la semana pasada 2026-12-14..17.)

- **NQ**: sesgo 50% (5/10) baja vs 57% · escenario A 67% (6/9) baja vs 100% · zona 33% (2/6) sube vs
  12% (incluye el poc_reversion de Asia del miercoles, +6.36R) · EM dentro 45% (5/11) baja vs 70%.
- **ES**: sesgo 64% (7/11) sube vs 43% · escenario A 62% (5/8) baja vs 89% · zona 20% (1/5) sube vs
  14% · EM dentro 27% (3/11) baja vs 40%.
- **GC**: sesgo 29% (2/7) baja fuerte vs 67% · escenario A 25% (2/8) baja vs 57% · zona 0% (0/4) baja
  vs 25% · EM dentro 64% (7/11) sube vs 60%. El peor instrumento de la semana en direccion.
- **YM**: sesgo 80% (8/10) sube vs 75% (el mejor del grupo, 2a semana seguida) · escenario A 80%
  (8/10) sube vs 75% · zona 0% (0/6) baja fuerte vs 40% · EM dentro 64% (7/11) sube vs 60%.
- **CL**: sesgo 75% (6/8) sube vs 67% · escenario A 67% (4/6) sube vs 25% · zona 33% (1/3) sube vs 0%
  · EM dentro 55% (6/11) baja vs 70%. Unico simbolo con dos giros de narrativa completos en la semana
  (squeeze roto lunes-martes, squeeze de vuelta el jueves).
- **Global**: `predictionScore` ponderado 57.9% (n=3128), practicamente plano vs 57.8% (n=2939) la
  semana pasada (solo 189 muestras nuevas, semana corta por el feriado). Zona global (hitLog de la
  semana) 17% (4/24) sigue muy baja, similar a 19% (5/26) la semana pasada: el sesgo y el escenario A
  acertaron parejo o mejor en ES/YM/CL, pero las zonas tacticas siguen sin ser el fuerte del metodo
  cuando el movimiento es grande y direccional.

## Donde fallo y lo que mejor paga

Blind spots con mas n (`scorecard.blindSpots`): zona en `weekday=wed` 11% (n=27) vs 21% promedio (el
mismo miercoles de la reversion volvio a pegarle a las zonas); zona en `crossAsset=with` 5% (n=20) vs
21%; sesgo de ES en `calendar=major` 30% (n=20) vs 43% (el mismo blind spot que sostiene el
`convictionCap` vigente, sin cambio). Ninguno cruza n>=40 para un `convictionCap` nuevo. Strengths con
mas n: escenario A con `bias=neutral` 78% (n=23) vs 64%; escenario A de CL con `crossAsset=mixed` 82%
(n=22) vs 64%; sesgo de CL con `news=medium` 71% (n=21) vs 60%.

## Expectativa en R

`python3 method/weekly_r.py`: plan **-0.40R** (n=24, 17% ganan), igual de debil que -0.40R (n=26) la
semana pasada: las zonas against siguen siendo la celda mas castigada por la reversion del miercoles.
Ejecucion real **-0.08R** (n=33, 42% ganan), identica en magnitud a -0.08R la semana pasada: against
-0.68R (n=11, 27% ganan), in-plan -0.42R (n=8, 25% ganan), off-zone **+0.58R** (n=14, 64% ganan, la
unica celda positiva y esta vez clara ganadora sobre in-plan), 9 posiciones sin stop del plan vigente
para medir. Brecha **-0.32R por trade**, igual que la semana pasada (el plan pierde mas que la
ejecucion real). Plan cripto +0.02R (n=12, 75% ganan), mejora vs -0.06R la semana pasada.

## Plan vs ejecucion

De `scorecard.execution.planFit` (acumulado historico, no solo esta semana): in-plan NQ crecio a n=9
(22% ganador, +5.59pts), subio de n=2 la semana pasada (primera muestra con algo de cuerpo). Against
NQ n=169 (27.2% ganador, -6.09pts) y off-zone NQ n=201 (24.9% ganador, -10.04pts) siguen perdiendo en
promedio por igual. In-plan sigue siendo la celda mas chica pero ya con puntos promedio positivos
contra las otras dos negativas: la muestra sigue corta para concluir, pero la direccion apunta a que
quedarse en plan paga mas que salirse de el, al reves de lo que paso esta semana en la ejecucion en R
de arriba (ahi off-zone gano mas que in-plan, muestra todavia muy chica para ambas lecturas).

## Contexto fuera del grafico

Lunes: `crossAsset.tone` risk-on (VIX -14.7% en 5d) iba en contra de los 3 fades cortos de indices y
del fade largo de GC, pero YM (tambien corto) fue el mejor sesgo del dia: el tono no explico todo.
Martes-miercoles: VIX siguio cayendo y rompiendo minimos (contango sostenido, -30.9% en 5d) mientras
el rendimiento a 10 anos subia, presionando a GC; jueves el VIX rompio minimos de nuevo (-7.76%) justo
cuando NQ/ES/YM extendieron con fuerza completa: el tono risk-on SI coincidio con el giro alcista de
miercoles-jueves, al reves de lo que paso el lunes. GC fue el unico instrumento donde el cruce de
activos (rendimientos subiendo) explico su semana completa de bias fallido.

## Ejecucion de la semana

`live/journal.json` trajo dato en **4 de 5 dias** de la semana (falta 2026-12-24, hueco del journal,
no del mercado); peor cobertura que los 5/5 de la semana pasada. Disciplinado **0%** (0/4 dias),
3/4 con `overtrade` y **4/4 con `revenge`** (empeora vs 4/5 la semana pasada), racha de perdidas mas
larga 6 seguidas (lunes y martes, vs 7 la semana pasada). `fullStopRate` de la semana **64%** (29/45
posiciones), peor que el 53% de la semana pasada y por encima del acumulado de 45 dias (~47%);
`scratchRate` 0% (0/45); sin dato de parciales (null los 4 dias). La guarda de datos de la seccion 6
sigue activa (`graded=0`): no se puede hablar de contra-sesgo ni fuera de zona especifico.

## Que se repitio

1. El archetipo `bounce_val` vuelve a diverger del prior vigente (winRate agregado 0.48 vs prior 0.63,
   winN=50>=30, diverge -0.15): segunda vez consecutiva que este arquetipo rinde menos de lo que su
   override asume, tras el ajuste 0.68->0.63 del 2026-11-22.
2. `predictionSkip` de `GC|range` sigue sobre el umbral de retiro (0.40) por **segunda semana seguida**
   (41.8% la semana pasada, 42.76% esta semana, n=76): corresponde retirarlo.
3. GC paso las 5 sesiones de la semana en `thesisAlign` **CONFLICT** sin resolver (marcos 1h/4h
   enfrentados toda la semana): el peor sesgo del grupo no es casualidad, es el simbolo que el metodo
   mismo marca como bloqueado.
4. `emCalibration` se activo por primera vez con `n=30` por celda el lunes (el problema de EM
   sub-calibrado medido desde octubre quedo corregido: GC Asia pasa a mult 1.99, NQ Asia a 1.49).

## Cambios de la semana

**Aplicados** (auto-aplicables, clase segura, solo `state.overrides`):
- `overrides.zonePriors.bounce_val`: 0.63 -> **0.58** (winRate agregado 0.48, winN=50>=30, diverge
  -0.15 > 0.10 segun `method/zone_type_rates.py`; ajuste de -0.05 por la regla de 6.1).
- `overrides.predictionSkip["GC|range"]`: **retirado**. `predictionScore["GC|range"].rate` = 0.4276
  (n=76), sobre el umbral de 0.40 dos semanas seguidas (0.418 la semana pasada, 0.428 esta semana):
  la condicion que lo activo (rate<0.40) dejo de cumplirse.

Sin cambios en `convictionCap` (ES|calendar=major sigue con blind spot -13pts, n=20, sin motivo para
retirarlo) ni otros arquetipos (`retest_break` diverge -0.009, `golden_zone` -0.079, ambos dentro de
banda).

**Estructurales** (bajo revision de Jesus, no aplicados):
1. GC paso 5/5 sesiones en `frameConflict` real sin resolverse: considerar si el metodo necesita
   degradar explicitamente a AVOID (no solo WAIT) cuando el conflicto de marcos pasa de 3 dias
   seguidos, en vez de dejarlo indefinido como esta semana. Campo: `method/instructions.md`, logica
   de `verdict`/`thesisAlign`.

## Leccion de la semana

Una sola reversion violenta el miercoles volvio a borrar la calibracion de zonas against (igual que
hace dos semanas), pero esta vez la ejecucion real no se quedo atras del plan: la brecha de -0.32R se
repite identica, y dentro de ella off-zone goleo a in-plan por primera vez con muestra que no es
trivial (+0.58R vs -0.42R), senal de que salirse del plan esta semana especifica no fue necesariamente
el error, el movimiento fue demasiado grande para cualquier zona tactica.

## Regimen

- **NQ**: entra la semana en corto de fondo confirmado (dia 2 bajista desde el 2026-12-23-pre-asia),
  se rompe con violencia total el miercoles en NY (+429.5p), reinicia LARGO dia 1; sale la semana
  (jueves, ultimo dato real) en largo dia 2 CONFIRMADO, ALIGN, sin `frameConflict`.
- **ES**: mismo patron, corto confirmado -> giro miercoles -> largo dia 2 CONFIRMADO, ALIGN. El COT
  corto extremo (pct3y 71) sigue de combustible para otro squeeze si el fade vuelve a fallar.
- **GC**: entra en corto de fondo fragil (balance de 2 dias), rompe a la baja el martes-miercoles pero
  nunca resuelve el conflicto de marcos 1h/4h; sale la semana en GIRA/CONFLICT sin confirmar, el unico
  instrumento sin tesis clara al cierre del jueves.
- **YM**: corto confirmado -> ruptura fallida miercoles (reclamo completo de la caja de chop) -> largo
  dia 2 CONFIRMADO, el mas estirado del grupo (+318p en NY del jueves), cierra la semana ALIGN.
- **CL**: entra en squeeze alcista de 5 dias, lo rompe con estructura real el martes-miercoles
  (CONFIRMADO dia 2 bajista), y el jueves en NY vuelve a girar con otro squeeze que deja la narrativa
  **EVOLVING**: el unico simbolo con dos giros completos de tesis en la misma semana.

## Perfil del trader

`state/trader-profile.json` bloque `observed` reescrito con la ventana 2026-12-21..2026-12-25 (4 de 5
dias con dato real, falta 2026-12-24 en el journal). Disciplinado 0% (0/4 dias), 3/4 con `overtrade`,
4/4 con `revenge` (empeora vs 4/5 la semana pasada), racha de perdidas 6 (lunes y martes), `fullStopRate`
de la semana 64% (29/45, peor que el 53% de la semana pasada), `scratchRate` 0% (0/45), sin dato de
parciales. Contra-sesgo y fuera de zona siguen en `null` (guarda de datos de la seccion 6 activa,
`graded=0`). `exitBaseline` se deja igual: este contenedor no tiene clonado `../scalp-cc-bus`, no hay
`exit-baseline.json` que leer.
