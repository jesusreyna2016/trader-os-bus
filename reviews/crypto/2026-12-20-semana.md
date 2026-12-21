# Revision semanal cripto · semana que cierra el 2026-12-21 (lunes UTC, abre la semana que entra)

Semana del 2026-12-14 (lunes) al 2026-12-20 (domingo) UTC, 14 corridas posibles. 11 reales:
close y ny completos el 14, 15, 16 y 17; el 18 corrieron las dos pero sin feed (`instruments:{}`,
apagon desde la tarde del 17); el 19 **el close nunca corrio** (no existe
`plans/crypto/2026-12-19-close.json`) y la ny salio tambien sin feed; el 20 el close salio sin
feed (mismo apagon, que seguia a las 00:18 UTC) y la ny si tuvo datos reales (el feed volvio entre
las 13:45 y 14:30 UTC de ese dia). En total, 2.5 dias (18, 19 y la manana del 20) con el feed
cripto muerto.

## Marcador

- Zonas (tocadas-decisivas, worked/decididas, cuenta solo close+ny con datos): ETH 3/6 (50%), BTC
  3/4 (75%). Combinado 6/10 (60%), muestra chica.
- Predicciones de texto (hit/resuelto, contadas por aparicion en close y ny): 14/36 (38.9%).
- Sesgo de sesion resuelto (bias LONG/SHORT vs el movimiento neto de la sesion, NEUTRAL no cuenta):
  ETH 2/7 (28.6%), BTC 6/9 (66.7%). Combinado 8/16 (50%).
- Close contra ny: zonas decididas `close` 4/8 (50%) vs `ny` 2/2 (100%, n muy chico, viene solo del
  20); sesgo `close` 4/7 (57.1%) vs `ny` 4/9 (44.4%). Sin ventaja clara de ningun lado con esta
  muestra.

## Fin de semana contra entre semana

Entre semana (14 al 17, con datos reales): zonas 5/9 (55.6%). Fin de semana (19 y 20): solo el 20-ny
tuvo datos, 1/1 (BTC worked 0.72R; ETH broken, no decidida); el 19 completo se perdio por el
apagon. Muestra demasiado chica para comparar con confianza esta semana.

## Donde fallo

Todos los tipos de la semana con n<8 (no mueve el metodo): `ib_fade` 1/1, `bounce_val` 1/2,
`retest_break` 1/1, `sweep_pdl` 2/3, `golden_zone` 1/2, `pullback_cont` 0/1, `liq_reclaim` 0/0 (2
rotas sin cerrar), `fade_val` 0/0 (1 rota, 1 sin tocar). Los acumulados reales siguen mandando y
siguen mal: `state/crypto-state.json` cierra la semana en ETHUSDT 30/123=24.4% y BTCUSDT
26/106=24.5%, los dos con muestra de sobra (n>=100) y muy por debajo del 40% asumido; todas las
zonas de demanda/reversion de la semana bajaron de A+ por score a B por este prior, no por el tipo
en si.

## Contexto fuera del grafico

Lunes y martes (14-15) siguieron la caida fuerte de la semana anterior (ETH/BTC -6% a -4% en 24h,
fondeo vuelto a shorts-crowded, miedo extremo 5-6/100). Miercoles y jueves (16-17) el ritmo bajo
(caidas de 1-3%), con PPI el 16 y Retail Sales el 17 (datos USD de impacto medio, sin romper el
patron). El 17 por la tarde empezo el apagon de feed que tapo el 18 y el 19 completos y la mañana
del 20: sin niveles frescos no hubo plan con zonas esos dias. El 20, ya con feed de vuelta, ETH y
BTC venian de un squeeze fuerte del fin de semana (+2.5% cada uno) que se revirtio parcialmente en
la ny (-1% a -2% desde el pico). Miedo extremo los 7 dias (5 a 14/100), sin moverse de la zona de
panico. Titulares menores de hackeo/regulacion toda la semana (ninguno de un exchange grande ni de
una funcion nuclear de ETH).

## Semana que entra

Sin FOMC, CPI ni NFP. Eventos de mas peso: Core PCE y el PIB final de EEUU el miercoles 23 de
diciembre (los dos de alto impacto), CB Consumer Confidence el martes 22 (impacto medio). Semana de
Navidad: liquidez mas baja de lo normal de miercoles en adelante. Sin earnings de megacaps
cripto-relevantes en `news.json`. El hueco de CME de ETH del viernes 18 (cierre $1,500) sigue sin
llenar del todo (+2.68% el lunes 21) y deja de aplicar como iman hasta el proximo viernes.

## Propuestas de metodo

Sin propuestas, muestra corta (n<8 en todos los tipos de zona de la semana). Dos puntos operativos a
seguir, no de metodo: (1) el 19 de diciembre se quedo sin `close` por completo (no corrio la
rutina, no es un problema de datos); (2) el apagon de feed/orb/regime/trendcl del 17 a la tarde al
20 a mediodia (~2.5 dias) es el segundo corte largo del mes (el primero fue el 7-8 de diciembre):
si se repite un tercero, vale la pena revisar si la fuente del feed cripto tiene un problema
recurrente, no solo mala suerte.
