"""Driver for F4: DOJ plan checks + exact minimum out-swing rooms under each reading."""
import sys, json, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from f4_toilet_room import *

def min_room_out(O, K, cvals=(16, 17, 18), maxdim=110, **kw):
    pairs = sorted((Wv * Dv, Wv, Dv) for Wv in range(60, maxdim + 1) for Dv in range(60, maxdim + 1))
    for area, Wv, Dv in pairs:
        for cv in cvals:
            r = check(Wv, Dv, O, K, "out", cfix=cv, **kw)
            if r[0] == "sat":
                return dict(W=Wv, D=Dv, area_ft2=round(area / 144, 3), c=cv, cfg=r[1], vals=r[2])
    return None

if __name__ == "__main__":
    out = {}
    wcs = {"floor28": (7, 28), "wallhung24": (7, 24)}
    for wname, wc in wcs.items():
        for O in ("perm", "strict"):
            for K in (False, True):
                t = time.time()
                r = min_room_out(O, K, wc=wc)
                key = f"minout_{wname}_{O}_closerlatch{K}"
                out[key] = r
                print(key, r and (r["W"], r["D"], r["area_ft2"], r["c"], r["cfg"], r["vals"]), f"[{time.time()-t:.0f}s]", flush=True)
        # DOJ plan 1B (7'0" x 5'0", out-swing) in both orientations
        for (Wv, Dv) in [(84, 60), (60, 84)]:
            for O in ("perm", "strict"):
                for K in (False, True):
                    rs = [check(Wv, Dv, O, K, "out", cfix=cv, wc=wc)[0] for cv in (16, 17, 18)]
                    out[f"doj1B_{wname}_{Wv}x{Dv}_{O}_{K}"] = rs
                    print(f"DOJ 1B {wname} {Wv}x{Dv} O={O} K={K}:", rs, flush=True)
    json.dump(out, open(__file__.rsplit('/', 2)[0] + "/data/f4_out.json", "w"), indent=1, default=str)
