#!/usr/bin/env python3
"""Buscador de patrones del Lab de Trader OS, con pre-registro hacia adelante.

El Lab (stats.py) mide las estrategias que Jesus le da. Este script busca patrones nuevos
en la data del TDL Feed y no da ninguno por bueno hasta que se sostenga en velas que no
existían cuando se encontró.

  1. MINERO   arma reglas de 1 a 3 condiciones con los campos del Feed (VWAP, EMAs, HTF,
              PDH/PDL, ON, IB, VA, Asia, Londres, dPos, chop, estiramiento, régimen, SMT,
              sesión, momentum, vela, máximo/mínimo del día) + dirección + salida, y mide el R
              de la entrada al cierre de la vela que activa la regla.
  2. REGISTRO lo que pasa el filtro se congela en state/discovery.json con la regla exacta y
              `registeredAt` = última vela usada. Desde ahí solo cuenta lo que pase DESPUÉS.
  3. JUEZ     cada corrida mide cada regla registrada solo con velas posteriores al registro.
              Pasa a `edge` con n, días, límite inferior > 0, ventaja sobre el control y
              q de Benjamini-Hochberg <= 0.10 entre todas las reglas juzgadas. Si cae, `muerta`.
  4. AGENTE   la tarea programada de Claude propone reglas con --propose (entran por el mismo
              registro, sin atajo) y retira redundantes con --retire.

Simulación (igual de conservadora que el Lab): entrada al cierre de la vela de la señal,
stop a 1 ATR5, salida 1R / 2R / t12 (12 velas, 1 h, con el mismo stop); stop y target en la
misma vela = stop; costo `costTicks` por operación; si hay hueco en las velas (cierre de
futuros) se sale al último cierre antes del hueco. La señal es el flanco de subida de la
regla (falsa en la vela anterior) con enfriamiento de 6 velas.

Control: el R medio de entrar en cualquier vela de la misma sesión, símbolo, dirección y
salida. `edge` = expR - control: si es ~0, el resultado es del horario, no de la regla.

Uso:
  python3 lab/discovery.py [--dry]
  python3 lab/discovery.py --propose '{"scope":"NQ","dir":"long","exit":"2R",
                                       "conds":["vwap=above","sess=nyam"],"why":"..."}'
  python3 lab/discovery.py --retire <id> --why "redundante con ..."
  python3 lab/discovery.py --literals      # lista las condiciones válidas
Python 3.11 stdlib.
"""
import bisect
import datetime as dt
import glob
import hashlib
import heapq
import itertools
import json
import math
import os
import sys
from collections import defaultdict
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stats as labstats  # noqa: E402  (load_cfg, load_tvbars, BAR)

ROOT = labstats.ROOT
NY = ZoneInfo("America/New_York")
BAR = labstats.BAR
LEDGER = os.path.join(ROOT, "state", "discovery.json")
REPORT = os.path.join(ROOT, "live", "discovery.json")

DIRS = ("long", "short")
EXITS = ("1R", "2R", "t12")
HOLD = 12
COOLDOWN = 6
SCOPES = {"IDX": ("NQ", "ES", "YM"), "CRYPTO": ("ETH", "BTC")}

# filtro del minero (in-sample: solo decide qué se registra, no qué es edge)
MINE = {"minN": 40, "minDays": 8, "minExpR": 0.05, "maxP": 0.01, "beam": 30,
        "maxLits": 60, "maxNewPerRun": 8, "maxOpen": 60, "overlap": 0.5}
# arranque: mientras un grupo tiene menos de MINE["minDays"] días, se registran pocas reglas con un
# filtro más suave (tier "temprano"). Igual tienen que pasar el mismo juez forward para ser edge.
EARLY = {"minN": 20, "minDays": 2, "minExpR": 0.1, "maxNewPerRun": 4}
# juez (forward, solo velas posteriores al registro)
JUDGE = {"minN": 30, "minDays": 10, "q": 0.10, "deadDays": 10, "staleDays": 30}


# ================================================================ condiciones

def _side3(c, hi, lo):
    if hi is None or lo is None:
        return None
    return "above" if c > hi else "below" if c < lo else "inside"


def _sess(t):
    m = t.hour * 60 + t.minute
    if m >= 18 * 60 or m < 2 * 60:
        return "asia"
    if m < 8 * 60:
        return "london"
    if m < 11 * 60 + 30:
        return "nyam"
    if m < 13 * 60 + 30:
        return "mid"
    if m < 16 * 60:
        return "nypm"
    return "post"


def _bucket(x, lo, hi, names=("low", "mid", "high")):
    if x is None:
        return None
    return names[0] if x < lo else names[2] if x > hi else names[1]


def literals_of(bars, i):
    """Condiciones de la vela i como {'feature': 'valor'}."""
    b = bars[i]
    c = b["c"]
    n = labstats.num
    out = {}
    vw, up, dn = n(b.get("vwap")), n(b.get("vwapUp")), n(b.get("vwapDn"))
    if vw is not None:
        out["vwap"] = ("band+" if up is not None and c > up else "band-" if dn is not None and c < dn
                       else "above" if c > vw else "below")
    e20, e50, e200 = n(b.get("ema20")), n(b.get("ema50")), n(b.get("ema200"))
    if e20 is not None and e50 is not None:
        out["ema"] = "bull" if e20 > e50 else "bear"
    if e200 is not None:
        out["e200"] = "above" if c > e200 else "below"
    h20, h50 = n(b.get("ema20h")), n(b.get("ema50h"))
    if h20 is not None and h50 is not None:
        out["htf"] = "bull" if h20 > h50 else "bear"
    for k, hi, lo in (("pd", "pdh", "pdl"), ("on", "onh", "onl"), ("ib", "ibh", "ibl"),
                      ("va", "vah", "val"), ("asia", "asH", "asL"), ("ldn", "loH", "loL")):
        v = _side3(c, n(b.get(hi)), n(b.get(lo)))
        if v:
            out[k] = v
    do = n(b.get("do"))
    if do is not None:
        out["do"] = "above" if c > do else "below"
    v = _bucket(n(b.get("dPos")), 0.33, 0.67)
    if v:
        out["dpos"] = v
    v = _bucket(n(b.get("chopIdx")), 38.2, 61.8, ("trend", "mid", "chop"))
    if v:
        out["chop"] = v
    v = _bucket(n(b.get("stretchAtr")), 1.0, 2.5)
    if v:
        out["stretch"] = v
    for k, f in (("regime", "emRegime"), ("smt", "smt"), ("ibBrk", "ibBrk")):
        if b.get(f) not in (None, ""):
            out[k] = str(b[f])
    out["sess"] = _sess(dt.datetime.fromtimestamp(b["t"], NY))
    a = n(b.get("atr5"))
    if i >= 3 and a and bars[i]["t"] - bars[i - 3]["t"] == 3 * BAR:
        mv = (c - bars[i - 3]["c"]) / a
        out["mom"] = "up" if mv > 0.5 else "dn" if mv < -0.5 else "flat"
    out["bar"] = "bull" if c > b["o"] else "bear" if c < b["o"] else "doji"
    hod, lod = n(b.get("hod")), n(b.get("lod"))
    out["newx"] = ("hod" if hod is not None and b["h"] >= hod else
                   "lod" if lod is not None and b["l"] <= lod else "none")
    return out


# ================================================================ otros indicadores

# eventos que cuentan si pasaron en las últimas N velas (incluida la de la señal)
RECENT = 3
KL_EV = {"SWEEP": "sweep", "REJECT": "reject", "FAILED_BREAK": "fail", "ACCEPT_UP": "accUp",
         "ACCEPT_DOWN": "accDn", "RETEST": "retest"}
REV_EV = {"BUY": "buy", "SELL": "sell", "SWEEP_LONG": "swL", "SWEEP_SHORT": "swS",
          "MSS_LONG": "mssL", "MSS_SHORT": "mssS"}
ZN_EV = {"BOS_UP": "bosUp", "BOS_DOWN": "bosDn", "CHOCH_UP": "chochUp", "CHOCH_DOWN": "chochDn",
         "IFVG_UP": "ifvgUp", "IFVG_DOWN": "ifvgDn", "SWEEP_TURN_UP": "swTurnUp", "SWEEP_TURN_DOWN": "swTurnDn"}


def known_at(t_ms):
    """Segundo en que el evento ya se conoce. Los eventos alineados a la vela (t = apertura)
    se calculan al cierre de esa vela; los demás (alertas intrabar) en su propio t."""
    t = int(t_ms // 1000)
    return t + BAR if t % BAR == 0 else t


def load_scalp(cfg):
    """Señales de Scalp CC (scalp-cc-bus/signals) de 1 a 5 minutos: [(sym, known, 'retestL'...)].
    En la Action se clona en _scalp/; SCALP_DIR lo sobrescribe."""
    cands = [os.environ.get("SCALP_DIR"), os.path.join(ROOT, "_scalp", "signals"),
             os.path.join(os.path.dirname(ROOT), "scalp-cc-bus", "signals"),
             os.path.join(os.path.dirname(ROOT), "jesusreyna2016", "scalp-cc-bus", "signals")]
    d = next((c for c in cands if c and os.path.isdir(c)), None)
    out, seen = [], set()
    if not d:
        return out
    for path in sorted(glob.glob(os.path.join(d, "*.jsonl"))):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                r = e.get("raw") or e
                if (e.get("evt") or r.get("evt")) != "signal" or str(e.get("tf") or r.get("tf")) not in ("1", "2", "3", "5"):
                    continue
                sym = labstats.norm_sym(e.get("sym") or r.get("sym"), cfg)
                ts = labstats.num(e.get("ts") or r.get("ts"))
                kind, side = str(r.get("kind") or "").lower(), str(r.get("side") or "").upper()
                uid = e.get("uid") or e.get("sigId") or r.get("sigId")
                if sym not in cfg["symbols"] or not ts or not kind or side not in ("LONG", "SHORT") or uid in seen:
                    continue
                seen.add(uid)
                out.append((sym, int(ts // 1000), kind + ("L" if side == "LONG" else "S")))
    return out


class Context:
    """Estado de los otros indicadores en cada vela, sin mirar al futuro: solo eventos que ya
    se conocían al cierre de la vela de la señal.
      klReg / klAlign  régimen y alineación de TDL KL (5m), el último
      klEv             toque de nivel de TDL KL en las últimas 3 velas: sweep / reject / fail / accUp / accDn / retest
      cisd             CISD de TDL KL (5m / 15m) en las últimas 3 velas: up / dn
      fvg              TDL KL: toque de FVG / iFVG o iFVG nuevo en las últimas 3 velas, con su dirección
      rev              señal de TDL REV en las últimas 3 velas: buy / sell / swL / swS / mssL / mssS
      po3 / po3Dir     fase de TDL PO3 (4H) y su dirección, la última
      zn / znPlan      estructura de TDL ZN en las últimas 6 velas (bosUp, chochDn, ifvgUp...) y su plan
      plan             sesgo del plan pre-NY de Trader OS (solo desde las 09:00 ET de ese día)
      zona             zona de Mi Mesa tocada en las últimas 3 velas: long / short
      scalp            señal de Scalp CC (1-5 min) en las últimas 3 velas: retestL / ifvgS ...
      cxConv, cxNews, cxConflict, cxWhip, cxThesis, cxVerdict
                       contexto del último plan de Trader OS publicado (convicción, riesgo de noticias,
                       conflicto de marcos, riesgo de latigazo, tesis, veredicto)"""

    def __init__(self, cfg):
        self.st = defaultdict(lambda: defaultdict(list))  # sym -> feature -> [(known, value)]
        for path in sorted(glob.glob(os.path.join(ROOT, "events", "*.jsonl"))):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    try:
                        e = json.loads(line)
                    except ValueError:
                        continue
                    d = e.get("data") or {}
                    t = labstats.num(e.get("t") or d.get("time"))
                    sym = labstats.norm_sym(e.get("sym") or d.get("ticker"), cfg)
                    if not t or sym not in cfg["symbols"]:
                        continue
                    k = known_at(t)
                    src, ev, tf = str(e.get("src") or "").lower(), str(e.get("event") or ""), str(e.get("tf") or "")
                    S = self.st[sym]
                    if src == "tdl_kl":
                        if tf == "5" and d.get("regime"):
                            S["klReg"].append((k, str(d["regime"])))
                        if tf == "5" and d.get("align"):
                            S["klAlign"].append((k, str(d["align"])))
                        if tf == "5" and ev in KL_EV:
                            S["~klEv"].append((k, KL_EV[ev]))
                        if ev in ("CISD_UP", "CISD_DOWN") and tf in ("5", "15"):
                            S["~cisd"].append((k, "up" if ev.endswith("UP") else "dn"))
                        if ev in ("FVG_TOUCH", "IFVG_TOUCH", "IFVG_NEW"):
                            dr = "Up" if labstats.num(d.get("dir")) == 1 else "Dn"
                            S["~fvg"].append((k, {"FVG_TOUCH": "fvg", "IFVG_TOUCH": "ifvg",
                                                  "IFVG_NEW": "ifvgNew"}[ev] + dr))
                    elif src == "tdl_rev" and ev in REV_EV:
                        S["~rev"].append((k, REV_EV[ev]))
                    elif src == "tdl_po3" and ev == "PHASE_CHANGE" and d.get("phase"):
                        S["po3"].append((k, str(d["phase"]).lower()))
                        if d.get("dir"):
                            S["po3Dir"].append((k, str(d["dir"])))
                    elif src == "tdl_zn":
                        if ev in ZN_EV:
                            S["~~zn"].append((k, ZN_EV[ev]))
                        if d.get("plan"):
                            S["znPlan"].append((k, str(d["plan"])))
        for e in load_scalp(cfg):
            self.st[e[0]]["~scalp"].append((e[1], e[2]))
        zones, _ = labstats.load_zone_events(cfg)
        for sym, evs in zones.items():
            for e in evs:
                if e.get("ev") == "tocada" and e.get("side") in ("long", "short"):
                    self.st[sym]["~zona"].append((known_at(e["t"]), e["side"]))
        for S in self.st.values():
            for v in S.values():
                v.sort()
        self.plans = labstats.load_plans(cfg)
        self._load_plan_context(cfg)

    def _load_plan_context(self, cfg):
        """Contexto del plan de Trader OS (pre-asia / pre-london / pre-ny y crypto), desde la hora en
        que se publicó (generatedAt): convicción, riesgo de noticias, conflicto de marcos, riesgo de
        latigazo, tesis y veredicto. Cada uno vale hasta 20 h o hasta el plan siguiente."""
        paths = glob.glob(os.path.join(ROOT, "plans", "*.json")) + glob.glob(os.path.join(ROOT, "plans", "crypto", "*.json"))
        for path in paths:
            try:
                with open(path, encoding="utf-8") as f:
                    p = json.load(f)
            except (OSError, ValueError):
                continue
            g = p.get("generatedAt")
            if not g or not isinstance(p.get("instruments"), dict):
                continue
            try:
                k = int(dt.datetime.fromisoformat(str(g).replace("Z", "+00:00")).timestamp())
            except ValueError:
                continue
            nr = p.get("newsRisk")
            news = str(nr.get("level")).lower() if isinstance(nr, dict) and nr.get("level") else None
            for raw, ins in p["instruments"].items():
                sym = labstats.norm_sym(raw, cfg)
                if sym not in cfg["symbols"] or not isinstance(ins, dict):
                    continue
                S = self.st[sym]
                if ins.get("conviction"):
                    S["^cxConv"].append((k, str(ins["conviction"]).lower()))
                if news:
                    S["^cxNews"].append((k, news))
                fc = ins.get("frameConflict")
                if isinstance(fc, dict) and "on" in fc:
                    S["^cxConflict"].append((k, "on" if fc["on"] else "off"))
                wr = ins.get("whipsawRisk")
                sc = labstats.num(wr.get("score")) if isinstance(wr, dict) else None
                if sc is not None:
                    S["^cxWhip"].append((k, "low" if sc < 0.4 else "high" if sc >= 0.55 else "mid"))
                ta = ins.get("thesisAlign")
                if isinstance(ta, dict) and ta.get("state"):
                    S["^cxThesis"].append((k, str(ta["state"]).lower()))
                vd = ins.get("verdict")
                if isinstance(vd, dict) and vd.get("signal"):
                    S["^cxVerdict"].append((k, str(vd["signal"]).lower()))
        for S in self.st.values():
            for f, v in S.items():
                if f.startswith("^"):
                    v.sort()

    def at(self, sym, t_close):
        """{feature: valor} con lo que se sabía al cierre (t_close) de una vela."""
        out = {}
        for feat, arr in self.st.get(sym, {}).items():
            i = bisect.bisect_right(arr, (t_close, "\uffff")) - 1
            if i < 0:
                if feat.startswith("~"):
                    out[feat.lstrip("~")] = "none"
                continue
            k, v = arr[i]
            name = feat.lstrip("~")
            if feat.startswith("~~"):
                out[name] = v if t_close - k < 6 * BAR else "none"
            elif feat.startswith("~"):
                out[name] = v if t_close - k < RECENT * BAR else "none"
            elif feat.startswith("^"):
                if t_close - k < 20 * 3600:
                    out[feat[1:]] = v  # contexto del plan
            elif t_close - k < 4 * 3600 or name in ("po3", "po3Dir"):
                out[name] = v  # estado: vale mientras no esté viejo (PO3 es de 4H)
        ny = dt.datetime.fromtimestamp(t_close, NY)
        if ny.hour >= 9:
            b = self.plans.get((sym, ny.date().isoformat()))
            if b:
                out["plan"] = str(b)
        return out


# ================================================================ simulación

def simulate(bars, i, direction, exit_, risk, cost_px):
    """Entrada al cierre de la vela i con stop a `risk` (precio) de distancia.
    Devuelve (R neto, MAE, MFE, ambiguo) en R de ese stop, o None si no hay vela siguiente.
    MAE / MFE: lo más que fue en contra / a favor antes de salir (vela de salida incluida)."""
    if not risk or risk <= 0 or i + 1 >= len(bars):
        return None
    e = bars[i]["c"]
    s = 1 if direction == "long" else -1
    tgt = None if exit_ == "t12" else e + s * risk * (1 if exit_ == "1R" else 2)
    cost_r = cost_px / risk
    last, mae, mfe = e, 0.0, 0.0
    for j in range(i + 1, min(i + 1 + HOLD, len(bars))):
        b = bars[j]
        if b["t"] - bars[j - 1]["t"] != BAR:
            break  # hueco (cierre de futuros, falta de data): sale al último cierre
        adv = (e - b["l"]) / risk if s > 0 else (b["h"] - e) / risk
        fav = (b["h"] - e) / risk if s > 0 else (e - b["l"]) / risk
        mae, mfe = max(mae, adv), max(mfe, fav)
        hit_t = tgt is not None and ((b["h"] >= tgt) if s > 0 else (b["l"] <= tgt))
        if adv >= 1:
            # stop y target en la misma vela de 5m: se cuenta stop, pero se marca (amb) para saber
            # si hace falta 1m para resolverlo
            return -1.0 - cost_r, min(mae, 1.0), mfe, hit_t
        if hit_t:
            return (1.0 if exit_ == "1R" else 2.0) - cost_r, mae, mfe, False
        last = b["c"]
    return s * (last - e) / risk - cost_r, mae, mfe, False


def outcome(bars, i, direction, exit_, cost_px):
    """Stop fijo de la búsqueda: 1 ATR5."""
    return simulate(bars, i, direction, exit_, labstats.num(bars[i].get("atr5")), cost_px)


# ---------------------------------------------------------------- etapa 2: stops

# niveles que protegen cada condición de la regla
LEVEL_FIELDS = {"vwap": ("vwap",), "e200": ("ema200",), "do": ("do",), "pd": ("pdh", "pdl"),
                "on": ("onh", "onl"), "ib": ("ibh", "ibl"), "va": ("vah", "poc", "val"),
                "asia": ("asH", "asL"), "ldn": ("loH", "loL"), "ema": ("ema20", "ema50")}
STOPS = ("0.5atr", "1atr", "1.5atr", "swing3", "swing5", "nivel")


def stop_risk(bars, i, direction, kind, conds):
    """Distancia al stop (precio) de la variante `kind`, o None si no aplica a esta señal.
    Los stops estructurales solo valen entre 0.2 y 3 ATR5 (más cerca es ruido, más lejos no
    se opera)."""
    a = labstats.num(bars[i].get("atr5"))
    if not a:
        return None
    e = bars[i]["c"]
    s = 1 if direction == "long" else -1
    if kind.endswith("atr"):
        return float(kind[:-3]) * a
    if kind.startswith("swing"):
        k = int(kind[5:])
        win = bars[max(0, i - k + 1): i + 1]
        px = min(b["l"] for b in win) if s > 0 else max(b["h"] for b in win)
        r = s * (e - px) + 0.1 * a
    else:  # nivel: el nivel de la regla más cercano del lado que protege, + 0.1 ATR5
        lv = []
        for c in conds:
            for f in LEVEL_FIELDS.get(c.split("=")[0], ()):
                v = labstats.num(bars[i].get(f))
                if v is not None and s * (e - v) > 0:
                    lv.append(s * (e - v))
        if not lv:
            return None
        r = min(lv) + 0.1 * a
    return r if 0.2 * a <= r <= 3 * a else None


def pct(xs, q):
    if not xs:
        return None
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(q * len(xs)))], 2)


AMB_1M = 15.0   # % de operaciones con stop y target en la misma vela a partir del cual hace falta 1m


def excursion(sims):
    """MAE de las ganadoras (cuánto aguantan en contra), MFE de todas (cuánto dan) y % ambiguas
    (stop y target en la misma vela de 5m, contadas como stop). Si ambPct pasa de AMB_1M, el
    resultado real puede ser bastante mejor que el medido y conviene resolverlo con velas de 1m."""
    win = [x[1] for x in sims if x[0] > 0]
    mfe = [x[2] for x in sims]
    amb = round(100 * sum(1 for x in sims if len(x) > 3 and x[3]) / len(sims), 1) if sims else None
    return {"maeWin": {"p50": pct(win, .5), "p75": pct(win, .75), "p90": pct(win, .9)},
            "mfe": {"p50": pct(mfe, .5), "p75": pct(mfe, .75)},
            "ambPct": amb, "need1m": amb is not None and amb >= AMB_1M}


def day_key(t):
    """Día de sesión: desde las 18:00 ET cuenta como el día siguiente."""
    return (dt.datetime.fromtimestamp(t, NY) + dt.timedelta(hours=6)).date().isoformat()


# ================================================================ estadística

def _betacf(a, b, x):
    tiny = 1e-30
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((qam + m2) * (a + m2)),
                   -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))):
            d = 1 + aa * d
            d = 1 / (d if abs(d) > tiny else tiny)
            c = 1 + aa / c
            c = c if abs(c) > tiny else tiny
            de = d * c
            h *= de
        if abs(de - 1) < 3e-12:
            break
    return h


def _ibeta(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lf = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lf) * _betacf(a, b, x) / a
    return 1 - math.exp(lf) * _betacf(b, a, 1 - x) / b


def t_sf(t, df):
    """P(T > t) de una t de Student (una cola)."""
    if df <= 0:
        return 1.0
    two = _ibeta(df / 2, 0.5, df / (df + t * t))
    return two / 2 if t > 0 else 1 - two / 2


def summarize(trades):
    """trades: [(day, R, ctrl)]. Error típico agrupado por día (NQ y ES el mismo día no son
    pruebas independientes)."""
    n = len(trades)
    if not n:
        return {"n": 0, "days": 0}
    by = defaultdict(lambda: [0.0, 0])
    for d, r, _ in trades:
        by[d][0] += r
        by[d][1] += 1
    k = len(by)
    mean = sum(r for _, r, _ in trades) / n
    ctrl = sum(c for _, _, c in trades) / n

    def cl_se(vals_by_day, m):
        if k < 2:
            return float("inf")
        return math.sqrt(sum((s - c * m) ** 2 for s, c in vals_by_day) * k / (k - 1)) / n

    # error típico: el mayor entre el agrupado por día y el de operaciones sueltas (con pocos días
    # el agrupado sale ridículamente chico)
    def iid_se(vals):
        if n < 2:
            return float("inf")
        m = sum(vals) / n
        return math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1) / n)

    se = max(cl_se(by.values(), mean), iid_se([r for _, r, _ in trades]))
    # la prueba es sobre la ventaja frente al control (R - control), no sobre el R crudo:
    # si el mercado subió toda la semana, comprar cualquier cosa da R > 0
    eb = defaultdict(lambda: [0.0, 0])
    for d, r, c in trades:
        eb[d][0] += r - c
        eb[d][1] += 1
    se_e = max(cl_se(eb.values(), mean - ctrl), iid_se([r - c for _, r, c in trades]))
    t = (mean - ctrl) / se_e if se_e and math.isfinite(se_e) else 0.0
    wins = sum(1 for _, r, _ in trades if r > 0)
    gw = sum(r for _, r, _ in trades if r > 0)
    gl = -sum(r for _, r, _ in trades if r < 0)
    return {"n": n, "days": k, "win": round(100 * wins / n, 1), "expR": round(mean, 3),
            "se": round(se, 3) if math.isfinite(se) else None,
            "lb": round(mean - se, 3) if math.isfinite(se) else None,
            "pf": round(gw / gl, 2) if gl else None,
            "ctrlExpR": round(ctrl, 3), "edgeVsCtrl": round(mean - ctrl, 3),
            "tEdge": round(t, 2), "p": round(t_sf(t, k - 1), 4) if k > 1 else 1.0}


def bh_q(ps):
    """q de Benjamini-Hochberg para una lista de p."""
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    q = [1.0] * m
    best = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        best = min(best, ps[i] * m / rank)
        q[i] = round(best, 4)
    return q


# ================================================================ data

class Universe:
    """Velas por símbolo con sus condiciones (como bitsets) y sus resultados precalculados."""

    def __init__(self, cfg):
        self.cfg = cfg
        min_t = dt.datetime.fromisoformat(cfg.get("minDate", "2000-01-01")).replace(tzinfo=NY).timestamp()
        raw = labstats.load_tvbars(cfg)
        ctx = Context(cfg)
        self.bars, self.lits, self.res, self.ctrl, self.days = {}, {}, {}, {}, {}
        self.exc, self.cost = {}, {}
        self.last_t = 0
        self.vocab = defaultdict(set)
        for sym, bars in raw.items():
            bars = [b for b in bars if b["t"] >= min_t]
            if len(bars) < 20:
                continue
            tick = cfg["tick"].get(sym, 0.01)
            bits = defaultdict(int)
            res = {(d, x): [None] * len(bars) for d in DIRS for x in EXITS}
            exc = {(d, x): {} for d in DIRS for x in EXITS}
            sess = [None] * len(bars)
            for i in range(len(bars)):
                L = literals_of(bars, i)
                L.update(ctx.at(sym, bars[i]["t"] + BAR))
                sess[i] = L["sess"]
                for f, v in L.items():
                    bits[f"{f}={v}"] |= 1 << i
                    self.vocab[f].add(v)
                cost = cfg.get("costTicks", 2) * tick
                for d in DIRS:
                    for x in EXITS:
                        o = outcome(bars, i, d, x, cost)
                        res[(d, x)][i] = o[0] if o else None
                        if o:
                            exc[(d, x)][i] = (o[1], o[2], o[3])
            # control: R medio de cualquier vela de la misma sesión
            ctrl = {}
            for k, arr in res.items():
                acc = defaultdict(lambda: [0.0, 0])
                for i, r in enumerate(arr):
                    if r is not None:
                        acc[sess[i]][0] += r
                        acc[sess[i]][1] += 1
                ctrl[k] = {s: v[0] / v[1] for s, v in acc.items() if v[1]}
            self.bars[sym], self.lits[sym], self.res[sym] = bars, dict(bits), res
            self.exc[sym] = exc
            self.cost[sym] = cfg.get("costTicks", 2) * tick
            self.ctrl[sym] = (ctrl, sess)
            self.days[sym] = sorted({day_key(b["t"]) for b in bars})
            self.last_t = max(self.last_t, bars[-1]["t"])

    def syms(self, scope):
        return [s for s in SCOPES.get(scope, (scope,)) if s in self.bars]

    def scopes(self):
        out = list(self.bars)
        for sc, members in SCOPES.items():
            if sum(1 for s in members if s in self.bars) >= 2:
                out.append(sc)
        return out

    def signals(self, scope, conds):
        """{sym: [i]} velas donde la regla se activa (flanco de subida + enfriamiento)."""
        out = {}
        for sym in self.syms(scope):
            bits = self.lits[sym]
            m = -1
            for c in conds:
                m &= bits.get(c, 0)
            if m <= 0:
                continue
            rise = m & ~(m << 1)
            idx, last = [], -10 ** 9
            while rise:
                low = rise & -rise
                i = low.bit_length() - 1
                rise ^= low
                if i - last >= COOLDOWN:
                    idx.append(i)
                    last = i
            out[sym] = idx
        return out

    def trades_from(self, sig, d, x, after=None):
        """[(day, R, ctrl, key)] de unas señales con dirección y salida."""
        out = []
        for sym, idx in sig.items():
            bars, arr = self.bars[sym], self.res[sym][(d, x)]
            ctrl, sess = self.ctrl[sym]
            cx = ctrl[(d, x)]
            for i in idx:
                r = arr[i]
                if r is None or (after is not None and bars[i]["t"] <= after):
                    continue
                out.append((day_key(bars[i]["t"]), r, cx.get(sess[i], 0.0), f"{sym}|{bars[i]['t']}"))
        return out

    def excursions(self, rule, after=None):
        """MAE / MFE (en R del stop de 1 ATR5) de las operaciones de la regla."""
        sims = []
        for sym, idx in self.signals(rule["scope"], rule["conds"]).items():
            bars, arr, ex = self.bars[sym], self.res[sym][(rule["dir"], rule["exit"])], \
                self.exc[sym][(rule["dir"], rule["exit"])]
            for i in idx:
                if arr[i] is None or i not in ex or (after is not None and bars[i]["t"] <= after):
                    continue
                sims.append((arr[i], *ex[i]))
        return sims

    def stop_variants(self, rule, after):
        """Etapa 2: la misma regla con cada variante de stop, solo con data forward. El control
        de cada operación se reescala al R de su stop (control en R de 1 ATR5 x ATR5 / riesgo)."""
        out = {}
        for kind in STOPS:
            tr, sims, skipped = [], [], 0
            for sym, idx in self.signals(rule["scope"], rule["conds"]).items():
                bars = self.bars[sym]
                ctrl, sess = self.ctrl[sym]
                cx = ctrl[(rule["dir"], rule["exit"])]
                for i in idx:
                    if bars[i]["t"] <= after:
                        continue
                    risk = stop_risk(bars, i, rule["dir"], kind, rule["conds"])
                    o = simulate(bars, i, rule["dir"], rule["exit"], risk, self.cost[sym]) if risk else None
                    if not o:
                        skipped += 1
                        continue
                    a = labstats.num(bars[i].get("atr5"))
                    tr.append((day_key(bars[i]["t"]), o[0], cx.get(sess[i], 0.0) * a / risk))
                    sims.append(o)
            st = summarize(tr)
            st["skipped"] = skipped
            st.update(excursion(sims))
            out[kind] = st
        ok = {k: v for k, v in out.items() if v["n"] >= JUDGE["minN"] and v.get("lb") is not None}
        pick = max(ok, key=lambda k: ok[k]["lb"]) if ok else None
        return {"variants": out, "pick": pick,
                "nota": "elegir por lb con n >= minN; si el pick cambia de una semana a otra, "
                        "quedarse con el stop de la búsqueda (1atr)"}

    def trades(self, rule, after=None):
        return self.trades_from(self.signals(rule["scope"], rule["conds"]), rule["dir"], rule["exit"], after)


def rule_id(rule):
    key = json.dumps([rule["scope"], rule["dir"], rule["exit"], sorted(rule["conds"])])
    return "D-" + hashlib.sha1(key.encode()).hexdigest()[:10]


def stats_of(tr):
    return summarize([(d, r, c) for d, r, c, _ in tr])


# ================================================================ minero

def mine(U, ledger):
    """Busca reglas nuevas con toda la data actual. Devuelve (registradas, candidatas, pruebas)."""
    known = {e["id"] for e in ledger["entries"]}
    open_ = [e for e in ledger["entries"] if e["status"] in ("candidato", "edge")]
    open_keys = {e["id"]: (e["rule"]["dir"], set(k for *_, k in U.trades(e["rule"]))) for e in open_}
    open_rules = {e["id"]: e["rule"]["conds"] for e in open_}
    tests = 0
    ok = []
    explore = []  # las mejores por tEdge aunque no pasen el filtro (solo para mirar)

    def passes(st, early):
        if early:
            return (st["n"] >= EARLY["minN"] and st["days"] >= EARLY["minDays"] and st["expR"] >= EARLY["minExpR"]
                    and (st["lb"] or 0) > 0 and st["edgeVsCtrl"] > 0)
        return (st["n"] >= MINE["minN"] and st["days"] >= MINE["minDays"] and st["expR"] >= MINE["minExpR"]
                and (st["lb"] or 0) > 0 and st["edgeVsCtrl"] > 0 and st["p"] <= MINE["maxP"])

    for scope in U.scopes():
        syms = U.syms(scope)
        ndays = len({d for s in syms for d in U.days[s]})
        if ndays < EARLY["minDays"]:
            continue
        early = ndays < MINE["minDays"]
        min_n = EARLY["minN"] if early else MINE["minN"]
        # "=none" (no hubo evento) no es un patrón: queda fuera del minero
        vocab = sorted({c for s in syms for c in U.lits[s] if not c.endswith("=none")})

        def ev(conds):
            """Mide la regla en las 6 combinaciones dirección x salida. None si n < minN."""
            nonlocal tests
            sig = U.signals(scope, conds)
            if sum(len(v) for v in sig.values()) < min_n:
                return None
            res = {}
            for d in DIRS:
                for x in EXITS:
                    tests += 1
                    tr = U.trades_from(sig, d, x)
                    st = stats_of(tr)
                    res[(d, x)] = st
                    if st["n"] >= min_n and st["days"] >= 2 and st["edgeVsCtrl"] > 0:
                        item = (st["tEdge"], tests, {"scope": scope, "dir": d, "exit": x, "conds": list(conds)}, st)
                        if len(explore) < 40:
                            heapq.heappush(explore, item)
                        elif item[0] > explore[0][0]:
                            heapq.heapreplace(explore, item)
                    if passes(st, early):
                        ok.append(({"scope": scope, "dir": d, "exit": x, "conds": list(conds)}, tr,
                                   dict(st, tier="temprano" if early else "normal")))
            return res

        # para combinar se usan las MAX_LITS condiciones sueltas más fuertes (en cualquier dirección
        # y salida): mantiene el costo acotado aunque se agreguen indicadores
        single = {}
        for c in vocab:
            res = ev((c,))
            if res:
                single[c] = max(abs(st["tEdge"]) for st in res.values())
        lits = sorted(sorted(single, key=lambda c: -single[c])[:MINE["maxLits"]])
        pair_t = defaultdict(list)
        for a, b in itertools.combinations(lits, 2):
            if a.split("=")[0] == b.split("=")[0]:
                continue
            res = ev((a, b))
            if res:
                for k, st in res.items():
                    pair_t[k].append((st["tEdge"], (a, b)))
        beam = {p for v in pair_t.values() for _, p in sorted(v, reverse=True)[:MINE["beam"]]}
        seen = set()
        for a, b in sorted(beam):
            feats = {a.split("=")[0], b.split("=")[0]}
            for c in lits:
                tri = tuple(sorted((a, b, c)))
                if c.split("=")[0] not in feats and tri not in seen:
                    seen.add(tri)
                    ev(tri)
    ok.sort(key=lambda z: -z[2]["tEdge"])
    # Occam: si una versión con menos condiciones (misma dirección) también pasa el filtro,
    # se registra esa y no la más específica
    best_by = {}
    for z in ok:
        k = (z[0]["scope"], z[0]["dir"], frozenset(z[0]["conds"]))
        if k not in best_by:
            best_by[k] = z
    simple = []
    for z in ok:
        r = z[0]
        sub = None
        for n_ in range(1, len(r["conds"])):
            for comb in itertools.combinations(r["conds"], n_):
                cand = best_by.get((r["scope"], r["dir"], frozenset(comb)))
                if cand and (sub is None or cand[2]["tEdge"] > sub[2]["tEdge"]):
                    sub = cand
            if sub:
                break
        simple.append(sub or z)
    ok = simple
    room = max(0, MINE["maxOpen"] - len(open_))
    new, n_early = [], 0
    for rule, tr, st in ok:
        if len(new) >= min(room, MINE["maxNewPerRun"]):
            break
        if st.get("tier") == "temprano" and n_early >= EARLY["maxNewPerRun"]:
            continue
        rid = rule_id(rule)
        if rid in known:
            continue
        keys = set(k for *_, k in tr)
        dup = False
        for oid, (odir, ok_keys) in open_keys.items():
            # misma dirección y la mitad de las señales en común = la misma idea (otra salida
            # u otra condición encima): no ocupa otro lugar
            shared = len(set(rule["conds"]) & set(open_rules[oid]))
            if odir == rule["dir"] and (shared >= 2 or shared == len(rule["conds"])):
                dup = True
                break
            if odir == rule["dir"] and keys and ok_keys and \
                    len(keys & ok_keys) / min(len(keys), len(ok_keys)) > MINE["overlap"]:
                dup = True
                break
        if dup:
            continue
        st = dict(st, **excursion(U.excursions(rule)))
        new.append(register(ledger, rule, U.last_t, "minero", None, st))
        n_early += st.get("tier") == "temprano"
        known.add(rid)
        open_keys[rid] = (rule["dir"], keys)
        open_rules[rid] = rule["conds"]
    top = [{"rule": r, **st} for r, _, st in ok[:15]]
    # exploración: sin duplicar la misma regla con otra salida
    seen, expl = set(), []
    for t_, _, r, st in sorted(explore, reverse=True):
        k = (r["scope"], r["dir"], tuple(r["conds"]))
        if k not in seen:
            seen.add(k)
            expl.append({"rule": r, **st})
    return new, (top, expl[:20]), tests


def register(ledger, rule, last_t, source, why, insample=None):
    e = {"id": rule_id(rule), "rule": rule, "source": source, "why": why,
         "registeredAt": int(last_t),
         "registeredIso": dt.datetime.fromtimestamp(last_t, dt.timezone.utc).isoformat(timespec="minutes"),
         "status": "candidato", "inSample": insample, "forward": None, "history": []}
    ledger["entries"].append(e)
    return e


# ================================================================ juez

def judge(U, ledger, today):
    judged = []
    for e in ledger["entries"]:
        if e["status"] in ("muerta", "retirada"):
            continue
        st = stats_of(U.trades(e["rule"], after=e["registeredAt"]))
        st.update(excursion(U.excursions(e["rule"], after=e["registeredAt"])))
        e["forward"] = st
        if st["n"] and st["days"] >= JUDGE["minDays"] and st["n"] >= JUDGE["minN"]:
            judged.append(e)
    qs = bh_q([e["forward"]["p"] for e in judged]) if judged else []
    for e, q in zip(judged, qs):
        e["forward"]["q"] = q
    for e in ledger["entries"]:
        if e["status"] in ("muerta", "retirada"):
            continue
        f = e["forward"] or {}
        prev = e["status"]
        days = f.get("days", 0)
        age = (dt.date.fromisoformat(today) - dt.date.fromisoformat(e["registeredIso"][:10])).days
        if f.get("q") is not None and f["q"] <= JUDGE["q"] and (f.get("lb") or 0) > 0 and f["edgeVsCtrl"] > 0:
            e["status"] = "edge"
        elif days >= JUDGE["deadDays"] and (f.get("expR", 0) <= 0 or f.get("edgeVsCtrl", 0) <= 0):
            e["status"] = "muerta"
        elif prev == "edge" and (f.get("lb") or 0) <= 0:
            e["status"] = "candidato"  # perdió el edge; sigue en prueba
        elif age >= JUDGE["staleDays"] and prev != "edge":
            e["status"] = "muerta"  # 30 días sin confirmarse
        if e["status"] == "edge":
            e["stops"] = U.stop_variants(e["rule"], e["registeredAt"])
        if e["status"] != prev:
            e["history"].append({"date": today, "from": prev, "to": e["status"],
                                 "fwd": {k: f.get(k) for k in ("n", "days", "expR", "lb", "q")}})


# ================================================================ E/S

def load_ledger():
    try:
        with open(LEDGER, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"_doc": "Registro del buscador de patrones (lab/discovery.py). Reglas congeladas; "
                        "solo cuentan velas posteriores a registeredAt.", "entries": []}


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def describe(rule):
    return f"{rule['scope']} {rule['dir']} {rule['exit']} si " + " & ".join(rule["conds"])


def validate(rule, U):
    errs = []
    if rule.get("dir") not in DIRS:
        errs.append(f"dir debe ser {DIRS}")
    if rule.get("exit") not in EXITS:
        errs.append(f"exit debe ser {EXITS}")
    if rule.get("scope") not in set(labstats.load_cfg()["symbols"]) | set(SCOPES):
        errs.append("scope desconocido")
    conds = rule.get("conds") or []
    if not 1 <= len(conds) <= 3:
        errs.append("conds: de 1 a 3")
    for c in conds:
        f, _, v = c.partition("=")
        if f not in U.vocab or v not in U.vocab[f]:
            errs.append(f"condición desconocida: {c} (ver --literals)")
    if len({c.split('=')[0] for c in conds}) != len(conds):
        errs.append("una condición por campo")
    return errs


def main():
    args = sys.argv[1:]
    dry = "--dry" in args
    cfg = labstats.load_cfg()
    U = Universe(cfg)
    ledger = load_ledger()
    today = dt.datetime.now(NY).date().isoformat()

    if "--literals" in args:
        for f in sorted(U.vocab):
            print(f"{f}: " + ", ".join(sorted(U.vocab[f])))
        return
    if "--propose" in args:
        rule = json.loads(args[args.index("--propose") + 1])
        why = rule.pop("why", None)
        rule = {k: rule.get(k) for k in ("scope", "dir", "exit", "conds")}
        errs = validate(rule, U)
        if errs:
            sys.exit("no registrada: " + "; ".join(errs))
        if any(e["id"] == rule_id(rule) for e in ledger["entries"]):
            sys.exit(f"ya existe: {rule_id(rule)}")
        e = register(ledger, rule, U.last_t, "agente", why, stats_of(U.trades(rule)))
        save(LEDGER, ledger)
        print(f"registrada {e['id']}: {describe(rule)} (cuenta desde {e['registeredIso']})")
        return
    if "--retire" in args:
        rid = args[args.index("--retire") + 1]
        why = args[args.index("--why") + 1] if "--why" in args else None
        for e in ledger["entries"]:
            if e["id"] == rid:
                e["history"].append({"date": today, "from": e["status"], "to": "retirada", "why": why})
                e["status"] = "retirada"
                save(LEDGER, ledger)
                print(f"retirada {rid}")
                return
        sys.exit(f"no existe: {rid}")

    judge(U, ledger, today)
    # el minero corre cuando entra un día nuevo de data (o cada 20 h); el juez, en cada corrida
    last_mine = ledger.get("lastMine")
    sym_days = sum(len(v) for v in U.days.values())
    due = "--mine" in args or not last_mine or ledger.get("lastMineSymDays") != sym_days or (
        dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(last_mine)).total_seconds() > 20 * 3600
    if due:
        new, top, tests = mine(U, ledger)
        ledger["lastMine"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        ledger["lastMineSymDays"] = sym_days
        judge(U, ledger, today)  # las nuevas arrancan con forward vacío
    else:
        new, top, tests = [], None, None

    counts = defaultdict(int)
    for e in ledger["entries"]:
        counts[e["status"]] += 1

    def row(e):
        return {"id": e["id"], "regla": describe(e["rule"]), "source": e["source"], "why": e.get("why"),
                "registeredIso": e["registeredIso"], "status": e["status"],
                "inSample": e.get("inSample"), "forward": e.get("forward"), "stops": e.get("stops")}

    act = [e for e in ledger["entries"] if e["status"] in ("candidato", "edge")]
    act.sort(key=lambda e: (e["status"] != "edge", -((e.get("forward") or {}).get("tEdge") or 0)))
    recent = [e for e in ledger["entries"] if e["history"] and e["history"][-1]["date"] >= (
        dt.date.fromisoformat(today) - dt.timedelta(days=7)).isoformat()]
    report = {
        "_writer": "lab-discovery", "asOf": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "lastBar": dt.datetime.fromtimestamp(U.last_t, dt.timezone.utc).isoformat(timespec="minutes") if U.last_t else None,
        "data": {s: len(U.days[s]) for s in U.bars},
        "waiting": {"minDays": MINE["minDays"], "earlyMinDays": EARLY["minDays"],
                    "listos": [sc for sc in U.scopes()
                               if len({d for s in U.syms(sc) for d in U.days[s]}) >= MINE["minDays"]],
                    "temprano": [sc for sc in U.scopes()
                                 if EARLY["minDays"] <= len({d for s in U.syms(sc) for d in U.days[s]}) < MINE["minDays"]]},
        "rules": {"mine": MINE, "early": EARLY, "judge": JUDGE, "exits": EXITS, "hold": HOLD, "cooldown": COOLDOWN},
        "lastMine": ledger.get("lastMine"),
        "testsThisRun": tests,
        "counts": dict(counts),
        "newThisRun": [row(e) for e in new],
        "edge": [row(e) for e in act if e["status"] == "edge"],
        "candidatos": [row(e) for e in act if e["status"] == "candidato"][:40],
        "cambios7d": [{"id": e["id"], "regla": describe(e["rule"]), **e["history"][-1]} for e in recent],
    }
    try:
        with open(os.path.join(ROOT, "live", "lab.json"), encoding="utf-8") as f:
            report["labRegistry"] = json.load(f).get("registry")
    except (OSError, ValueError):
        report["labRegistry"] = None
    if top is not None:
        top, expl = top
        report["topInSample"] = [{"regla": describe(t["rule"]), **{k: v for k, v in t.items() if k != "rule"}}
                                 for t in top]
        report["exploracion"] = [{"regla": describe(t["rule"]), "rule": t["rule"],
                                  **{k: v for k, v in t.items() if k != "rule"}} for t in expl]
    else:
        try:
            with open(REPORT, encoding="utf-8") as f:
                prev = json.load(f)
            report["topInSample"] = prev.get("topInSample", [])
            report["exploracion"] = prev.get("exploracion", [])
            report["testsThisRun"] = prev.get("testsThisRun")
        except (OSError, ValueError):
            report["topInSample"] = []
            report["exploracion"] = []
    if dry:
        print(json.dumps({k: report[k] for k in ("data", "waiting", "testsThisRun", "counts")}, indent=1))
        print(f"nuevas: {[describe(e['rule']) for e in new]}")
        return
    save(LEDGER, ledger)
    save(REPORT, report)
    print(f"discovery: {'minero en pausa' if top is None else str(tests) + ' pruebas'}, {len(new)} nuevas, estados {dict(counts)} -> live/discovery.json")


if __name__ == "__main__":
    main()
