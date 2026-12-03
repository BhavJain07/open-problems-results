DONE (round 3: paper revision after audit)

Revised after the adversarial audit (audit/AUDIT.md + "Response to audit"). `cd research && uv run python -m parrondo.verify`: 11/11 PASS in ~40 s (1 thread); pytest 2/2. Paper: paper/main.pdf (13 pages). External-review revision: ε defined as the shift of every coin, least-losing framing, explicit theorem over infinite open-loop strategies, Lean scope + trust base, OUTREACH.md draft.

Claims:
- baseline_harmer_abbott: PROVED (reproduction of HA 1999 / PHA 2000)
- ring_current_region: PROVED (classical; telescoping proof all M; symbolic M=2..10)
- eps_thresholds: PROVED (mix 0.0131093 [cubic implicit in Pyke 2003], AAB/AABB/ABB/ABABB thresholds, best mix sqrt((37 sqrt185 - 503)/1352); degree-bound identity check)
- optimal_gamma: PROVED (corollary of Ethier-Lee 2009)
- fair_plus_fair_wins: PROVED (Pyke 2003 Thm 4.1; alternative artanh proof; SMT M=3..8)
- periodic_optimum: CERTIFIED (exact confirmation of Velleman-Wagon period<=12 search)
- openloop_optimum: CERTIFIED (first rigorous proof of Dinis 2008's numerical finding: ABABB optimal over all open-loop strategies for eps in [0, 0.0936067181]; ABABABB on [0.0936067182, 0.1]; ABABB ceases to be optimal beyond 0.09360671814; no open-loop win for eps > 0.0363944. Audit 2: CONFIRMED WITH CAVEATS, addressed)
- region_volume: CERTIFIED (Arb: V3..V10 to 15 digits; peak at M=4)
- region_volume_any_gamma: CERTIFIED (box brackets, loose any-gamma bracket)
- no_paradox_cases: NEGATIVE (M=2 random mixtures only + periodic counterexample; AB never; 0.122462%)
- monte_carlo: MEASURED (pre-specified)
