"""Decide feasibility of N boxes with CP-SAT. Prints one JSON line."""
import sys, json, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plp import build_cpsat, check_packing, positions
from ortools.sat.python import cp_model


def solve(L, W, l, w, N, tlim, workers, barnes=True, log=False):
    t0 = time.time()
    m, x, boxes = build_cpsat(L, W, l, w, N, barnes=barnes)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tlim
    s.parameters.num_workers = workers
    s.parameters.log_search_progress = log
    st = s.Solve(m)
    res = dict(L=L, W=W, l=l, w=w, N=N, status=s.StatusName(st),
               time=round(time.time() - t0, 2), nvars=len(boxes))
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        rects = [boxes[k] for k in range(len(boxes)) if s.Value(x[k])]
        res["count"] = check_packing(L, W, l, w, rects)
        res["packing"] = rects
    return res


if __name__ == "__main__":
    L, W, l, w, N = map(int, sys.argv[1:6])
    tlim = float(sys.argv[6]) if len(sys.argv) > 6 else 60
    workers = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    log = len(sys.argv) > 8 and sys.argv[8] == "log"
    print(json.dumps(solve(L, W, l, w, N, tlim, workers, log=log)))
