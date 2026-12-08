#!/bin/bash
# Rerun the rigorous verification of every parameter subinterval of Theorem 2.2 (F in [F-, F+]) from the stored
# input files proof/param/*.in, and check that the verified subintervals tile the interval.
# About 20 s per subinterval on one core; set JOBS=2 (or more) to run in parallel. Needs the CAPD build (see reproduce.sh).
# The outputs are written to proof/param_rerun/ and compared there; the stored outputs in proof/param/ are not touched.
set -e
cd "$(dirname "$0")/../src"
make cover
cd ../proof
mkdir -p param_rerun
ls param/*.in | grep -v _failed | xargs -P "${JOBS:-1}" -I{} sh -c 'b=$(basename {} .in); nice ../src/cover < {} > param_rerun/$b.out; cp {} param_rerun/$b.in'
python3 ../src/check_param.py param_rerun
