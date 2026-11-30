#!/usr/bin/env python3
"""Operaciones en sombra, avisos, tamaño de posición y cruce con tus trades.

Lo corre la Action `signals` cada vez que el bus sube velas (cada ~15 min) y la Action `lab`
cada hora. Usa el registro del buscador (state/discovery.json).

  SOMBRA   cada regla con status `edge` que se cumple en una vela nueva abre una operación en
           sombra (papel) con la entrada al cierre de esa vela, el stop sugerido por la etapa 2
           (`stops.pick`, si no 1 ATR5) y la salida de la regla. Se resuelve sola con las velas que
           van llegando (stop, target o 12 velas). state/shadow.json guarda abiertas y cerradas.
  AVISOS   live/alerts.json: un aviso al abrir y otro al cerrar cada operación en sombra. La
           función tos-health de tradedadlog (cada 15 min) los manda como push al teléfono una
           sola vez. `lagMin` dice cuánto tarde llegó el aviso respecto al cierre de la vela.
  TAMAÑO   riesgo en $ = riskPerTrade del Coach (live/trader.json) x factor de la regla
           (0.5 mientras la regla tenga < 60 operaciones forward o lb < 0.1; 1.0 después), con tope
           dayStop / maxLossStreak. Unidades = riesgo / distancia al stop (perps de MFP: 1 $ por punto
           y unidad). Si el Coach está en LOCKOUT o se acabó el presupuesto del día: tamaño 0.
  TRADES   tus operaciones del día (live/trader.json, todayTrades) se acumulan en
           state/my-trades.jsonl y se cruzan con el registro: ¿la entrada coincidía con una regla
           edge, con una en prueba o con ninguna? live/discovery.json -> `myTrades` (n, R por grupo).

Uso: python3 lab/shadow.py [--dry]
"""
import datetime as dt
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import discovery as D  # noqa: E402
import stats as labstats  # noqa: E402

ROOT = labstats.ROOT
SHADOW = os.path.join(ROOT, "state", "shadow.json")
ALERTS = os.path.join(ROOT, "live", "alerts.json")
MYTRADES = os.path.join(ROOT, "state", "my-trades.jsonl")
TRADER = os.path.join(ROOT, "live", "trader.json")
MATCH_BARS = 2  # una entrada tuya "coincide" con una señal si está a <= 2 velas y en la misma dirección


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def resolve(bars, i, direction, exit_, risk, cost_px):
    """Como D.simulate pero None si todavía no se resolvió (faltan velas)."""
    if i + 1 >= len(bars):
        return None
    e = bars[i]["c"]
    s = 1 if direction == "long" else -1
    tgt = None if exit_ == "t12" else e + s * risk * (1 if exit_ == "1R" else 2)
    cost_r = cost_px / risk
    mae = mfe = 0.0
    last, n = e, 0
    for j in range(i + 1, len(bars)):
        b = bars[j]
        if b["t"] - bars[j - 1]["t"] != D.BAR:
            return {"r": s * (last - e) / risk - cost_r, "how": "hueco", "t": bars[j - 1]["t"], "mae": mae, "mfe": mfe}
        n += 1
        adv = (e - b["l"]) / risk if s > 0 else (b["h"] - e) / risk
        fav = (b["h"] - e) / risk if s > 0 else (e - b["l"]) / risk
        mae, mfe = max(mae, adv), max(mfe, fav)
        if adv >= 1:
            return {"r": -1.0 - cost_r, "how": "stop", "t": b["t"], "mae": 1.0, "mfe": mfe}
        if tgt is not None and ((b["h"] >= tgt) if s > 0 else (b["l"] <= tgt)):
            return {"r": (1.0 if exit_ == "1R" else 2.0) - cost_r, "how": "target", "t": b["t"], "mae": mae, "mfe": mfe}
        last = b["c"]
        if n >= D.HOLD:
            return {"r": s * (last - e) / risk - cost_r, "how": "tiempo", "t": b["t"], "mae": mae, "mfe": mfe}
    return None


def sizing(entry, fwd, trader, risk_px):
    """Tamaño sugerido. Devuelve {riskUsd, units, why}."""
    sb = (trader or {}).get("sessionBudget") or {}
    base = labstats.num(sb.get("riskPerTrade")) or 50.0
    day_stop = labstats.num(sb.get("dayStop"))
    streak = max(3, int(labstats.num(sb.get("maxLossStreak")) or 3))
    state = str((trader or {}).get("state") or "")
    if state.upper() == "LOCKOUT":
        return {"riskUsd": 0, "units": 0, "why": "Coach en LOCKOUT: hoy no se opera"}
    pnl = labstats.num(sb.get("pnl")) or 0.0
    if day_stop and pnl <= -day_stop:
        return {"riskUsd": 0, "units": 0, "why": "se acabó el presupuesto del día"}
    n, lb = (fwd or {}).get("n") or 0, (fwd or {}).get("lb") or 0
    f = 1.0 if n >= 60 and lb >= 0.1 else 0.5
    risk = base * f
    if day_stop:
        risk = min(risk, day_stop / streak, day_stop + pnl)   # ni más que lo que queda del día
    units = risk / risk_px if risk_px > 0 else 0
    units = math.floor(units * 1000) / 1000
    why = f"{'mitad' if f < 1 else 'completo'} de {base:g} $ por operación" + (
        " (regla con < 60 operaciones forward o lb < 0.1)" if f < 1 else "")
    return {"riskUsd": round(risk, 2), "units": units, "why": why}


def fmt(x, sym):
    return f"{x:,.2f}" if abs(x) < 1000 else f"{x:,.1f}"


def run(dry=False):
    cfg = labstats.load_cfg()
    U = D.Universe(cfg)
    ledger = D.load_ledger()
    sh = load(SHADOW, {"_doc": "Operaciones en sombra de las reglas edge (lab/shadow.py).",
                       "checkpoint": {}, "open": [], "closed": []})
    al = load(ALERTS, {"_writer": "lab-shadow", "alerts": []})
    trader = load(TRADER, {})
    now = dt.datetime.now(dt.timezone.utc)
    new_alerts = []

    def alert(kind, title, body, sym, ref):
        new_alerts.append({"id": f"{kind}|{ref}", "kind": kind, "at": now.isoformat(timespec="seconds"),
                           "sym": sym, "title": title, "body": body})

    # 1. abrir: reglas edge que se cumplen en velas posteriores al checkpoint
    edge = [e for e in ledger["entries"] if e["status"] == "edge"]
    open_ids = {o["id"] for o in sh["open"]} | {c["id"] for c in sh["closed"][-500:]}
    for e in edge:
        rule = e["rule"]
        kind = (e.get("stops") or {}).get("pick") or "1atr"
        for sym, idx in U.signals(rule["scope"], rule["conds"]).items():
            bars = U.bars[sym]
            cp = sh["checkpoint"].get(sym, bars[-1]["t"] - 3600)   # primera vez: solo la última hora
            for i in idx:
                t = bars[i]["t"]
                if t <= cp or t <= e["registeredAt"]:
                    continue
                oid = f"{e['id']}|{sym}|{t}"
                if oid in open_ids:
                    continue
                risk = D.stop_risk(bars, i, rule["dir"], kind, rule["conds"]) or D.stop_risk(bars, i, rule["dir"], "1atr", [])
                if not risk:
                    continue
                s = 1 if rule["dir"] == "long" else -1
                entry = bars[i]["c"]
                stop = entry - s * risk
                tgt = None if rule["exit"] == "t12" else entry + s * risk * (1 if rule["exit"] == "1R" else 2)
                size = sizing(entry, e.get("forward"), trader, risk)
                lag = round((now.timestamp() - (t + D.BAR)) / 60)
                o = {"id": oid, "rule": e["id"], "regla": D.describe(rule), "sym": sym, "dir": rule["dir"],
                     "exit": rule["exit"], "stopKind": kind, "t": t, "entry": entry, "stop": stop, "target": tgt,
                     "risk": risk, "size": size, "lagMin": lag}
                sh["open"].append(o)
                open_ids.add(oid)
                side = "COMPRA" if s > 0 else "VENTA"
                body = (f"Entrada {fmt(entry, sym)} · stop {fmt(stop, sym)}" +
                        (f" · objetivo {fmt(tgt, sym)}" if tgt else " · salida a las 12 velas") +
                        f" · {size['units']:g} u ({size['riskUsd']:g} $). {size['why']}. Señal de hace {lag} min.")
                alert("abre", f"{sym}: {side} · regla con edge", f"{D.describe(rule)}. {body}", sym, oid)
    for sym, bars in U.bars.items():
        sh["checkpoint"][sym] = bars[-1]["t"]

    # 2. resolver las abiertas
    still = []
    for o in sh["open"]:
        bars = U.bars.get(o["sym"]) or []
        ix = {b["t"]: k for k, b in enumerate(bars)}
        i = ix.get(o["t"])
        res = resolve(bars, i, o["dir"], o["exit"], o["risk"], U.cost.get(o["sym"], 0)) if i is not None else None
        if res is None:
            if i is None and now.timestamp() - o["t"] > 2 * 86400:
                res = {"r": 0.0, "how": "sin velas", "t": o["t"], "mae": 0, "mfe": 0}
            else:
                still.append(o)
                continue
        o.update(result={k: (round(v, 3) if isinstance(v, float) else v) for k, v in res.items()})
        sh["closed"].append(o)
        usd = round(res["r"] * o["size"]["riskUsd"], 2)
        alert("cierra", f"{o['sym']}: sombra cerrada {res['r']:+.2f}R ({res['how']})",
              f"{o['regla']}. {usd:+g} $ con el tamaño sugerido. Fue {res['mfe']:.2f}R a favor y {res['mae']:.2f}R en contra.",
              o["sym"], o["id"])
    sh["open"] = still
    sh["closed"] = sh["closed"][-2000:]

    # resumen de la sombra por regla
    by = {}
    for c in sh["closed"]:
        b = by.setdefault(c["rule"], {"regla": c["regla"], "n": 0, "R": 0.0, "usd": 0.0, "wins": 0, "lagMin": []})
        b["n"] += 1
        b["R"] += c["result"]["r"]
        b["usd"] += c["result"]["r"] * c["size"]["riskUsd"]
        b["wins"] += c["result"]["r"] > 0
        b["lagMin"].append(c.get("lagMin") or 0)
    sh["summary"] = {k: {"regla": v["regla"], "n": v["n"], "expR": round(v["R"] / v["n"], 3),
                         "win": round(100 * v["wins"] / v["n"], 1), "usd": round(v["usd"], 2),
                         "lagMinP50": sorted(v["lagMin"])[len(v["lagMin"]) // 2]} for k, v in by.items()}

    # 3. tus trades: acumular y cruzar con el registro
    mine = []
    try:
        with open(MYTRADES, encoding="utf-8") as f:
            mine = [json.loads(x) for x in f if x.strip()]
    except OSError:
        pass
    seen = {(m.get("acct"), m.get("openedAt")) for m in mine}
    for tr in trader.get("todayTrades") or []:
        if tr.get("closedAt") and (tr.get("acct"), tr.get("openedAt")) not in seen:
            mine.append({k: tr.get(k) for k in ("acct", "name", "sym", "side", "size", "entry", "exit", "pnl", "r",
                                                "openedAt", "closedAt", "distZone")})
            seen.add((tr.get("acct"), tr.get("openedAt")))
    groups = {"edge": [], "en prueba": [], "ninguna": []}
    active = [e for e in ledger["entries"] if e["status"] in ("edge", "candidato")]
    sig_cache = {}
    for m in mine:
        sym = labstats.norm_sym(m.get("sym"), cfg)
        bars = U.bars.get(sym)
        t = int((m.get("openedAt") or 0) / 1000)
        if not bars or not t or t < bars[0]["t"]:
            continue
        d = "long" if str(m.get("side")).lower().startswith(("l", "b")) else "short"
        k = max(0, min(len(bars) - 1, next((j for j, b in enumerate(bars) if b["t"] > t), len(bars)) - 1))
        hit = None
        for e in active:
            if e["rule"]["dir"] != d or sym not in U.syms(e["rule"]["scope"]):
                continue
            ck = (e["id"], sym)
            if ck not in sig_cache:
                sig_cache[ck] = U.signals(e["rule"]["scope"], e["rule"]["conds"]).get(sym, [])
            if any(0 <= k - i <= MATCH_BARS for i in sig_cache[ck]):
                if e["status"] == "edge":
                    hit = ("edge", e["id"])
                    break
                hit = hit or ("en prueba", e["id"])
        g = hit[0] if hit else "ninguna"
        m["match"] = hit[1] if hit else None
        groups[g].append(m)
    my_summary = {g: {"n": len(v), "R": round(sum(labstats.num(x.get("r")) or 0 for x in v), 2),
                      "pnl": round(sum(labstats.num(x.get("pnl")) or 0 for x in v), 2)} for g, v in groups.items()}

    al["alerts"] = (al.get("alerts") or []) + new_alerts
    al["alerts"] = [a for a in al["alerts"]
                    if now - dt.datetime.fromisoformat(a["at"]) < dt.timedelta(days=2)][-100:]
    al["asOf"] = now.isoformat(timespec="seconds")
    if dry:
        print(json.dumps({"new": new_alerts, "open": len(sh["open"]), "myTrades": my_summary}, indent=1, ensure_ascii=False))
        return
    D.save(SHADOW, sh)
    D.save(ALERTS, al)
    with open(MYTRADES, "w", encoding="utf-8") as f:
        for m in mine:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    rep = load(D.REPORT, None)
    if rep is not None:
        rep["shadow"] = {"open": sh["open"], "summary": sh["summary"], "recent": sh["closed"][-20:]}
        rep["myTrades"] = my_summary
        D.save(D.REPORT, rep)
    print(f"shadow: {len(new_alerts)} avisos, {len(sh['open'])} abiertas, {len(sh['closed'])} cerradas · "
          f"tus trades {my_summary}")


if __name__ == "__main__":
    run("--dry" in sys.argv)
