# Review semanal - 2026-W48 (23-29 nov)

## Marcador de disciplina

**0 de 7 días limpios (0%).** Los siete días de la semana cerraron con veredicto ROTO en
la review diaria: lunes 23, martes 24, miércoles 25, jueves 26, viernes 27, sábado 28 y
domingo 29. No hubo un solo día de proceso limpio, verde o rojo.

- Violaciones por regla (suma de la semana, a partir de lo marcado día a día; lunes 23
  queda parcialmente incompleto porque ese día `live/trader.json` no registró trades pese
  a 50 nudges del coach en vivo, así que el total real es "al menos" este número):
  - **R1 (revancha / reentrada sin pausa): al menos 76 casos** repartidos en los 7 días,
    sin excepción.
  - **DAY_STOP_HIT / cuentas perdidas al tocar el stop del día: al menos 9 cuentas** caídas
    en la semana (3 el martes, 1 el miércoles, 1 el jueves, 2 el domingo, más las que se
    perdieron el lunes y viernes sin conteo exacto).
  - **NO_STOP: al menos 8 entradas** sin stop colocado (confirmado lunes, sábado y domingo;
    otros días lo mencionan sin número exacto, brecha de dato).
  - **Tope de 5 trades/día superado 4 de 7 días** (martes 25, miércoles 17, jueves 25,
    viernes 19 operaciones).
- **maxLossStreak** más alto de la semana: 10 (jueves 26).
- **pnlR con dato confiable: al menos -213R** (martes -83.23R, miércoles +52.15R, jueves
  -36.51R, viernes -33.08R, sábado +2.03R, domingo -114.51R). Lunes queda fuera de esta
  suma por la brecha de dato de ese día (al menos -$1,280 adicionales en pérdidas sueltas).

## Patrón recurrente

El mismo patrón, todos los días, con una variante que se repitió y empeoró: al perder una
cuenta o tocar el stop del día, **en vez de parar, saltar a otra cuenta (y a veces a otro
símbolo, NQ a ETH) para seguir persiguiendo la misma pérdida**. Esto apareció martes,
miércoles, jueves y viernes de forma explícita, y el domingo se repitió con tres cuentas
operando ETH en paralelo. El acuerdo de "cerrar la plataforma el resto del día" se escribió
y se rompió cinco días seguidos, la mayoría dentro de la primera hora de haberlo firmado.

## ¿Mejora o empeora?

**Empeora, y con el dato en contra, no por sensación.** La semana previa (2026-W47) tuvo
50% de días limpios (aunque con solo 2 días de muestra) y -208.97R. Esta semana: 0% de días
limpios sobre 7 días completos de muestra, y un mínimo de -213R solo contando los días con
dato completo. El leak de revancha post-SL pasa de "=" (2 incidentes registrados la semana
pasada) a una tendencia clara de alza: ocurrió literalmente todos los días, varias veces
por día. El acuerdo de la semana pasada (pausa dura tras SL, ninguna entrada sin stop) no
se cumplió ni un solo día.

## Ajuste propuesto (1)

El acuerdo de "cerrar el resto del día" no funciona porque deja la puerta abierta a
"mañana sigo": se rompe en horas. Se sube de nivel: **perder una cuenta o tocar el stop del
día bloquea TODA la plataforma (todas las cuentas) por 24 horas corridas desde ese momento,
sin excepción y sin reabrir antes aunque sea otro símbolo o otra cuenta nueva.** Es el mismo
acuerdo de fondo, pero con un candado de tiempo real en vez de uno que termina a medianoche.

## Nota aparte, hoy

Hay una posición abierta sin stop en este momento (domingo, Elite 3% DLL 10K). Eso se
resuelve ya, antes de que empiece la semana que viene.
