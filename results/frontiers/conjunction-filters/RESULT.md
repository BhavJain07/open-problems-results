# RESULT: soundness of conjunction pre-filters under SGP4

## Status
- Complete for the apogee/perigee filter.
- Survey plus certified counterexamples for the orbit-path filter; see `results/op_survey.csv` and the OP section of the paper.
- Time filter: not treated.

Paper: `paper/main.pdf`, also copied to `~/Downloads/New results (drafts)/conjunction-filters.pdf`.

## What is proved in Lean
Lean 4.36 + Mathlib, `formal/Formal/Conjunction/`, 575 lines. No `sorry`; only the axioms `propext`, `Classical.choice` and `Quot.sound` are used (see `results/lean_axioms.txt`).

1. **`Apsides.lean`**
   - `apsides_sound`: the padded apogee/perigee filter is sound for every trajectory whose radius stays within δₖ of its nominal band, when pad ≥ δ₁+δ₂.
   - `apsides_pad_sharp`: no smaller pad is sound.
2. **`SGP4Envelope.lean`**: SGP4's radius formula transcribed exactly from Vallado's reference code.
   - `sinu_sq_add_cosu_sq`: SGP4's (sin u, cos u) is a unit vector for *every* E, so Kepler's equation is not needed.
   - `mrt_envelope`: closed-form two-sided radius envelope from bounds on a_m and on the eccentricity.
   - `el_le`: the J3 `aycof` term raises the eccentricity by at most |aycof|/(a_m(1−e_m²)).
   - `position_norm_envelope`: the TEME position norm lies in RE·[rmin, rmax] for all angles.
3. **`Sound.lean`**
   - `sgp4_apsides_sound`: a provably sound apogee/perigee filter for near-Earth SGP4, with no empirical pad.
4. **`Instances.lean`**: exact-arithmetic proofs that the TLE-mean-motion (K) filter rejects two real pairs. These hold for every pad below 85.2 km and below 46.7 km respectively, and for any μ ∈ [398600, 398601].

## What is certified by interval arithmetic
The interval SGP4 port (`src/sgp4_iv.py`) uses mpmath at 120 bits, exact TLE decimals and an interval-Newton Kepler step. It matches the C++ SGP4 to 6e-9 km.

The certified counterexamples have these properties:
- window: 2026-12-12 00:00 UTC + 7 d; screening distance D = 5 km;
- miss: an upper bound on the SGP4 distance at a rational time;
- breaking pad: the filter rejects the pair for every pad below this value.

| pair | miss (km) | breaking pad (km) |
|---|---|---|
| ONEWEB-0577 / QIANFAN-203 | ≤ 4.4158 | K 85.22, B 85.29, O0 60.01 |
| KANOPUS-V 5 / STARLINK-38010 | ≤ 3.1608 | K 46.79, Mw (drag-projected HCR) **35.71** > 30 km STK/Woodburn default, O0 29.62 |
| TIANHUI 2-02A / IXPE | ≤ 4.2628 | B 13.98, Mw 13.58, K 4.57 |
| YAOGAN-8 / ONEWEB-0704 | ≤ 4.3419 | O0 (osculating, Woodburn's failing convention) **23.20** > 20 km Alfano–Finkleman pad |
| YAOGAN-10 / ASTROSAT | ≤ 2.0480 | B 7.08, Mw 7.01 |
| KUIPER-00221 / FENGYUN 1C DEB | ≤ 4.1355 | 30-min sampled SGP4 envelope **7.48** > 5 km pad (cf. Srinivas et al. 2026) |
| GEESAT-1 06 / FENGYUN 1C DEB | ≤ 2.7830 | 30-min sampled envelope 6.31 |

In the TIANHUI 2-02A / IXPE pair both objects have negligible drag (Δa_m < 0.5 km over the week). Its failure is purely from the J2/J3 periodic terms.

The JSON records are in `results/cert_*.json`. Each holds the full TLEs, t*, and the position enclosures.

## Orbit-path filter

The idealised filter rejects when MOID > D + pad.

**Certified.**
- PODSAT / HULIANWANG DIGUI-110: miss ≤ 4.8802 km.
  - The mean-element MOIDs at window start, middle and end all exceed 115.0 km.
  - Woodburn's OP configuration (30 km pad) therefore fails for any pad < 110 km.
- QIANFAN-46 / FY-1C DEB: miss ≤ 1.1132 km. The TLE-epoch MOID exceeds 410.5 km, so the breaking pad is 405.5 km.
- TIANHUI 2-02A / IXPE (miss ≤ 4.2628 km) and TIANHUI 2-02B / IXPE (miss ≤ 4.6786 km):
  - the MOID of the SGP4 mean ellipses taken *at the approach time itself* exceeds 19.5 km and 20.0 km respectively;
  - so a snapshot OP filter needs a pad > 14.5 km and > 15.0 km;
  - these quiet objects fail both the AP and the OP filter.

**Survey (float, pairs).** Wrongly rejected pairs at pads 0 / 5 / 10 / 20 / 30 / 50 km:
- K: 43,606 / 9,057 / 6,599 / 4,020 / 2,611 / 1,211; max breaking pad 406 km.
- M3: 54,171 / 9,361 / 599 / 194 / 95 / 31; max 110 km.
- Snapshot at TCA (Mt): about 19 km needed (max 18.96).

## Catalog survey
Not certified; lower bounds from a sampled search.

**Data.** CelesTrak GP snapshot 2026-12-11 23:38 UTC: groups active + 4 debris groups, 17,681 near-Earth objects. The 7-day search at 5 s steps found 684,906 SGP4 approaches below 5 km among 292,657 pairs.

**Breaking pads of the classical filter.**
- Wrong rejections, by convention, at pad 0 / 10 / 30 km:
  - K: 11,994 / 1,792 / 618
  - B: 62,174 / 2,077 / 601
  - O0: 10,261 / 1,124 / 174
  - Mw: 52,164 / 67 / 2
- Maximum breaking pad by convention: K 85.2, B 85.3, M0 76.1, O0 74.2, Mw 35.7 km.

**Sound envelope filter (Theorem `sgp4_apsides_sound`).**
- 0 false negatives on all 684,906 approaches; the closest call has envelope gap 8.5 km below D.
- It rejects **69.08%** of all 1.563e8 pairs.
- The unsound classical K filter rejects 66.40% at a 20 km pad and 64.14% at 30 km.
- A uniform pad large enough to avoid the certified K counterexample (≥ 85.2 km) rejects only ~53%.
- **Conclusion: the provably sound filter is strictly better than every fixed pad.**

## Novelty (details in STATUS_CHECK.md)
- Known: the filters miss conjunctions without pads (Woodburn 2009, Alfano–Finkleman 2014, Rivero 2023).
- The SGP4 radius-envelope algebra exists unproved in `Kyrtap1309/keepout` (GitHub, Nov 2026).
- `exaspec/leanexe` proves the Kepler-level filters in Lean and explicitly lacks the SGP4 bound.
- New here:
  - the machine-checked SGP4 envelope;
  - the sound filter;
  - the sharp-pad theorem;
  - interval-certified real-catalog counterexamples beating the published 5/20/30 km pads;
  - the pruning comparison.
- **Novelty confidence: ~60–65% for the package; low (~5–25%) for the individual qualitative findings.** Race risk is high (`leanexe`).

## Caveats
- SGP4 is the reference model, not the truth. Several large counterexamples involve bad SGP4 extrapolation of orbit-raising objects (negative B*), which is still what SGP4-based screening computes.
- The trusted base outside Lean:
  - the hand transcription of the SGP4 formulas (validated numerically);
  - the mpmath interval arithmetic;
  - the per-object window bounds (A_min, A_max, E_max).
- Coverage limits:
  - near-Earth SGP4 only;
  - the time filter is not treated;
  - an orbit-path / time filter that is sound for SGP4 needs a 3D SGP4-vs-Kepler deviation bound (future work).

## Reproduce
```
cd src
nice -n 15 ../.venv/bin/python screen.py 7 ../results/conj7.csv          # ~25 min
awk -F, 'NR==1 || ($6<600 && $4<5)' ../results/conj7.csv > ../results/conj7_5km.csv
nice -n 15 ../.venv/bin/python survey_ap.py ../results/conj7_5km.csv ../results/ap_survey.csv
nice -n 15 ../.venv/bin/python envelope.py ../results/envelope.csv && ../.venv/bin/python envelope_eval.py
nice -n 15 ../.venv/bin/python certify.py 43876 69727 355596.8971
nice -n 15 ../.venv/bin/python cert_sampled.py 67147 31180 42661.3662 30
cd ./formal && lake env lean Formal/Conjunction/SGP4Envelope.lean
```
