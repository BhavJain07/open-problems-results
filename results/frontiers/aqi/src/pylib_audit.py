"""python-aqi 1.1.0 and aqicalc 0.0.8.1 against the exact reference semantics.
Run with the project .venv:  .venv/bin/python -I src/pylib_audit.py"""
import os, sys, collections
from fractions import Fraction as F
from decimal import Decimal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aqi_exact import *
import aqi
from aqi.algos.epa import EPA_2024
from aqi.algos.mep import MEP_2012, MEP_2026
from aqi.exceptions import OutOfRangeError, NotApplicableError
import aqicalc.algos.epa as ac_epa
import aqicalc.algos.cpcb as ac_cpcb
import aqicalc.algos.mep as ac_mep

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = open(os.path.join(ROOT, "work", "pylib_audit.txt"), "w")


def p(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.write(s + "\n")


def dstr(c):
    return str(Decimal(c.numerator) / Decimal(c.denominator))


def run(fn):
    try:
        r = fn()
        return int(r) if r is not None and str(r).lstrip("-").isdigit() else r
    except (OutOfRangeError, NotApplicableError) as e:
        return type(e).__name__
    except Exception as e:
        return "EXC:" + type(e).__name__


# ------------------------------------------------------------- python-aqi EPA_2024
p("== python-aqi 1.1.0, EPA_2024 vs App. G (half-up, TAD rules) ==")
epa = EPA_2024()
PA = {"O3_8h": aqi.POLLUTANT_O3_8H, "O3_1h": aqi.POLLUTANT_O3_1H, "PM25": aqi.POLLUTANT_PM25,
      "PM10": aqi.POLLUTANT_PM10, "CO": aqi.POLLUTANT_CO_8H, "NO2": aqi.POLLUTANT_NO2_1H,
      "SO2_1h": aqi.POLLUTANT_SO2_1H}
RANGE = {"O3_8h": (0, F(1, 4), F(1, 1000)), "O3_1h": (F(1, 8), F(6, 10), F(1, 1000)),
         "PM25": (0, F(3254, 10), F(1, 10)), "PM10": (0, 604, F(1)), "CO": (0, F(504, 10), F(1, 10)),
         "NO2": (0, 2049, F(1)), "SO2_1h": (0, 1004, F(1))}
for pol, (lo, hi, q) in RANGE.items():
    kinds = collections.Counter()
    ex = collections.defaultdict(list)
    for c in grid(lo, hi, q):
        if pol == "SO2_1h":
            reg = us_so2(c)
        elif pol == "O3_8h" and c > F(1, 5):
            reg = "undefined"
        else:
            reg = us_index(pol, c)
        lib = run(lambda: epa.iaqi(PA[pol], dstr(c)))
        if lib == reg or (reg == "undefined" and lib in ("OutOfRangeError", "NotApplicableError")):
            continue
        if isinstance(lib, int) and isinstance(reg, int):
            v = us_raw(pol, c)[0] if pol != "SO2_1h" or c < 305 else None
            k = "tie: half-even" if v is not None and is_tie(v) else (
                "SO2 1-h >= 305 computed on 24-h rows" if pol == "SO2_1h" else "numeric")
            if us_category(lib) != us_category(reg):
                k += " [category differs]"
        else:
            k = f"lib={lib} reg={reg}"
        kinds[k] += 1
        if len(ex[k]) < 5:
            ex[k].append((dstr(c), reg, lib))
    p(f"  {pol:7s} " + ("agrees on the whole grid" if not kinds else
                        "; ".join(f"{k}: {n} e.g. {ex[k]}" for k, n in kinds.items())))

# ------------------------------------------------------------- python-aqi MEP vs HJ 633
p("\n== python-aqi MEP_2012 / MEP_2026 vs HJ 633-2012 / HJ 633-2026 (exact, ceil) ==")
MP = {"SO2_24h": aqi.POLLUTANT_SO2_24H, "SO2_1h": aqi.POLLUTANT_SO2_1H, "NO2_24h": aqi.POLLUTANT_NO2_24H,
      "NO2_1h": aqi.POLLUTANT_NO2_1H, "CO_24h": aqi.POLLUTANT_CO_24H, "CO_1h": aqi.POLLUTANT_CO_1H,
      "O3_8h": aqi.POLLUTANT_O3_8H, "O3_1h": aqi.POLLUTANT_O3_1H, "PM10": aqi.POLLUTANT_PM10,
      "PM25": aqi.POLLUTANT_PM25}
for ver, algo in ((2012, MEP_2012()), (2026, MEP_2026())):
    tot = bad = 0
    exs = []
    for pol, lim in (CN2026 if ver == 2026 else CN2012).items():
        top = lim[-1] + (300 if pol in ("SO2_1h", "O3_8h") else 0)
        q = F(1, 20) if pol.startswith("CO") else F(1, 2)
        for c in grid(0, top, q):
            tot += 1
            reg = cn_iaqi(pol, c, ver)
            lib = run(lambda: algo.iaqi(MP[pol], dstr(c)))
            if reg is None and lib in ("OutOfRangeError", "NotApplicableError"):
                continue
            if lib != reg:
                bad += 1
                if len(exs) < 6:
                    exs.append((pol, dstr(c), reg, lib))
    p(f"  HJ 633-{ver}: {tot} points, {bad} disagreements {exs}")

# ------------------------------------------------------------- aqicalc
p("\n== aqicalc 0.0.8.1 (ambeelabs fork) ==")
ce = ac_epa.AQI()
from aqicalc import constants as K
flips = collections.Counter()
exs = collections.defaultdict(list)
for pol, kp in (("PM25", K.POLLUTANT_PM25), ("O3_8h", K.POLLUTANT_O3_8H)):
    lo, hi, q = RANGE[pol]
    for c in grid(lo, min(hi, F(500)), q):
        if pol == "O3_8h" and c > F(1, 5):
            continue
        reg = us_index(pol, c)
        lib = ce.iaqi(kp, dstr(c))
        try:
            lib = int(lib)
        except Exception:
            continue
        if lib != reg and us_category(lib) != us_category(reg):
            flips[pol] += 1
            if len(exs[pol]) < 3 or c in (F(10), F(58, 1000)):
                exs[pol].append((dstr(c), reg, us_category(reg), lib, us_category(lib)))
for pol in flips:
    p(f"  EPA {pol}: category differs from 2024 App. G at {flips[pol]} grid points, e.g. {exs[pol]}")

cc = ac_cpcb.AQI()
p("  CPCB: sample values (aqicalc vs CPCB table Eq.1 / CPCB calculator .xls):")
for pol, kp, vals in (("PM25", K.POLLUTANT_PM25, ["30.5", "45", "60.5", "250", "251", "300", "400", "999"]),
                      ("PM10", K.POLLUTANT_PM10, ["50.5", "431", "500", "800"]),
                      ("O3", K.POLLUTANT_O3_8H, ["50.5", "749", "800"])):
    for v in vals:
        lib = cc.iaqi(kp, v)
        x = cpcb_xls(pol, v)
        t = in_table_eq1(pol, v)
        p(f"    {pol} {v:>5s}: aqicalc -> {lib!r}  ({in_category(int(lib)) if str(lib).isdigit() else '-'})"
          f" | xls {float(x):.2f} ({in_category(round_half_up(x))}) | table-Eq1 "
          f"{'gap' if t is None else f'{float(t):.2f}'}; rows containing: {in_rows_containing(pol, v)}")
lib = cc.aqi([(K.POLLUTANT_PM25, "30.5"), (K.POLLUTANT_PM10, "40")])
p(f"    aqi([PM2.5 30.5, PM10 40]) -> {lib!r}  (a concentration string returned as an index)")
OUT.close()
