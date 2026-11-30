# Revision semanal cripto · semana que cierra el 2026-11-30 (lunes UTC, apertura de la semana que entra)

Primera semana con los 7 dias completos en `grades/crypto/` desde que arranco esta corrida en el
bus unificado (23 a 29 de noviembre, lunes a domingo UTC).

## Marcador

- Zonas (tocadas-ganadoras, worked/tocadas): ETH 4/10 (40%), BTC 3/9 (33%). Combinado 7/19 (37%).
- Sesgo de sesion (bias, llamadas resueltas): ETH 2/7 (29%), BTC 3/10 (30%). Combinado 5/17 (29%).
- Close contra ny: el sesgo del **close** acerto 4/7 (57%) y el de la **ny** solo 1/10 (10%);
  las zonas estuvieron mas parejas, close 5/13 (38%) contra ny 2/6 (33%). Diferencia grande en
  sesgo, muestra todavia corta (n=7 y n=10): ver propuesta abajo.

## Fin de semana contra entre semana

Zonas tocadas-ganadoras: entre semana (23 a 27 nov) 5/13 (38%), fin de semana (28 y 29 nov) 2/6
(33%). Casi igual, sin lectura clara todavia (n chico en los dos lados).

## Donde fallo

`sweep_pdh` fallo 0/4 esta semana (23 nov, barrida del techo de ayer en las dos monedas, ninguna
cerro con reclamo). El resto de la semana fue casi todo `bounce_val` (reversion en VAL/bolsillo
dorado): 5/12 tocadas-ganadoras (42%), mejor que el combinado general. `poc_reversion` (BTC, 27 y
28 nov) 1/2 (50%), muestra minima. El sesgo de sesion en la corrida `ny` (10%) es el peor numero
de la semana con la muestra mas grande (n=10); el `close` sigue siendo mucho mas confiable para el
sesgo (57%, n=7).

## Contexto fuera del grafico

Miedo extremo todo el lunes a domingo (11 a 13, sin salir nunca de esa banda); DVOL macro estable
65 a 70. Dos hackeos/liquidacion marcaron los primeros dos dias (23 y 24 nov: hackeos de puentes
menores y una cascada de liquidaciones de ~$500M, esta ultima ajena a cripto, contagio desde
acciones por el regreso de Jensen Huang a Nvidia) y despues nada fresco el resto de la semana. El
hueco del CME de ETH del viernes 21 nov (7.28% abajo del spot) actuo de iman real al abrir la
semana (23 nov) y para el viernes 27 ya habia bajado a -0.61%, fuera de corte. Fondeo neutral casi
toda la semana en las dos monedas (sin shorts-crowded ni longs-crowded medibles); cuentas largas
de ETH y BTC terminaron la semana sobre el corte de 3 a 1 las dos, mas cargadas que al abrir.

## Semana que entra

Evento USD de alto impacto: Non-Farm Payrolls, tasa de desempleo y salario promedio por hora el
viernes 4 de diciembre 13:30 UTC (07:30 CT). Sin FOMC, CPI ni PCE de EE.UU. en la ventana. Sin
earnings de megacaps listados en `news.json` para esta semana.

## Propuestas de método

1. El sesgo de sesion del `crypto-close` (57% de acierto, n=7) sigue claramente mejor que el de la
   `crypto-ny` (10%, n=10) esta semana, como ya se insinuaba en semanas previas con menos datos.
   Hipotesis a seguir midiendo (no aplicar todavia, n sigue chico en los dos lados): el sesgo de
   session de la `ny` podria necesitar mas peso al dato de la noche/Asia y menos al del cierre
   anterior antes de llamarlo.
2. `sweep_pdh` sigue en 0 esta semana (0/4) y en semanas previas tampoco paso de 1 tocada-ganadora
   (ver notas de `state/crypto-state.json`): el método ya lo tapa en B y nunca GO (regla 8e), este
   resultado solo confirma que la regla sigue bien puesta, no hace falta cambiar nada.
3. Sin propuesta sobre fin de semana contra entre semana: la diferencia (38% contra 33%) es menor
   que el ruido esperado con n=13 y n=6.
