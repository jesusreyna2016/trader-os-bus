#!/usr/bin/env python3
"""Estadísticas de mercado del Lab de Trader OS.

Siete estadísticas registradas el 2026-12-15 tras el estudio de niveles, FVG, escenarios y confluencias.
Cada una se mide con las velas de 5m del TDL Feed (tvbars/) y los eventos de tus indicadores (events/),
siempre frente a un control, y separa lo que pasó antes del registro de lo que pasa después.
Solo cuenta lo posterior al registro para decidir si se sostiene. Ver lab/README.md, sección
"Estadísticas de mercado".

Salida: live/lab.json -> marketStats (resumen) y state/marketstats.json (registro con su historia).

    python3 lab/marketstats.py          # calcula y escribe
    python3 lab/marketstats.py --dry    # calcula e imprime, no escribe
"""
import datetime as dt
import glob
import json
import math
import os
import sys
import zlib
from collections import defaultdict
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stats import ROOT, load_cfg, load_tvbars, norm_sym, num  # noqa: E402

NY = ZoneInfo("America/New_York")
FUT = ["NQ", "ES", "YM", "GC", "CL"]
STATE = os.path.join(ROOT, "state", "marketstats.json")
LIVE = os.path.join(ROOT, "live", "lab.json")
REGISTERED = "2026-12-15T19:30+00:00"
RACE_BARS = 24          # 2 h de velas de 5m
MIN_N, MIN_DAYS, MAX_DAYS = 30, 10, 30
Z_OK = 1.64             # una cola, 95 %

# id, nombre, qué se espera del real frente al control (+1 más alto, -1 más bajo), cómo se mide
STATS = [
    ("MS-extremo-apertura", "Hora del extremo", +1,
     "El máximo o el mínimo de la sesión de NY (09:30-16:00 ET) se marca en los primeros 30 min. "
     "Control: el mismo día, una ventana de 30 min elegida al azar entre las otras 12."),
    ("MS-gap-chico", "Gap chico se llena", +1,
     "Apertura de NY a menos de 0.15 ATR diario del cierre previo (pdc del Feed): el precio vuelve a pdc el "
     "mismo día. Control: el precio llega a la misma distancia del otro lado de la apertura."),
    ("MS-fvg-1h-ancho", "FVG de 1h ancho", +1,
     "FVG de 1h de al menos 1 ATR5 de ancho, vigente 24 h. Primer toque: se aleja el ancho o 1 ATR5 "
     "(lo que sea mayor) antes de un cierre de 5m del otro lado. Control: hueco espejo del mismo ancho al otro "
     "lado del cierre que lo formó, en dirección contraria."),
    ("MS-ruptura-tarde", "Ruptura de la tarde", +1,
     "Primer toque del mínimo del IB, del mínimo de Londres o del DO después de las 12:00 ET (11:00 CT) y "
     "antes de las 15:30 ET: el precio sigue 1 ATR5 en la dirección de llegada antes de volver 1 ATR5. "
     "Control: el nivel espejado alrededor de la apertura de las 12:00 ET."),
    ("MS-senales", "Señales de tus indicadores", +1,
     "Cada señal con dirección de TDL KL, REV, ZN, 4H y PO3: entrada en la apertura de la vela siguiente, "
     "gana si va 1 ATR5 a favor antes que 1 ATR5 en contra. Control: la misma prueba en la misma dirección "
     "desde otra vela del mismo día. Destacada: el cruce del weekly open de TDL KL."),
    ("MS-mecha-racimo", "Mecha en racimo de niveles", -1,
     "Primer cruce de un nivel del Feed en velas de 5m y 15m que deja solo mecha (cierra del lado de "
     "llegada) cuando hay 2 o más niveles a menos de 0.5 ATR5, o el nivel está a menos de 0.5 ATR5 del "
     "VAH, POC o VAL previos: el rebote gana 1 ATR5 antes de perder 1 ATR5. Se espera que falle más que en "
     "el nivel espejo con la misma condición."),
    ("MS-vuelve-nypm", "Ruptura que vuelve en NY PM", +1,
     "Primer cruce de un nivel del Feed desde las 12:00 ET (11:00 CT): vela de 15m que cierra al otro lado "
     "y la siguiente cierra de vuelta: el precio sigue 1 ATR5 hacia el lado del regreso antes de ir 1 ATR5 en contra. "
     "Control: el nivel espejado alrededor de la apertura de las 12:00 ET."),
]

# niveles del Feed: campo -> desde qué hora ET vale (minutos)
LEVEL_FIELDS = {"do": 570, "tdo": 570, "pdh": 570, "pdl": 570, "pdc": 570, "onh": 570, "onl": 570,
                "asH": 570, "asL": 570, "loH": 570, "loL": 570, "ibh": 630, "ibl": 630}
PROFILE_FIELDS = ("vah", "poc", "val")


# ================================================================ utilidades

def et(t):
    return dt.datetime.fromtimestamp(t, NY)


def et_min(t):
    x = et(t)
    return x.hour * 60 + x.minute


def add_a5(bars):
    for i, b in enumerate(bars):
        prev = bars[max(0, i - 14):i]
        b["_a5"] = sum(x["h"] - x["l"] for x in prev) / len(prev) if len(prev) >= 5 else None


def race(bars, j, ep, dr, a5, n=RACE_BARS):
    """1 si va a5 a favor antes que a5 en contra (empate en la vela = en contra), 0 si no, None si nada."""
    for b in bars[j:j + n]:
        fav = (b["h"] - ep) if dr > 0 else (ep - b["l"])
        adv = (ep - b["l"]) if dr > 0 else (b["h"] - ep)
        if adv >= a5:
            return 0
        if fav >= a5:
            return 1
    return None


def pick(key, n):
    return zlib.crc32(key.encode()) % n


def rth_days(bars):
    """{fecha ET: [índices de 09:30 a 16:00]} solo días de semana."""
    out = defaultdict(list)
    for i, b in enumerate(bars):
        x = et(b["t"])
        m = x.hour * 60 + x.minute
        if x.weekday() < 5 and 570 <= m < 960:
            out[x.date()].append(i)
    return out


def candles(bars, ix, k):
    """Velas de k min alineadas al reloj ET dentro de la lista de índices ix (consecutivos)."""
    out, cur = [], None
    for i in ix:
        b = bars[i]
        key = et_min(b["t"]) // k
        if cur is None or cur["key"] != key:
            if cur:
                out.append(cur)
            cur = {"key": key, "i0": i, "i1": i, "o": b["o"], "h": b["h"], "l": b["l"], "c": b["c"]}
        else:
            cur["i1"] = i
            cur["h"] = max(cur["h"], b["h"])
            cur["l"] = min(cur["l"], b["l"])
            cur["c"] = b["c"]
    if cur:
        out.append(cur)
    need = k // 5
    return [c for c in out if c["i1"] - c["i0"] + 1 == need]


def rec(store, day, real, val):
    if val is not None:
        store["real" if real else "ctrl"].append((day, val))


def new_store():
    return {"real": [], "ctrl": []}


# ================================================================ las siete

def s_extremo(bars_by, out):
    for s in FUT:
        bars = bars_by.get(s, [])
        for day, ix in rth_days(bars).items():
            if len(ix) < 74:
                continue
            hi = max(ix, key=lambda i: bars[i]["h"])
            lo = min(ix, key=lambda i: bars[i]["l"])
            win = lambda i: (et_min(bars[i]["t"]) - 570) // 30
            rec(out, day, True, int(win(hi) == 0 or win(lo) == 0))
            w = 1 + pick(f"{s}{day}ext", 12)
            rec(out, day, False, int(win(hi) == w or win(lo) == w))


def s_gap(bars_by, out):
    for s in FUT:
        bars = bars_by.get(s, [])
        for day, ix in rth_days(bars).items():
            if len(ix) < 74 or et_min(bars[ix[0]]["t"]) != 570:
                continue
            b0 = bars[ix[0]]
            pdc, atrd, op = num(b0.get("pdc")), num(b0.get("atrD")), b0["o"]
            if not pdc or not atrd:
                continue
            gap = op - pdc
            if gap == 0 or abs(gap) >= 0.15 * atrd:
                continue
            mirror = op + gap
            rec(out, day, True, int(any(bars[i]["l"] <= pdc <= bars[i]["h"] for i in ix)))
            rec(out, day, False, int(any(bars[i]["l"] <= mirror <= bars[i]["h"] for i in ix)))


def s_fvg(bars_by, out):
    for s in FUT:
        bars = bars_by.get(s, [])
        n = len(bars)
        # velas de 1h alineadas a la hora ET, solo horas completas y consecutivas
        hours = []
        cur = None
        for i, b in enumerate(bars):
            key = b["t"] // 3600
            if cur is None or cur["key"] != key:
                if cur and cur["i1"] - cur["i0"] == 11:
                    hours.append(cur)
                cur = {"key": key, "i0": i, "i1": i, "h": b["h"], "l": b["l"], "c": b["c"]}
            else:
                cur["i1"] = i
                cur["h"] = max(cur["h"], b["h"])
                cur["l"] = min(cur["l"], b["l"])
                cur["c"] = b["c"]
        for k in range(2, len(hours)):
            a, m, c = hours[k - 2], hours[k - 1], hours[k]
            if not (a["key"] + 1 == m["key"] and m["key"] + 1 == c["key"]):
                continue
            if c["l"] > a["h"]:
                lo, hi, d = a["h"], c["l"], 1
            elif c["h"] < a["l"]:
                lo, hi, d = c["h"], a["l"], -1
            else:
                continue
            f0 = c["i1"] + 1
            if f0 >= n:
                continue
            a5 = bars[c["i1"]]["_a5"]
            w = hi - lo
            if not a5 or w < a5:
                continue
            day = et(bars[f0]["t"]).date()
            ref = c["c"]
            for real, (zlo, zhi, zd) in ((True, (lo, hi, d)), (False, (2 * ref - hi, 2 * ref - lo, -d))):
                rec(out, day, real, fvg_respect(bars, f0, zlo, zhi, zd, max(w, a5)))


def fvg_respect(bars, f0, lo, hi, d, move):
    near, far = (hi, lo) if d > 0 else (lo, hi)
    end = min(len(bars), f0 + 288)
    for x in range(f0, end):
        b = bars[x]
        if bars[x]["t"] - bars[x - 1]["t"] > 3 * 3600:
            return None  # hueco de datos: no se cuenta
        touched = (b["l"] <= near) if d > 0 else (b["h"] >= near)
        if not touched:
            continue
        for y in range(x, end):
            by = bars[y]
            if (by["c"] < far) if d > 0 else (by["c"] > far):
                return 0
            if (by["h"] >= near + move) if d > 0 else (by["l"] <= near - move):
                return 1
        return None
    return None


def first_touch_after(bars, ix, lvl, t_from_min, t_to_min):
    prev = None
    for i in ix:
        m = et_min(bars[i]["t"])
        b = bars[i]
        if m < t_from_min:
            prev = b["c"]
            continue
        if m >= t_to_min:
            return None
        if prev is not None and b["l"] <= lvl <= b["h"] and prev != lvl:
            return i, (1 if prev > lvl else -1)
        prev = b["c"]
    return None


def s_ruptura_tarde(bars_by, out):
    for s in FUT:
        bars = bars_by.get(s, [])
        for day, ix in rth_days(bars).items():
            if len(ix) < 74:
                continue
            i12 = next((i for i in ix if et_min(bars[i]["t"]) >= 720), None)
            if i12 is None:
                continue
            p0 = bars[i12]["o"]
            for f in ("ibl", "loL", "do"):
                lvl = num(bars[i12].get(f))
                if not lvl or lvl == p0:
                    continue
                for real, L in ((True, lvl), (False, 2 * p0 - lvl)):
                    hit = first_touch_after(bars, ix, L, 720, 930)
                    if not hit:
                        continue
                    i, side = hit
                    a5 = bars[i]["_a5"]
                    if a5 and i + 1 < len(bars):
                        # sigue en la dirección de llegada (-side), desde el cierre de la vela del toque
                        rec(out, day, real, race(bars, i + 1, bars[i]["c"], -side, a5))


DIRS_4H = {"SWEEP_H": -1, "SWEEP_L": 1, "REJECT_H": -1, "REJECT_L": 1, "ACCEPT_UP": 1, "ACCEPT_DOWN": -1}
DIRS_ZN = {"TOUCH_SUP": -1, "TOUCH_DEM": 1, "BREAK_SUP": 1, "BREAK_DEM": -1, "SWEEP_EQH": -1, "SWEEP_EQL": 1}
KL_GROUPS = ("PDH", "PDL", "DO", "NYO", "MNO", "ONH", "ONL", "PWH", "PWL", "WO", "PPOC", "PVAH", "PVAL", "PP")


def sgn(x):
    return 1 if x > 0 else (-1 if x < 0 else 0)


def signal_dir(e):
    src = str(e.get("src") or "").lower()
    ev = str(e.get("event") or "")
    kind = str(e.get("kind") or "")
    d = e.get("data") or {}
    if src == "tdl_kl":
        if ev in ("CISD_UP", "ALIGN_UP", "ACCEPT_UP"):
            return 1, f"KL {ev}"
        if ev in ("CISD_DOWN", "ALIGN_DOWN", "ACCEPT_DOWN"):
            return -1, f"KL {ev}"
        if ev in ("FVG_TOUCH", "IFVG_TOUCH", "GAP_TOUCH", "IFVG_NEW", "FVG_NEW", "GAP_NEW") and num(d.get("dir")):
            return sgn(num(d["dir"])), f"KL {kind} {ev}"
        if num(d.get("dist")) is not None:
            grp = kind if kind in KL_GROUPS else "pivotes"
            return sgn(num(d["dist"])), f"KL {ev} {grp}"
    elif src == "tdl_rev":
        sig = str(d.get("signal") or ev)
        if d.get("type") == "RESOLUTION" or ev in ("TARGET_HIT", "INVALIDATED", "EXPIRED"):
            return None
        if sig.endswith(("_UP", "_LONG")) or sig in ("LONG", "BUY"):
            return 1, f"REV {kind or d.get('type')}"
        if sig.endswith("SHORT") or sig == "SELL":
            return -1, f"REV {kind or d.get('type')}"
    elif src == "tdl_zn":
        if ev in DIRS_ZN:
            return DIRS_ZN[ev], f"ZN {ev}"
        if ev.endswith("_UP"):
            return 1, f"ZN {ev}"
        if ev.endswith("_DOWN"):
            return -1, f"ZN {ev}"
    elif src == "tdl_4h":
        if ev in DIRS_4H:
            return DIRS_4H[ev], f"4H {ev}"
        if ev.endswith("_UP"):
            return 1, f"4H {ev}"
        if ev.endswith("_DOWN"):
            return -1, f"4H {ev}"
    elif src == "tdl_po3" and ev == "PHASE_CHANGE":
        return (1 if str(d.get("dir")).lower() == "up" else -1), f"PO3 {d.get('phase')} {d.get('tf')}"
    return None


def s_senales(bars_by, cfg, out, by_signal):
    idx = {s: {b["t"]: i for i, b in enumerate(bars)} for s, bars in bars_by.items()}
    seen = set()
    for path in sorted(glob.glob(os.path.join(ROOT, "events", "*.jsonl"))):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                r = signal_dir(e)
                if not r or not r[0]:
                    continue
                dr, name = r
                sym = norm_sym(e.get("sym") or (e.get("data") or {}).get("ticker"), cfg)
                t = num(e.get("t"))
                if sym not in idx or not t:
                    continue
                t = int(t // 1000)
                t -= t % 300
                key = (sym, t, name, dr)
                if key in seen:
                    continue
                seen.add(key)
                bars = bars_by[sym]
                i = idx[sym].get(t)
                if i is None or i + 1 + RACE_BARS >= len(bars) or bars[i + 1]["t"] - bars[i]["t"] != 300:
                    continue
                a5 = bars[i + 1]["_a5"]
                if not a5:
                    continue
                day = et(bars[i]["t"]).date()
                rv = race(bars, i + 1, bars[i + 1]["o"], dr, a5)
                # control: otra vela del mismo día (misma fecha ET), misma dirección
                same = [k for k in range(max(0, i - 288), min(len(bars) - RACE_BARS - 1, i + 288))
                        if et(bars[k]["t"]).date() == day and abs(k - i) > 12]
                rc = None
                if same:
                    k = same[pick(f"{sym}{t}{name}", len(same))]
                    if bars[k]["_a5"]:
                        rc = race(bars, k + 1, bars[k + 1]["o"], dr, bars[k]["_a5"])
                scope = "FUT" if sym in FUT else "CRYPTO"
                for st in (out, by_signal[f"{name} | {scope}"]):
                    rec(st, day, True, rv)
                    rec(st, day, False, rc)


def level_events(bars_by, on_event, from_min=0, tfs=(5, 15)):
    """Primer cruce de cada nivel del Feed por día (09:30-16:00 ET, o desde from_min), en velas de 5m y 15m,
    real y espejo.
    on_event(day, real, tf, scenario, dr, ep_index, ep, a5, L, levels_now, profile_now, start_min)."""
    for s in FUT:
        bars = bars_by.get(s, [])
        for day, ix in rth_days(bars).items():
            if len(ix) < 74:
                continue
            for f, start in LEVEL_FIELDS.items():
                i_start = next((i for i in ix if et_min(bars[i]["t"]) >= start), None)
                if i_start is None:
                    continue
                lvl = num(bars[i_start].get(f))
                p0 = bars[i_start]["o"]
                if not lvl or lvl == p0:
                    continue
                p0_ix = next((i for i in ix if i >= i_start and et_min(bars[i]["t"]) >= from_min), None)
                if p0_ix is None:
                    continue
                if from_min:
                    p0 = bars[p0_ix]["o"]
                    if lvl == p0:
                        continue
                ixs = [i for i in ix if i >= p0_ix]
                others = {g: num(bars[i_start].get(g)) for g, st in LEVEL_FIELDS.items()
                          if g != f and st <= start and num(bars[i_start].get(g))}
                prof = [num(bars[i_start].get(g)) for g in PROFILE_FIELDS if num(bars[i_start].get(g))]
                for real, L in ((True, lvl), (False, 2 * p0 - lvl)):
                    for k in tfs:
                        cs = candles(bars, ixs, k)
                        prev_c = p0
                        for n, c in enumerate(cs):
                            if not (c["l"] <= L <= c["h"]) or prev_c == L:
                                prev_c = c["c"]
                                continue
                            side = 1 if prev_c > L else -1
                            if (c["c"] - L) * side >= 0:
                                sc, dr, jj, ep = "mecha", side, c["i1"], c["c"]
                            else:
                                if n + 1 >= len(cs):
                                    break
                                nx = cs[n + 1]
                                if (nx["c"] - L) * side < 0:
                                    sc, dr = "acepta", -side
                                else:
                                    sc, dr = "vuelve", side
                                jj, ep = nx["i1"], nx["c"]
                            a5 = bars[jj]["_a5"]
                            if a5 and jj + 1 < len(bars):
                                on_event(day, real, k, sc, dr, jj, ep, a5, L, others, prof,
                                         et_min(bars[c["i0"]]["t"]), bars)
                            break


def s_niveles(bars_by, out_cluster, out_vuelve):
    def on_cluster(day, real, k, sc, dr, jj, ep, a5, L, others, prof, m0, bars):
        if sc == "mecha":
            near = sum(1 for v in others.values() if abs(v - L) <= 0.5 * a5)
            inprof = any(abs(v - L) <= 0.5 * a5 for v in prof)
            if near >= 2 or inprof:
                rec(out_cluster, day, real, race(bars, jj + 1, ep, dr, a5))

    def on_pm(day, real, k, sc, dr, jj, ep, a5, L, others, prof, m0, bars):
        if sc == "vuelve":
            rec(out_vuelve, day, real, race(bars, jj + 1, ep, dr, a5))
    level_events(bars_by, on_cluster)
    # NY PM: primer cruce de cada nivel desde las 12:00 ET; el espejo se toma alrededor de esa apertura
    level_events(bars_by, on_pm, from_min=720, tfs=(15,))


# ================================================================ resumen y juez

def summarize(store, cut_date):
    def part(rows):
        vals = [v for _, v in rows]
        n = len(vals)
        return {"n": n, "pct": round(100 * sum(vals) / n, 1) if n else None,
                "days": len({d for d, _ in rows})}
    res = {}
    for name, keep in (("antes", lambda d: d <= cut_date), ("despues", lambda d: d > cut_date)):
        r = part([x for x in store["real"] if keep(x[0])])
        c = part([x for x in store["ctrl"] if keep(x[0])])
        z = None
        if r["n"] and c["n"]:
            p1, p2 = r["pct"] / 100, c["pct"] / 100
            se = math.sqrt(max(p1 * (1 - p1), 1e-4) / r["n"] + max(p2 * (1 - p2), 1e-4) / c["n"])
            z = round((p1 - p2) / se, 2)
        res[name] = {"real": r, "control": c,
                     "diff": round(r["pct"] - c["pct"], 1) if r["n"] and c["n"] else None, "z": z}
    return res


def judge(summary, expected, prev_status):
    f = summary["despues"]
    days = f["real"]["days"]
    if f["real"]["n"] < MIN_N or f["control"]["n"] < MIN_N or days < MIN_DAYS or f["z"] is None:
        return "midiendo" if days < MAX_DAYS else "sin_datos"
    zs = f["z"] * expected
    if zs >= Z_OK:
        return "se_sostiene"
    if zs <= -1 or days >= MAX_DAYS:
        return "no_se_sostiene"
    return "midiendo"


def main():
    dry = "--dry" in sys.argv
    cfg = load_cfg()
    bars_by = load_tvbars(cfg)
    for bars in bars_by.values():
        add_a5(bars)
    stores = {sid: new_store() for sid, *_ in STATS}
    by_signal = defaultdict(new_store)
    s_extremo(bars_by, stores["MS-extremo-apertura"])
    s_gap(bars_by, stores["MS-gap-chico"])
    s_fvg(bars_by, stores["MS-fvg-1h-ancho"])
    s_ruptura_tarde(bars_by, stores["MS-ruptura-tarde"])
    s_senales(bars_by, cfg, stores["MS-senales"], by_signal)
    s_niveles(bars_by, stores["MS-mecha-racimo"], stores["MS-vuelve-nypm"])

    try:
        with open(STATE, encoding="utf-8") as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {"_doc": "Registro de las estadísticas de mercado del Lab. Ver lab/README.md.",
                 "registeredAt": REGISTERED, "entries": {}}
    cut = dt.datetime.fromisoformat(state["registeredAt"]).astimezone(NY).date()
    today = dt.datetime.now(NY).date().isoformat()
    out = []
    for sid, name, expected, how in STATS:
        summ = summarize(stores[sid], cut)
        ent = state["entries"].setdefault(sid, {"name": name, "registeredAt": state["registeredAt"],
                                                 "status": "midiendo", "history": []})
        status = judge(summ, expected, ent.get("status"))
        if status != ent.get("status"):
            ent["history"].append({"date": today, "from": ent.get("status"), "to": status,
                                   "despues": summ["despues"]})
            ent["status"] = status
        ent.update({"name": name, "expected": "real>control" if expected > 0 else "real<control",
                    "how": how, "summary": summ})
        out.append({"id": sid, "name": name, "status": status, "expected": ent["expected"], **summ})
    sig_rows = []
    for key, st in by_signal.items():
        summ = summarize(st, cut)
        tot = summ["antes"]["real"]["n"] + summ["despues"]["real"]["n"]
        if tot >= 10:
            sig_rows.append({"signal": key, **summ})
    sig_rows.sort(key=lambda r: -(r["antes"]["real"]["n"] + r["despues"]["real"]["n"]))
    result = {"asOf": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
              "registeredAt": state["registeredAt"],
              "judge": f"despues del registro: n >= {MIN_N} real y control, >= {MIN_DAYS} dias, z >= {Z_OK} "
                       f"en la direccion esperada; no se sostiene si z <= -1 o a los {MAX_DAYS} dias",
              "stats": out, "signals": sig_rows,
              "highlight": [r for r in sig_rows if r["signal"].startswith("KL CROSS WO")]}
    if dry:
        print(json.dumps({k: v for k, v in result.items() if k != "signals"}, indent=1, ensure_ascii=False))
        print(f"señales con n >= 10: {len(sig_rows)}")
        return
    state["updatedAt"] = result["asOf"]
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1, default=str)
    try:
        with open(LIVE, encoding="utf-8") as f:
            lab = json.load(f)
    except (OSError, ValueError):
        lab = {}
    lab["marketStats"] = result
    with open(LIVE, "w", encoding="utf-8") as f:
        json.dump(lab, f, ensure_ascii=False, separators=(",", ":"), default=str)


if __name__ == "__main__":
    main()
