# Contexto, meta revision semanal 2026-11-30 a 2026-12-04

Segunda semana completa de esta lente desde la migracion de calibracion (2026-11-22), ya con una
semana previa para comparar (`2026-11-28-semana.md`). Los 5 dias tienen `reviews/contexto/<fecha>.md`
y calificacion automatica (`grade_plans.py`) completa: el miercoles (2026-12-02) solo corrio la
pre-asia por falta de cuota de la cuenta de Contexto (Londres y NY sin plan ese dia), pero el jueves
y el viernes ya corrieron las 3 sesiones a mano. `live/journal.json` sigue sin existir en el bus esta
semana, igual que las dos ventanas previas.

## Marcador de la semana por instrumento

(De `grades/2026-11-30..12-04.json` y el `hitLog` reconstruido de esos 5 dias; "/\" contra la semana
pasada, 2026-11-23..27.)

- **NQ**: sesgo 25% (2/8) baja fuerte vs 50% la semana pasada · escenario A 56% (5/9) baja vs 67% ·
  zona 25% (1/4) sube vs 0% · EM dentro 69% (9/13) sube fuerte vs 33%, el mejor EM de los 5 esta
  semana.
- **ES**: sesgo 18% (2/11) baja fuerte vs 43%, el peor sesgo de la semana · escenario A 44% (4/9) baja
  vs 50% · zona 13% (1/8) baja vs 0% (sigue siendo la zona mas floja) · EM dentro 54% (7/13) sube vs
  33%.
- **GC**: sesgo 50% (4/8) sube vs 43% · escenario A 55% (6/11) sube vs 50% · zona 29% (2/7) sube vs
  0% · EM dentro 46% (6/13) sube vs 33%.
- **YM**: sesgo 50% (4/8) sube vs 29% · escenario A 64% (7/11) sube vs 60% · zona 25% (3/12) sube vs
  25% (igual) · EM dentro 46% (6/13) baja vs 67%, el unico retroceso de EM de los 5.
- **CL**: sesgo 67% (6/9) sube vs 43%, el mejor sesgo de la semana · escenario A 44% (4/9) baja fuerte
  vs 86%, la caida mas grande de cualquier celda · zona 25% (2/8) sube vs 0% · EM dentro 46% (6/13)
  sube levemente vs 43%.
- **Global**: `predictionScore` ponderado 57.5% (n=2670), identico en numero exacto a la semana
  pasada: el sub-objeto no sumo muestra nueva esta semana aunque el `hitLog` si avanzo 5 dias,
  revisar si `update_scorecard.py` esta recalculando `predictionScore` en cada corrida. Zona global
  9/39 = 23% esta semana, mejora fuerte vs el 4% colapsado de la semana pasada, aunque sigue bajo el
  rolling 16-26% por simbolo.

## Donde fallo y lo que mejor paga

Los `scorecard.blindSpots` con mas n: zona en dias `calendar=normal` 6% (n=16) vs 18% promedio, el
peor y el de mayor muestra; sesgo de YM en `frame=conflict` y en `whipsaw=high` 33% (n=12 cada uno)
vs 44% promedio; sesgo de ES en `calendar=major` 18% (n=11) vs 32% promedio, el mismo contexto donde
ya existe el `convictionCap` activo desde 2026-11-21 (sigue vigente, la brecha no cerro). De
`scorecard.strengths`: escenario A en dias `macro=medium` 68% (n=34) vs 56% promedio, y escenario A
los martes 73% (n=26) vs 56% promedio, el mismo patron de martes fuerte visto la semana pasada
(n=12 entonces, ya duplico muestra).

## Expectativa en R

`python3 method/weekly_r.py`: plan -0.32R (n=39, 23% ganan), mejor que el -0.84R (n=16, 6% ganan) de
la semana pasada, con mas del doble de muestra. Ejecucion sin datos: `live/journal.json` no existe
en el bus esta semana, sincroniza el journal desde mywhyjournal.com; sin ese dato no hay brecha
plan-vs-tu que medir. Plan cripto -0.14R (n=10, 60% ganan), empeora vs +0.26R (n=5, 100% ganan) la
semana pasada.

## Plan vs ejecucion

Sin datos nuevos: `scorecard.execution.planFit` sigue con 144 posiciones acumuladas hasta
2026-11-18, nada que atribuir a 2026-11-30..12-04. No se puede decir si in-plan gano mas que
off-zone esta semana especifica, igual que la semana pasada.

## Contexto fuera del grafico

Semana con drivers de calendario debiles frente al movimiento real: lunes y miercoles sin ningun
driver listado, martes solo un titular de fondo de la Fed sin dato nuevo. El movimiento mas grande
de la semana, el giro risk-off amplio de Londres el jueves (indices y crudo abajo, oro arriba,
cripto -9 a -14% en 24h, GC a 124% del ADR), no tuvo ningun titular en el bus que lo explicara; lo
mismo la venta generalizada de indices en la vispera del NFP el viernes en Asia. El unico evento
real de calendario, el NFP del viernes (consenso 92K vs 165K previo), dio un pop de 15 minutos que
la apertura de contado vendio en los indices: el dato programado se cumplio, pero la reaccion de
mercado lo invirtio rapido. El tono cruzado (`crossAsset.tone`) fue "mixto" los 5 dias, sin una
lectura direccional limpia que coincidiera con el resultado neto de ningun dia.

## Ejecucion de la semana

`live/journal.json` ausente los 5 dias, tercera semana medida seguida sin ese archivo (igual que
2026-11-23..27 y 2026-11-09..13). Sin dato no hay disciplina, contra-sesgo ni fuga que medir esta
ventana. El rollup acumulado en `scorecard.execution.ALL` sigue fechado al 2026-11-18 (45 dias,
disciplinado 0%, 341 de 341 trades fuera de edge, 42 de 45 dias con overtrade, 38 con revenge,
partialRate 0.1%, fullStopRate 39.1%): numeros viejos, sin cambio posible de reportar esta semana.

## Que se repitio

1. `live/journal.json` ausente por tercera semana seguida: el bus sigue ciego para ejecucion real
   justo cuando el plan puro mejoro (-0.32R vs -0.84R la semana pasada).
2. Las zonas de reversion siguen sin confluencia real en dias sin catalizador de calendario (nuevo
   blindSpot formal, zona `calendar=normal` 6% n=16 vs 18% promedio): la misma causa que la semana
   pasada marco como `zona_sin_confluencia_real` (26 de 27 fallos), ahora con muestra suficiente para
   quedar en el scorecard.
3. El EM de CL en Asia sigue rompiendo la banda al alza: el jueves (lesson 3 del review del 2026-12-03)
   y referencias similares el miercoles y el lunes; `emCalibration.CL|asia` trae `errPctAtr` 17.4%
   (n=30) y GC|asia el peor de las 15 celdas con 35.7%, el ajuste automatico (`mult` 1.63) no esta
   cerrando la brecha.

## Cambios de la semana

Sin cambios aplicados esta semana: `GC|range` sigue bajo el umbral de `predictionSkip`
(predictionScore 38.4%, n=56, <0.40 y n>=20) sin cambio de estado desde 2026-09-12; ningun otro
`<SYM>|<kind>` cruzo el 0.40 (el candidato mas cercano, `CL|range`, quedo en 41.7%, por encima).
`method/zone_type_rates.py` no marco ningun arquetipo `actionable` esta semana (todos con
`winN<30` o divergencia dentro de +-0.10 contra su prior vigente). Ningun `blindSpot` alcanzo
`n>=40` para proponer o retirar un `convictionCap` nuevo; el `ES|calendar=major` activo desde
2026-11-21 sigue cumpliendo su condicion (18% vs 32% promedio esta semana, la brecha no cerro) y se
mantiene sin cambio.

## Propuestas de metodo

1. (reafirmada de la semana pasada) Bajar un escalon adicional el `winRate` de confianza de zonas de
   reversion cuando `whipsawRisk>=0.6` y el dia ya rompio su EM en la sesion previa: el nuevo
   blindSpot formal de zonas en `calendar=normal` (6% n=16) confirma el mismo patron con mas muestra.
   Campo: `method/instructions.md` seccion 4 (score de confluencia de zonas).
2. Revisar el ajuste automatico de `emCalibration` para `GC|asia` (errPctAtr 35.7%, el peor de las 15
   celdas sesion x simbolo, n=30) y `CL|asia`/`CL|london` (17.4% y 30.1%): el `mult` vigente no esta
   cerrando la brecha en varias sesiones seguidas. Campo: `method/update_scorecard.py` (calculo de
   `mult` por celda).
3. Tope de conviccion automatico para tesis de dia 1 en indices el dia de un evento `news=high`
   programado en la sesion: el viernes NFP mostro ES, YM y NQ con sesgo largo de dia 1 fallando en
   las tres corridas (la leccion del review del 2026-12-04 ya lo nombra para ES). Campo:
   `method/instructions.md` seccion 8e (conviccion por calendario).

## Leccion de la semana

El plan puro mejoro esta semana (-0.32R vs -0.84R, con el doble de muestra) y las zonas de reversion
tambien mejoraron en numero (23% global vs 4%), pero el bus completa tres semanas seguidas sin dato
real de ejecucion: sin `live/journal.json` no se puede saber si Jesus capturo esa mejora o la perdio
en la entrada.

## Regimen

- **NQ**: entra la semana en dia 9 de un corto estructural sin invalidarse (27424.50) con
  frameConflict activo (semanal ya largo vs sesion corta) y whipsaw 0.60; sale en dia 1 de un corto
  nuevo de Asia del viernes que Londres y el NFP devolvieron sobre el VWAP (estado CONFLICT),
  frameConflict sigue activo, whipsaw 0.55.
- **ES**: entra dia 9 del mismo corto estructural, ALIGN sin conflicto de marcos, whipsaw 0.45; el
  corto murio en NY el jueves (+500 pts); sale en dia 1 largo con tope de conviccion activo, estado
  CONFLICT (el corto nuevo de Londres del viernes tambien murio), whipsaw 0.50.
- **GC**: entra dia 2 de la tesis larga reinstalada el viernes anterior, ALIGN, whipsaw 0.30; la
  tesis se reinicio otra vez el miercoles (corto que murio, vuelta a largo dia 1) y de nuevo tras el
  rally del jueves a 3803.60 (124% del ADR); sale en dia 2 ALIGNED pero con un frameConflict nuevo
  (Cortex alcista vs Trend Checklist bajista en 1h), whipsaw 0.55.
- **YM**: entra y sale la semana ALIGN con la tesis alcista, de dia 4 a dia 8, sin conflicto de
  marcos en ningun punto, el regimen mas estable de los 5; cierra con maximo nuevo sobre 51261,
  estirado 6.94 ATR sobre el VWAP.
- **CL**: entra dia 1 EVOLVING (el giro largo de 3 dias se rompe, el semanal ya marca corto, tesis
  en reconstruccion), whipsaw 0.35; sale en dia 1 ALIGNED de un corto confirmado a -3.3% en 24h,
  vendiendo rebotes al VWAP, whipsaw 0.40.

## Perfil del trader

`state/trader-profile.json` bloque `observed` reescrito con la ventana 2026-11-30..12-04: sin dato
real otra vez (`live/journal.json` ausente los 5 dias, tercera semana seguida),
`disciplinedPct`/`againstBiasRate`/`outsideEdgeRate`/`exitQuality` en null. `exitBaseline` se deja
igual: este bus no tiene clonado `../scalp-cc-bus` (solo `trader-os-bus` esta presente en este
contenedor), no hay `exit-baseline.json` que leer.
