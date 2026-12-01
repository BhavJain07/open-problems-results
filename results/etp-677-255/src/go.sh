#!/bin/bash
# usage: go.sh maxmodels timelimit -- spec args...
D=$(cd "$(dirname "$0")" && pwd)
mm=$1; tl=$2; shift 2
f=$(mktemp /tmp/e677spec.XXXXXX)
python3 "$D/spec.py" "$f" "$@" || exit 1
echo "ARGS $*"
"$D/m677" "$f" "$mm" "$tl"
rm -f "$f"
