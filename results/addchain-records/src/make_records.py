"""Build RECORDS.md: per target, addchain v0.4.0 search cost, published/deployed costs, our verified cost."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "records_tools"))
from acc_eval import evaluate
from targets import exponents

R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
base = {}
for line in open(f"{R}/baseline/log.txt"):
    m = re.match(r"(\S+) .*cost: (\d+)", line)
    if m:
        base[m.group(1)] = int(m.group(2))
dep = json.load(open(f"{R}/records_raw/deployed.json"))

rows, wins = [], []
for name, (pk, kind, e) in exponents().items():
    if e < 4:
        continue
    fn = f"{R}/found/{name.replace('/', '__')}.acc"
    ours = None
    if os.path.exists(fn):
        lines = open(fn).read().splitlines()
        v, S, M = evaluate("\n".join(lines[1:]) + "\n")
        assert v == e
        ours = (S + M, S, M)
    prior = [("addchain 0.4.0 search", base[name])] + [(s, c) for s, c in dep.get(name, [])]
    best_prior = min(c for _, c in prior)
    who = ", ".join(f"{s} {c}" for s, c in prior)
    o = f"{ours[0]} ({ours[1]}S+{ours[2]}M)" if ours else "-"
    d = ours[0] - best_prior if ours else None
    ds = "" if d is None else (f"**{d:+d}**" if d < 0 else f"{d:+d}")
    rows.append(f"| {name} | {kind.split(',')[0]} | {who} | {best_prior} | {o} | {ds} |")
    if d is not None and d < 0:
        wins.append((name, best_prior, ours[0], [s for s, c in prior if c == best_prior]))

out = ["# Addition-chain costs: prior vs. found (cost = squarings + multiplications)", "",
       "Prior sources: `addchain search` v0.4.0 run locally (baseline/), Brian Smith's hand-optimised chains",
       "(re-evaluated from his page; used verbatim by curve25519-dalek, BoringSSL, Go crypto/internal/nistec, ring),",
       "gnark-crypto `element_exp.go` (addchain-generated, deployed), blst `*-addchain.h`, Constantine `*_sqrt.nim`",
       "(re-evaluated by src/records_tools/nim_chain_eval.py). Libraries checked that use no fixed chain for these",
       "exponents: RustCrypto ed448-goldilocks (plain square-and-multiply), RustCrypto p256 / k256 and Plonky3",
       "(GCD-based inversion), Constantine inversion (GCD).",
       "The addchain results page (ext/addchain_results.md) lists as best known: 25519 field 265, P-256 field 266,",
       "P-384 field 396, secp256k1 field 269 (all for p-3, the 'inverse squared' variant, not tabulated below), and",
       "scalar inversion 25519 284 (addchain itself 283), P-256 292, P-384 433, secp256k1 290.", "",
       "Every 'found' chain re-evaluated by an independent acc evaluator and by `addchain eval`.", "",
       "| target | exponent | prior (source cost) | best prior | found | delta |", "|---|---|---|---|---|---|"] + rows
out += ["", f"Strict improvements over the best prior cost: {len(wins)}", ""]
for w in wins:
    out.append(f"- {w[0]}: {w[1]} -> {w[2]} (prior best by {', '.join(w[3])})")
open(f"{R}/RECORDS.md", "w").write("\n".join(out) + "\n")
print("\n".join(out[-len(wins) - 2:]))
