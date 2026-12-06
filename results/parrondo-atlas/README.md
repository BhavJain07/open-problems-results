# Parrondo Atlas: can two losing bets add up to a winning one?

*Sci-Fi, Computed* · round-2 project · accent `#39f2a0` · preview port 5217

Inspired by the **Fottengill Process** (Lloyd Biggle, Jr., *Gypped*, 1956: "An early mention of the idea that energy can be derived from random noise."). The idea and default parameters come from the lab instrument `lab/fottengill-process` (its Parrondo engine, `src/engine/parrondo.ts`). We rewrote that maths in exact arithmetic and pushed it to a full, proved map of where the paradox happens.

**Headline.** We prove (by an exact certificate; to our knowledge no earlier proof exists) that the pattern **ABABB** is the optimal open-loop strategy for the classic Parrondo games, a fact Velleman–Wagon (2000) conjectured from searches up to period 12 and Dinis (2008) found numerically at ε = 0, using the belief-simplex reduction he introduced. Here ε is the amount subtracted from every coin's win probability (a = 1/2 − ε, p₁ = 1/10 − ε, p₂ = 3/4 − ε; often called the house edge). The proof holds for every ε up to 0.0936067181, including Velleman–Wagon's ε = 0.005: no strategy that chooses games without looking at the bankroll beats ABABB. ABABB wins only for ε < 0.0363944; on (0.0363944, 0.0936067181] it is the least-losing open-loop strategy, and no open-loop strategy wins. ABABB ceases to be optimal beyond ε× = 0.09360671814…, where ABABABB takes over (a crossover between two losing strategies). The ε = 1/200 case is formalised in Lean 4 (`formal/Formal/Parrondo/`, `decide +kernel`, axioms [propext, Classical.choice, Quot.sound]). The size of the paradox zone is certified to 15 digits: for modulus 3 a 50/50 mix rescues 0.122462% of losing pairs (about 1 in 817), and the zone peaks at modulus 4. Exact thresholds: the 50/50 mix wins until ε = 0.0131093…, the best random mix until √((37√185 − 503)/1352) = 0.0137176…, ABABB until 0.0363944…. Known results (Pyke 2003, Ethier–Lee 2009, Velleman–Wagon 2000/01, Dinis 2008) are credited; see `audit/AUDIT.md` and `audit2/AUDIT2.md` for the two audits and our responses.

**Paper:** `paper/main.pdf` (LaTeX source `paper/main.tex`, `paper/refs.bib`, figures from `paper/figures/make_figures.py`), Markdown version `PAPER.md`.

## What is here
- `research/`: Python package `parrondo`.
  - `games.py`: exact game definitions.
  - `derive.py`: the finder; writes `certs/`.
  - `volume.py`: exact integer box subdivision.
  - `arbvol.py`: rigorous Arb ball quadrature for V_M (M = 3..10).
  - `openloop.py`: finder for the open-loop Bellman certificates (Velleman–Wagon) and the ABABB/ABABABB crossover.
  - `check.py`: the independent checker.
  - `verify.py`: one command, writes `claims.json`.
  - `mc.py`: the pre-registered Monte Carlo.
  - `export.py`: writes the site data.
- `site/`: Vite + TypeScript static site. It has an interactive map of the paradox region (computed live from the proved formulas), live simulations, charts, and a Verified results section.
- `PAPER.md`: a paper-style note with the proofs, the claims table and references.

## Reproduce
```
cd research
uv run python -m parrondo.derive    # ~12 min, writes certs/ (incl. arbvol + openloop)
uv run python -m parrondo.verify    # ~40 s, 11/11 PASS, writes claims.json
uv run pytest                       # 2 tests (baseline + verify)
uv run python -m parrondo.export    # site/public/data/results.json
uv run python ../paper/figures/make_figures.py   # paper figures from certs
cd ../paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
cd ../site && pnpm install && pnpm build   # dist/ ~2.7 MB
```
`uv run python -m parrondo.mc --prereg` wrote `certs/prereg.json` before the simulation was run (it refuses to overwrite). It was committed together with the results, so we call the simulation pre-specified rather than pre-registered.

## Deploy (Vercel)
Root directory `projects/parrondo-atlas/site`, framework Vite, build `pnpm build`, output `dist`. Data is fetched via `import.meta.env.BASE_URL`, so the site also works under `/computed/parrondo-atlas/`. `og.png` is generated from the real hero with `node scripts/og.mjs http://localhost:5217/ public/og.png`.

## Credits
Games: J. M. R. Parrondo; G. P. Harmer & D. Abbott. Lab instrument: `lab/fottengill-process` (The Fottengill Process). Libraries: SymPy, NumPy, SciPy, python-flint (Arb), matplotlib, z3 (MIT), Vite, KaTeX, Fontsource.
