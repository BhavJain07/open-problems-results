#!/bin/bash
# Rebuild and rerun the rigorous verifications. Needs the CAPD build in ../../three-body-kam/ext/capd-src/build.
set -e
cd "$(dirname "$0")/../src"
make cover design3
cd ../proof
nice ../src/cover < rossler.in   > rossler.out   # validation (Rossler a=b=0.2, c=5.7), about 30 s
nice ../src/cover < l96_chain.in > l96_chain.out # Lorenz-96 N=5 F=8 theorem, about 20 s
grep VERIFIED rossler.out l96_chain.out
# (optional) regenerate the h-sets non-rigorously:
# ../src/design3 10 2.1670e-7 2.1690e-7 3 3e-5 0 2e-5 0 8 2e-5 6e-5 < ../work/p_guess.txt > l96_chain.in
