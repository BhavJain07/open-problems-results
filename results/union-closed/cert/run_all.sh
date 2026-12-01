#!/bin/sh
# Re-run every certificate check.  Exit code 0 iff all pass.
set -e
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
$PY cert/verify_ks.py                         | tee logs/verify_ks.log
$PY cert/verify_ms.py                         | tee logs/verify_ms_headline.log   # c0 = 0.3828852595
UC_C0=95721/250000 UC_DELTA=1/1000000 $PY cert/verify_ms.py | tee logs/verify_ms_0.382884.log
$PY cert/sanity_grid.py                       | tee logs/sanity_grid.log
echo "ALL CERTIFICATE CHECKS PASSED"
