"""Run tilebb over a list of (L,W,l,w,N) jobs, 2 at a time under nice; append JSON lines.

usage: batch.py jobs.tsv out.jsonl node_limit memo_log2 [workers]
jobs.tsv: L W l w N tag   (whitespace separated, '#' comments)
Skips jobs already present in out.jsonl with a definite status.
SAT answers are re-checked by an independent overlap checker before being recorded.
"""
import sys, json, subprocess, os
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, "..", "bin", "tilebb")


def check(L, W, l, w, rects):
    for (x, y, dx, dy) in rects:
        assert (dx, dy) in ((l, w), (w, l))
        assert 0 <= x and x + dx <= L and 0 <= y and y + dy <= W
    rs = sorted(rects)
    for a in range(len(rs)):
        xa, ya, ka, ha = rs[a]
        for b in range(a + 1, len(rs)):
            xb, yb, kb, hb = rs[b]
            if xb >= xa + ka:
                break
            if ya < yb + hb and yb < ya + ha:
                raise AssertionError("overlap")
    return len(rects)


def run(job, node_limit, mlog):
    L, W, l, w, N, tag = job
    out = subprocess.run(["nice", "-n", "10", BIN, str(L), str(W), str(l), str(w), str(N), str(mlog), str(node_limit)],
                         capture_output=True, text=True).stdout.split("\n")
    head = out[0].split()
    res = dict(L=L, W=W, l=l, w=w, N=N, tag=tag, status=head[0])
    for kv in head[1:]:
        if "=" in kv:
            k, v = kv.split("=")
            if k in ("B", "nodes", "stored"):
                res[k] = int(v)
            elif k == "cpu":
                res[k] = float(v)
    if res["status"] == "SAT":
        nb = int(out[1].split()[1])
        rects = [tuple(map(int, out[2 + i].split())) for i in range(nb)]
        # tilebb may run transposed only with -t; batch never uses -t
        cnt = check(L, W, l, w, rects)
        res["count"] = cnt
        res["checked"] = cnt >= N
        res["packing"] = rects
    return res


def main():
    jobs_f, out_f, node_limit, mlog = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    done = set()
    if os.path.exists(out_f):
        for line in open(out_f):
            r = json.loads(line)
            if r["status"] in ("SAT", "UNSAT") or r.get("nodes", 0) >= node_limit:
                done.add((r["L"], r["W"], r["l"], r["w"], r["N"]))
    jobs = []
    for line in open(jobs_f):
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        j = tuple(map(int, p[:5])) + (p[5] if len(p) > 5 else "",)
        if j[:5] not in done:
            jobs.append(j)
    print(len(jobs), "jobs", flush=True)
    with open(out_f, "a") as f, ThreadPoolExecutor(workers) as ex:
        for res in ex.map(lambda j: run(j, node_limit, mlog), jobs):
            f.write(json.dumps(res) + "\n"); f.flush()
            print(res["L"], res["W"], res["l"], res["w"], res["N"], res["status"], res.get("nodes"), res.get("cpu"), flush=True)


if __name__ == "__main__":
    main()
