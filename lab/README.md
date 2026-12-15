# Lab · laboratorio de estrategias de Trader OS

Mide qué combinación de **estrategia + entrada + stop + salida + confluencia** funciona mejor,
solo con data propia (TradingView vía tus indicadores, Trader OS). Nada de velas de Yahoo.

## De dónde sale la data

| Fuente | Qué aporta | Desde |
|---|---|---|
| `tvbars/<día>.json` | Velas de 5m del **TDL Feed (FEED1)** con su contexto por vela: VWAP, EMA 20/50/200, EMA 20/50 1h, PDH/PDL/PDC, ON, IB, Asia, Londres, VA, chop, estiramiento ATR, dPos, SMT | cuando FEED1 mande `o/h/l/vol` (tdl-indicators, rama `feed-ohlcv`) |
| `events/*.jsonl` · TDL KL | Régimen y alineación cada 5m; toques y desenlaces de niveles (histórico desde 2026-11-22) | ya |
| `plans/` | Sesgo del plan pre-NY por símbolo | ya |
| `events/*.jsonl` · LAB_* | SUMMARY de los indicadores de estrategia (paridad) | al conectar sus alertas |

Ruta: FEED1 → `tos-ingest` (blob `tvbar:<día>:<SYM>`) → `tos-bus-snapshot` (cada 15 min) → `tvbars/`
→ GitHub Action `lab` (cada hora a :25) → `live/lab.json`.

## Qué se prueba (rejilla en `config.json`)

| Familia | Señal | Entradas | Stops | Salidas |
|---|---|---|---|---|
| **ORB** | primer cierre fuera del rango, ventanas **5 / 15 / 30 min** | al cierre · retest del borde (6 velas) | lado opuesto · medio · borde − 0.25 rango | 1R · 2R · 3R · 1x rango · cierre del día |
| **IBB** | primer cierre fuera del IB (60 min) | al cierre · retest | opuesto · medio · borde | 1R · 2R · +0.5x · +1x · cierre |
| **IBL** | primer toque de niveles **-50 / 0 / 25 / 50 / 75 / 100 / 150 %** del IB | límite en el nivel | 0.1 · 0.25 IB | 1R · 2R · siguiente nivel (25 %) |
| **IBR** | mismo toque: ¿respeta (rebota 0.25 IB) o lo atraviesa (cierre 0.1 IB al otro lado)? | | | |
| **SWR** | barrida de Asia, Londres, ON, PDH/PDL en NY + cierre de vuelta en 3 velas → reversa | al cierre del reclaim | extremo · extremo + 0.25 ATR | 1R · 2R · otro lado del rango · cierre |
| **SWC** | barrida aceptada (2 cierres fuera) → continuación | al 2º cierre | nivel ∓ 1 ATR5 | 1R · 2R · cierre |
| **VA80** | regla del 80 %: abre fuera del value area de ayer y vuelve a entrar con 2 cierres de 5m | al 2º cierre · retest del borde | borde ∓ 0.25 ATR5 · extremo de la sesión | POC · otro borde del VA · 1R · 2R |
| **RIF** | rango como TDL PA (5m: 16 velas, alto ≤ 2.5 ATR100, ruptura con cierre 0.05 ATR14 fuera) → ruptura → cierre que **invierte el FVG en contra** formado antes de la ruptura (≤ 20 velas, sin volver al rango) · a cualquier hora | al cierre de la inversión · retest del iFVG · CE del iFVG · retest del borde del rango | otro lado del rango · medio del rango · tras el iFVG · swing desde la ruptura | 1R · 2R · 3R · medida del rango · fin de ventana (6 h; futuros cierran 17:00) |
| **RBO** | la misma ruptura sin exigir iFVG (comparación) | al cierre de la ruptura · retest del borde | otro lado · medio · swing | igual |
| **ZON** | zonas del indicador de Mi Mesa (eventos `tocada` / `armada` de `session-analyst-bus/zones/events`) | **límite en la entrada de toda zona tocada** (sin el filtro de armada, que se conoce después; se cancela si la zona se resuelve antes) · al cierre del gatillo · gatillo + límite si regresa | el stop de la zona | TP1 de la zona · 1R · 2R · fin de ventana |
| **PB** | retroceso a **EMA20** o **VWAP** de 5m (venía ≥ 0.5 ATR5 del mismo lado; nivel de la vela anterior) | límite en la referencia · cierre de rechazo (vela del toque o la siguiente) | swing del toque · 0.5 ATR5 | 1R · 2R · máximo / mínimo del día |
| **VAO** | apertura frente al valor de cada perfil: dentro del VA (solo se mide si toca los dos bordes) · fuera del VA pero dentro del rango → vuelta al POC · fuera del rango → runner a favor | al cierre de la 3ª vela (15 min) | extremo de los 15 min + 0.1 ATR5 · 1 ATR5 (vuelta) · borde del rango − 0.25 ATR5 (runner) | POC · 1R · 2R · cierre del día |
| **VAE** | primera prueba de VAH o VAL viniendo de dentro: **rechazo** (cierra de vuelta dentro en ≤ 3 velas) o **aceptación** (2 cierres fuera) | al cierre · retest del borde (aceptación) | extremo + 0.1 ATR5 (rechazo) · 0.5 ATR5 dentro del borde · POC (aceptación) | POC · otro borde · 1R · 2R · cierre |
| **NPOC** | POC diario que el precio no ha vuelto a tocar: el de ayer (D1), el más cercano de los 10 días previos (Dn) y el de la semana anterior (W), a ≤ 1 ATR diario en la apertura | al cierre de la 1ª vela | a media distancia · a la misma distancia del otro lado | el POC |
| **MAP** | evento de TDL Level Map en un nivel de tiempo (DO, PDH / PDL, días previos con nombre, WO, PWH / PWL, MO, PMH / PML, vela de 4H anterior y apertura de la actual): **aceptado** (iFVG, FVG o 2 cierres al otro lado) o **rechazado** (barrida, ruptura fallida, mecha) · a cualquier hora | al cierre de la vela del evento | 0.25 ATR tras el nivel · extremo de 3 velas | 1R · 2R · fin de ventana (4 h) |

**Desde Globex:** ORB, IB y PB también se miden desde la apertura de la sesión, no solo desde las 09:30:
futuros desde Globex (18:00 ET del día anterior; el domingo 18:00 abre el lunes) hasta las 16:00, crypto todo
el día UTC y también sábado y domingo. Variantes `GX5m`, `GX15m`, `GX30m` (rango de apertura de Globex) y
`GXIB` (primera hora de Globex); PB corre en toda la sesión y su `time` dice en qué parte (`gx-asia`,
`gx-london`, o minutos desde las 09:30). La sesión en curso ya cuenta: lo que sigue abierto o sin llenar se
descarta hasta que la sesión termine. Las familias que por definición nacen en la apertura de NY (ORB / IB
de las 09:30, VA80, VAO, VAE, NPOC, SWR / SWC) siguen ancladas a las 09:30.

**Mapa de niveles:** MAP replica el motor de TDL Level Map con las velas del TDL Feed. Cada nivel real tiene dos
de control a ± 4 ATR que pasan por el mismo motor (`CTRL|...`, fuera del ranking). `levelMap.byEvidence` compara,
con la variante `lvl|2R`, cada tipo de evento real frente al de control; `byLevelFamily` hace lo mismo por familia de
nivel (D1 = ayer, Dn = días previos con nombre, PW, PM, 4H...). La puntuación de dirección (precio frente a aperturas
DO / WO / MO / 4H, EMAs 20 / 50 / 200 y su nube, EMA 20 de 15m / 1H / 4H / 1D, VWAP; `mapDir` agrupada por bloque,
`mapRaw` voto a voto) y la posición en el rango de hoy y de la semana (`rpD`, `rpW`) son confluencias de todas las
familias. `levelMap.scoreTest` mira si el signo de la puntuación acierta la hora y las 4 h siguientes.

**Volume profile:** VAO y VAE se corren sobre **cuatro perfiles** y la variante lleva el perfil delante
(`PD|...`): PD = el del día anterior que manda el TDL Feed (TradingView), PW = semana anterior, C3 =
compuesto de los 3 días previos, ON = overnight (inicio del día hasta la apertura de NY). PW, C3, ON y los
POC diarios de NPOC los arma el Lab con el volumen de las velas de 5 m (repartido por igual entre las filas
de su rango, filas = ATR diario / 50, value area 70 % como TradingView); un perfil solo cuenta con ≥ 80 % de
sus velas. `volumeProfile.compare` pone lado a lado, con la misma variante de referencia, el acierto y el
E[R] de cada perfil; `ownVsFeed` dice cuántos ticks difiere el perfil propio del día anterior del del Feed
(si sale grande, PW / C3 / ON no son comparables). NPOC tiene su propio control: un nivel espejo a la misma
distancia del otro lado de la apertura (`naked.*.mirrorPct`).

**Base de control:** IBL/IBR incluyen niveles a 12.5 / 37.5 / 62.5 / 87.5 % del IB. Si 25/50/75
no superan al control, el nivel no aporta (mismo criterio que la medición de TDL KL del 11-nov).
VA80: `va80.control` da el % de días que tocan los dos bordes del VA sin la regla (días que abren dentro
y todos los días); la regla solo vale si `afterReentry.reachedFarPct` queda claramente arriba.
RIF: `rangeIfvg` dice cuántas rupturas terminan invirtiendo un FVG y `vsBreakout` compara cada variante con
la ruptura sola con el mismo stop y target. Confluencias propias: `priorTrend` (tendencia de las 24 velas antes
del rango: en contra = reversa, el setup original), `sweptOpp` (el rango barrió el otro lado), `fakeBefore`,
`rangeBars`, `rangeAtr`, `boToInv` y `fvgAge`.
ZON: `zones.byEntry` compara las tres entradas con la misma salida. Confluencias propias: grado, lado, sesgo de
la zona (`al`), chop y estirado que manda el indicador, R hasta TP1 y si la zona tiene loH, sh5, ibh, pdh, sh4h o
ema200 entre sus niveles (las que más separaban en el reporte teórico; aquí se ve si se sostienen).
PB: la dirección la da el lado de llegada, no la tendencia, así que los toques con la tendencia 1h en
contra son el control; `lab.PB.trendTest` compara cada variante a favor frente a en contra.

**Confluencias** (en la vela de la señal, relativas a la dirección: favor / contra): VWAP, EMA 20/50,
EMA200, HTF 1h, régimen y alineación de TDL KL, plan pre-NY, chop, estiramiento, premium/discount,
SMT, gap vs cierre previo, hora desde la apertura, día de la semana, y en barridas si ya se tomó pre-NY.

**Reglas de simulación:** R neto con `costTicks` (2 ticks) por operación; stop y target en la misma vela
= stop; en la vela del llenado de un límite solo cuenta el stop; lo que sigue abierto se cierra a las 16:00.
El ranking ordena por `lb` = expR − 1 error típico, con mínimo `minN` (10) por variante y `comboMinN`
(20) por combinación, para no premiar rachas de pocos casos.

## Qué tan confiable es cada número

| Campo | Qué dice | Para qué |
|---|---|---|
| `days`, `se`, `lb` | días distintos, error típico **agrupado por día**, expR − 1 error | NQ y ES el mismo día, o 90 variantes de una ruptura, no son pruebas independientes |
| `ctrlExpR`, `edgeVsCtrl` | misma fecha, mismo riesgo y recompensa, pero vela y dirección **al azar** | si `edgeVsCtrl` ≈ 0 la señal no aporta: el resultado es del horario o del tamaño del stop |
| `walkForward` | elige con el 60 % más viejo de los días y mide en el 40 % nuevo; `survivors` = lo que siguió positivo | la defensa principal contra elegir por suerte entre cientos de combinaciones (desde 20 días) |
| `mfe`, `mae` (p50, p75) | cuánto fue a favor / en contra, en R, antes de salir | dónde poner stop y target sin multiplicar variantes |
| `ambPct`, `expROpt` | % de operaciones con stop y target en la misma vela de 5m; expR si todas esas hubieran ganado | el resultado real está entre `expR` y `expROpt`; si la brecha es grande, hace falta 1m |
| `nMore95` | operaciones que faltan para que la ventaja sea significativa al 95 % si se mantiene | no actuar antes |

Confluencias nuevas: `news` (high / medium / none, días con noticias USD de 07:00 a 16:00 ET; se acumulan en
`state/lab-news.json` porque `live/news.json` solo trae la semana), `pdClose` (dónde cerró ayer, relativo a
la dirección). Por estrategia, en terciles low / mid / high de la familia: `rangeAtr` (OR / IB contra el ATR
diario), `depth` (barrida en ATR5), `openDist` y `vaWidth` (VA80), `trendStr` (EMA20 − EMA50 en ATR5);
y `ibVsVA` (IB dentro / fuera / cruzando el VA de ayer), `nth` (1º, 2º o 3º pullback del día).

## Qué hay en `live/lab.json`

- `lab.<familia>.variants`: cada variante con n, % ganadoras, expR, pf, lb (y % de llenado en retest).
- `lab.<familia>.best` / `worst`: variante + 1 o 2 confluencias, las mejores y peores.
- `lab.<familia>.confluence`: efecto de cada confluencia sobre toda la familia.
- `ibLevels`: % de respeto por nivel del IB frente al promedio de los niveles de control.
- `klLevels`: histórico propio de TDL KL: % que aguanta por nivel, por papel (soporte/resistencia),
  régimen y alineación relativos, y sesión.
- `parity`: ORB del indicador LAB frente al motor.

## Buscador de patrones (`discovery.py`)

El Lab mide las familias de arriba; el buscador **propone reglas nuevas** con los campos del TDL Feed y
no da ninguna por buena hasta que se sostenga en velas que no existían cuando se encontró.

1. **Minero** (una vez cada 20 h, dentro de la Action `lab`): reglas de 1 a 3 condiciones (`vwap`, `ema`,
   `e200`, `htf`, `pd`, `on`, `ib`, `va`, `asia`, `ldn`, `do`, `dpos`, `chop`, `stretch`, `regime`, `smt`,
   `ibBrk`, `sess`, `mom`, `bar`, `newx`, y de los otros indicadores: `klReg` / `klAlign` (TDL KL), `klEv`
   (sweep, reject, fail, accUp / accDn, retest de TDL KL en las últimas 3 velas), `cisd`, `fvg` (toque de FVG /
   iFVG o iFVG nuevo), `rev` (señal de TDL REV), `po3` / `po3Dir` (TDL PO3 4H), `zn` / `znPlan` (TDL ZN, últimas
   6 velas), `cx*` (contexto del último plan de Trader OS: `cxConv`, `cxNews`, `cxConflict`, `cxWhip`,
   `cxThesis`, `cxVerdict`, desde su `generatedAt`), `plan` (sesgo pre-NY, desde las 09:00 ET) `zona` (zona de Mi Mesa tocada) y `scalp` (señal de Scalp CC de 1 a 5 min: `retestL`, `ifvgS`...); `--literals` las
   lista. Solo cuenta lo que ya se sabía al cierre de la vela de la señal; para combinar se usan las 60
   condiciones sueltas más fuertes) × largo / corto × salida `1R` / `2R` /
   `t12` (stop 1 ATR5, máx. 12 velas). Por símbolo y en grupo (`IDX` = NQ+ES+YM, `CRYPTO` = ETH+BTC).
   Entrada al cierre de la vela donde la regla se vuelve cierta, enfriamiento de 6 velas.
   El minero corre cada vez que entra un día nuevo de data. **Arranque**: mientras un grupo tiene de 2 a 7
   días, registra hasta 4 reglas por corrida con un filtro más suave (`tier: temprano`: n ≥ 20, E[R] ≥ 0.1,
   lb > 0, ventaja sobre el control); el juez es el mismo. `exploracion` lista las 20 mejores por `tEdge`
   aunque no pasen el filtro (solo para mirar). Las condiciones `=none` no se minan.
2. **Registro** (`state/discovery.json`): lo que pasa el filtro (n ≥ 40, ≥ 8 días, E[R] ≥ 0.05, lb > 0,
   ventaja sobre el control con p ≤ 0.01) se congela con `registeredAt`. Si una versión con menos
   condiciones también pasa, entra esa; si comparte 2 condiciones o la mitad de las señales con una
   abierta, no entra. Máx. 8 nuevas por corrida y 60 abiertas.
3. **Juez** (cada corrida): solo cuentan señales **posteriores** al registro. `edge` = ≥ 30 operaciones,
   ≥ 10 días, lb > 0, ventaja sobre el control y q de Benjamini-Hochberg ≤ 0.10 entre todas las juzgadas.
   `muerta` = a los 10 días E[R] ≤ 0 o sin ventaja, o 30 días sin confirmarse.
4. **Agente** (tarea programada de Claude, días hábiles después del cierre): lee `live/discovery.json`,
   propone reglas con sentido de mercado y retira redundantes:
   ```
   python3 lab/discovery.py --propose '{"scope":"NQ","dir":"long","exit":"2R","conds":["vwap=above","sess=nyam"],"why":"..."}'
   python3 lab/discovery.py --retire D-xxxxxxxxxx --why "..."
   ```

**Stops.** En la búsqueda todas las reglas usan el mismo stop, 1 ATR5 desde la entrada, para que se puedan
comparar entre sí y no multiplicar las pruebas. Cada regla guarda su `maeWin` (p50 / p75 / p90 de lo que
fueron en contra las ganadoras, en R de ese stop) y su `mfe` (lo que dieron a favor). **Etapa 2**: cuando una
regla llega a `edge`, `stops` la mide solo con data forward con `0.5atr`, `1atr`, `1.5atr`, `swing3` / `swing5`
(extremo de las últimas 3 / 5 velas + 0.1 ATR5) y `nivel` (el nivel de la regla más cercano del lado que
protege, p. ej. VWAP o PDL, + 0.1 ATR5); los estructurales solo valen entre 0.2 y 3 ATR5 (`skipped` cuenta
las señales donde no aplica). `pick` = la de mejor lb con n ≥ 30. Si el pick cambia de una semana a otra, se
queda el de la búsqueda.

El **control** es entrar en cualquier vela de la misma sesión, símbolo, dirección y salida; la prueba es sobre
`R − control` (`tEdge`, `p`), no sobre el R crudo, para no premiar una semana que solo subió. Error típico
agrupado por día. `live/discovery.json`: `edge`, `candidatos` (con `inSample` y `forward`), `cambios7d`,
`newThisRun`, `topInSample` (lo mejor de la búsqueda, registrado o no) y `waiting.listos` (qué símbolos ya
tienen los 8 días para buscar). El minero prueba miles de reglas: lo que salga in-sample es solo una
hipótesis; vale lo que diga `forward`.

## Registro del Lab

Las 2 mejores variantes y las 2 mejores combinaciones de cada familia (n ≥ minN / comboMinN, lb > 0, ventaja
sobre el control) se congelan en `state/lab-registry.json` y solo cuentan sus operaciones **posteriores** al
registro, con el mismo juez que el buscador (n ≥ 30, ≥ 10 días, lb > 0, ventaja, BH q ≤ 0.10; muerta a los 10
días sin ventaja o a los 30 sin confirmarse). Una entrada abierta por variante. Resumen en `live/lab.json` →
`registry` (y en `live/discovery.json` → `labRegistry`).

## Estadísticas de mercado (`marketstats.py`)

Siete estadísticas registradas el 2026-12-15 después del estudio de niveles, FVG, escenarios y confluencias.
No son operaciones: son frecuencias, cada una frente a su control, con las velas del TDL Feed y los eventos de
tus indicadores. Corre dentro de la Action `lab` después de `shadow.py`; si falla, el resto del Lab se publica igual.

| id | Qué mide | Control | Se espera |
|---|---|---|---|
| `MS-extremo-apertura` | máximo o mínimo de NY (09:30-16:00 ET) en los primeros 30 min | otra ventana de 30 min del mismo día, al azar | real > control |
| `MS-gap-chico` | apertura a menos de 0.15 ATR diario de `pdc` que vuelve a `pdc` el mismo día | la misma distancia del otro lado | real > control |
| `MS-fvg-1h-ancho` | FVG de 1h de al menos 1 ATR5: en el primer toque se aleja el ancho (o 1 ATR5) antes de cerrar al otro lado | hueco espejo del mismo ancho | real > control |
| `MS-ruptura-tarde` | primer toque de `ibl`, `loL` o `do` entre 12:00 y 15:30 ET que sigue 1 ATR5 en la dirección de llegada | nivel espejo alrededor de la apertura de las 12:00 ET | real > control |
| `MS-senales` | cada señal con dirección de TDL KL, REV, ZN, 4H y PO3, entrada en la vela siguiente, 1 ATR5 a favor antes que en contra | la misma prueba desde otra vela del mismo día | real > control |
| `MS-mecha-racimo` | primer cruce que deja solo mecha (5m y 15m) con 2+ niveles a menos de 0.5 ATR5 o pegado a VAH / POC / VAL: el rebote gana | nivel espejo con la misma condición | real < control |
| `MS-vuelve-nypm` | primer cruce desde las 12:00 ET: vela de 15m cierra al otro lado y la siguiente vuelve; sigue hacia el regreso | nivel espejo alrededor de la apertura de las 12:00 ET | real > control |

Niveles: campos del Feed (`do`, `tdo`, `pdh`, `pdl`, `pdc`, `onh`, `onl`, `asH`, `asL`, `loH`, `loL` desde las
09:30 ET; `ibh`, `ibl` desde las 10:30 ET), con el valor que trae la vela de inicio. "Gana" = 1 ATR5 a favor antes
que 1 ATR5 en contra en 24 velas (2 h); si las dos cosas pasan en la misma vela, cuenta en contra. ATR5 = rango
medio de las 14 velas previas.

**Juez:** `antes` = días hasta el de registro (inclusive), solo de referencia; `despues` = días posteriores.
`se_sostiene` con n ≥ 30 real y control, ≥ 10 días y z ≥ 1.64 en la dirección esperada; `no_se_sostiene` si
z ≤ -1 desde los 10 días o si a los 30 días no llegó; si no, `midiendo`. El z no agrupa por día, así que es
optimista: tómalo como guía. `MS-senales` trae además la tabla por señal (`signals`) y destaca el cruce del weekly
open de TDL KL (`highlight`). Salida: `live/lab.json` → `marketStats` y `state/marketstats.json` (historia de cada
cambio de estado).

**¿Hace falta 1m?** Las reglas del buscador guardan `ambPct` (% de operaciones con stop y target en la misma
vela de 5m, contadas como stop) y `need1m` (≥ 15 %); el Lab ya da `ambPct` / `expROpt` por variante. Solo si
una regla con edge marca `need1m` vale la pena traer velas de 1m.

## Sombra, avisos, tamaño y tus trades (`shadow.py`)

Lo corre la Action `signals` cada vez que el bus sube velas (~15 min) y la Action `lab` cada hora.
- **Sombra** (`state/shadow.json`): cada regla `edge` que se cumple en una vela nueva abre una operación en
  papel (entrada al cierre de la vela, stop `stops.pick` o 1 ATR5, salida de la regla) y se resuelve sola.
- **Avisos** (`live/alerts.json`): uno al abrir y otro al cerrar. `tos-health` (tradedadlog, cada 15 min)
  los manda como push una sola vez, junto con el aviso de **TDL Feed caído** (≥ 35 min sin velas con el
  mercado abierto) y el de "volvió". `lagMin` = demora del aviso frente al cierre de la vela.
- **Tamaño**: `riskPerTrade` del Coach × 0.5 mientras la regla tenga < 60 operaciones forward o lb < 0.1
  (× 1 después), con tope `dayStop / maxLossStreak` y lo que queda del día; unidades = riesgo / distancia
  al stop. Coach en LOCKOUT o día sin presupuesto: 0.
- **Tus trades** (`state/my-trades.jsonl`): los trades del día del Coach se acumulan y se cruzan con el
  registro (±2 velas, misma dirección): `myTrades` en `live/discovery.json` da n, R y $ con regla edge, en
  prueba o fuera de toda regla.

## Indicadores (`pine/`, gráfico de 5m)

Visual y alertas en vivo de cada estrategia. Alerta "Cualquier llamada a la función alert()" →
`https://tradedadlog.com/api/tos-ingest?key=<TOS_INGEST_SECRET>`.

- `lab_orb.pine`: 3 ventanas a la vez (5/15/30), dibuja la elegida; BREAK_n, FAILED_n, SUMMARY.
- `lab_ib.pine`: IB con niveles 25/50/75 y extensiones; IB_SET, BREAK_H/L, SUMMARY.
- `lab_sweep.pine`: Asia/Londres; SWEEP, SUMMARY.

## Correr a mano

```
python3 lab/stats.py --dry
```
