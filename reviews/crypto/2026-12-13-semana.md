# Revision semanal cripto · semana que cierra el 2026-12-14 (lunes UTC, abre la semana que entra)

Semana del 2026-12-07 (lunes) al 2026-12-13 (domingo) UTC, 14 corridas posibles. Solo 8 reales:
close y ny completos el 8, 9 y 10; solo close el 7 y el 11 (sin ny ninguno de los dos); **el 12 y
el 13 de diciembre se quedaron sin plan por completo** (no existe `plans/crypto/2026-12-12-*.json`
ni `2026-12-13-*.json`, y `plans/crypto-latest.json` seguia marcando 2026-12-11 cuando corrio esta
rutina): la rutina no corrio esos dos dias (posible corte de cuota de la otra cuenta que comparte
este bus), y por regla dura no se califican ni se reconstruyen con datos posteriores.

## Marcador

- Zonas (tocadas-decisivas, worked/decididas): ETH 1/2 (50%), BTC 3/3 (100%). Combinado 4/5 (80%),
  muestra muy chica (n=5) tras una semana donde la mayoria de zonas quedo `untouched`/`broken`
  (12 de 17 zonas de la semana).
- Predicciones de texto (hit/resuelto, contadas por aparicion en close y ny): 16/32 (50%).
- Close contra ny: zonas decididas solo en `close` (4/5 worked, 80%); la `ny` no decidio ninguna
  esta semana (todo `untouched`/`broken`). Sesgo de sesion resuelto: `close` 4/7 (57%), `ny` 2/4
  (50%); muestra chica en los dos lados.

## Fin de semana contra entre semana

Sin dato de fin de semana esta semana: el 12 y el 13 de diciembre (sabado y domingo) se quedaron
sin plan publicado, cero corridas. Toda la muestra de la semana (4/5 zonas decididas, 80%) es de
entre semana (7 al 11 de diciembre).

## Donde fallo

Todos los tipos con muestra chica esta semana (n<8, no mueve el metodo): `fade_vah` 1/1 (BTC, 7
dic), `pullback_cont` 0/0 decididas (las 4 de la semana rompieron o quedaron sin tocar),
`bounce_val` 1/1 (ETH, 9 dic), `golden_zone` 1/1 (BTC, 9 dic), `sweep_pdl` 0/1 (ETH, 11 dic),
`liq_reclaim` 1/1 (BTC, 11 dic). Los acumulados reales siguen mandando y siguen mal:
`state/crypto-state.json` tiene ETHUSDT 27/114=23.7% y BTCUSDT 23/98=23.5%, los dos con muestra de
sobra (n≥8) y muy por debajo del 40%; por eso cada zona A+ por puntaje de esta semana bajo a B.

## Contexto fuera del grafico

Lunes a miercoles (7-10 dic) con el CPI caliente del miercoles 10 pegandole fuerte a las dos
monedas (sesgo LONG fallido en las dos corridas del jueves); el 7 y 8 de diciembre tuvieron un
apagon de feed/bars de ~16-17h que dejo la corrida del 8 close vacia. El 9 de diciembre dos
titulares de regulacion de fondo (DOL 401k, propuesta de la SEC) y el 11 fondeo volviendo a
neutral tras dias cargado de cortos, con un titular de liquidaciones (cascada de largos cerca de
10,000M en el trimestre) y uno de regulacion (CLARITY Act). El 12 y el 13 no hay datos: el bus
mismo no publico nada esos dos dias para esta lente.

## Semana que entra

Sin FOMC, CPI ni NFP esta semana: PPI el miercoles 16 de diciembre y Retail Sales el jueves 17,
los dos eventos USD de mas peso. Sin earnings de megacaps cripto-relevantes en `news.json`. El
hueco de CME del viernes 11 de diciembre (cierre 1,436 en ETH) sigue sin llenar y aplica otra vez
de viernes noche a lunes la semana que viene.

## Propuestas de metodo

Sin propuestas, muestra corta (n<8 en todos los tipos de zona de la semana). Unico punto a seguir:
el corte de dos dias completos sin plan (12 y 13 de diciembre) no es una hipotesis de metodo, es
un problema operativo (la rutina no corrio); si se repite, revisar si la otra cuenta que comparte
este bus sigue sin creditos.
