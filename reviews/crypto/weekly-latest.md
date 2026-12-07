# Revision semanal cripto · semana que cierra el 2026-12-07 (lunes UTC, abre la semana que entra)

Semana del 2026-11-30 (lunes) al 2026-12-06 (domingo) UTC, 14 corridas posibles (12 reales: no
hubo `ny` el 2 ni el 5 de diciembre). Semana de dos caras: empezo tranquila (miedo 11-19, riesgo
BAJO/MEDIO) y termino con el peor tramo medido hasta ahora (-16% en 24h el 5 de diciembre) seguido
de un squeeze fuerte de vuelta (+7% en 24h al cierre del domingo).

## Marcador

- Zonas (tocadas-ganadoras, worked/tocadas): ETH 5/13 (38%), BTC 2/9 (22%). Combinado 7/22 (32%).
- Predicciones de texto (hit/resuelto): 15/28 (54%).
- Close contra ny: zonas `close` 6/19 (32%), `ny` 1/3 (33%, muestra minima). Sesgo de sesion
  (`biasSession`, llamadas resueltas LONG/SHORT): `close` 2/4 (50%), `ny` 7/7 (100%) pero de esas
  solo 4 fueron una llamada independiente de la `ny` (el `close` habia marcado NEUTRAL y la `ny`
  se la jugo): esas 4 acertaron las 4 (1 dic y 3 dic, ETH y BTC). Muestra muy chica en los dos
  lados para concluir nada todavia.

## Fin de semana contra entre semana

Zonas tocadas-ganadoras: entre semana (30 nov a 4 dic) 6/16 (38%), fin de semana (5 y 6 dic) 1/6
(17%). El fin de semana coincidio con el peor tramo de la caida (-16%), asi que el numero bajo
pinta mas por el tipo de semana que por ser fin de semana en si; muestra chica de cualquier forma.

## Donde fallo

`ib_fade` 0/2 esta semana (BTC, 30 nov y 4 dic, las dos del lado de reversion sobre el balance
inicial). El resto por tipo, todos con muestra chica (n<8, no mueve el metodo): `fade_vah` 2/5
(40%), `golden_zone` 1/3 (33%), `bounce_val` 1/3 (33%), `pullback_cont` 1/4 (25%),
`retest_break` 1/4 (25%), `liq_reclaim` 1/1 (unica, del sabado 6 dic). Nada
aqui con muestra suficiente para tocar el metodo; los acumulados reales siguen en
`state/crypto-state.json` (ETHUSDT 26/106=25%, BTCUSDT 20/91=22%).

## Contexto fuera del grafico

Semana de dos mitades: lunes a miercoles (30 nov a 2 dic) tranquila con miedo bajando de 11 a 12
y drivers menores (`regulation` dos dias, un `hack` chico el 2 dic); jueves a sabado (3 a 5 dic)
el driver `trump` y despues `fed` acompanaron el giro a baja que se volvio caida del 16% el 5 de
diciembre (miedo y fondeo dejaron de refrescarse ~78h justo en lo peor de la caida, un hueco de
datos real); domingo (6 dic) los datos volvieron y el rebote empezo con fondeo cargado de cortos.
El hueco del CME solo aplico el lunes de apertura (30 nov, -0.61%, ya casi cerrado) y volvio a
abrirse grande para la semana que entra (-6.8% al cierre de hoy).

## Semana que entra

FOMC miercoles 9 de diciembre (declaracion 13:00 CT / 19:00 UTC, conferencia 13:30 CT) y CPI
jueves 10 de diciembre (07:30 CT): los dos eventos USD de alto impacto de la semana. Sin earnings
de megacaps cripto-relevantes en `news.json` (Broadcom y Costco esta semana son de equities, no
tocan cripto directo). Aparte del calendario: el aviso de la Fundacion Ethereum sobre la
criptografia de los validadores (BN254) sigue abierto, vigilar si escala a algo mas que un aviso.

## Propuestas de metodo

1. La `crypto-ny` acerto sus 4 llamadas independientes de `biasSession` esta semana (cuando el
   `close` marco NEUTRAL y la `ny` se definio): 4/4. Es el primer dato a favor de la `ny` desde que
   se le quito el permiso de tocar `biasSession` el 6 de diciembre por su mal numero historico
   (10%, n=10). Hipotesis a seguir midiendo, sin aplicar todavia (n=4, muy chico): quizas el
   problema no era que la `ny` opinara, sino que sobreescribia un sesgo del `close` que ya era
   bueno; dejarla opinar solo cuando el `close` sale NEUTRAL podria ser diferente de dejarla
   cambiar un sesgo LONG/SHORT ya puesto.
2. `ib_fade` en BTC sigue sin funcionar (0/2 esta semana), pero la muestra sigue chica (revisar el
   acumulado real en `state/crypto-state.json` antes de tocar nada).
3. Sin mas propuestas: el resto de los cortes de esta semana tienen muestra corta (n<8).
