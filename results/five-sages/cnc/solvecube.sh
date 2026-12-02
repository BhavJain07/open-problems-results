#!/bin/bash
# usage: solvecube.sh "<lits>" timeout   -> prints status line and time
CUBE="$1"; TO=$2; D=$(dirname "$0")
N=$(echo $CUBE | wc -w)
start=$(date +%s.%N 2>/dev/null || date +%s)
r=$( (echo "p cnf 430859 $((1963299+N))"; cat $D/body.cnf; for l in $CUBE; do echo "$l 0"; done) | timeout $TO $D/../tools/kissat -q 2>/dev/null | head -1)
echo "${r:-TIMEOUT}"
