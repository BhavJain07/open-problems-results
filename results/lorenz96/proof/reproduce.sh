#!/bin/bash
# Rebuild and rerun the rigorous verifications. Needs the CAPD build in ../../three-body-kam/ext/capd-src/build.
set -e
cd "$(dirname "$0")/../src"
make cover design3 design4
cd ../proof
nice ../src/cover < rossler.in   > rossler.out   # validation (Rossler a=b=0.2, c=5.7), about 30 s
nice ../src/cover < l96_chain.in > l96_chain.out # Lorenz-96 N=5 F=8 theorem, about 20 s
nice ../src/cover < l96_chain_par8.in > l96_chain_par8.out # same sets, F as an extended variable with F in [8,8]
grep VERIFIED rossler.out l96_chain.out l96_chain_par8.out
# parameter interval (Theorem 2.2): several hours, see reproduce_param.sh
# (optional) regenerate the h-sets non-rigorously:
# ../src/design3 10 2.1670e-7 2.1690e-7 3 3e-5 0 2e-5 0 8 2e-5 6e-5 < ../work/p_guess.txt > l96_chain.in
#   (then append the line "half 2" to enable the half-step check P(N_i) cap N_j = empty)
# and the parameter sweep: see the table of tags and geometries in RESULT.md (src/sweep.py with SWEEP_GEOM, DESIGN_DSCALE)
