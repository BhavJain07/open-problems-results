#!/bin/bash
# Certify one s=1 m-vector case of n=49 end to end.
#  1. try kissat directly with a DRAT proof (time limit $2 s); if UNSAT, check with drat-trim.
#  2. otherwise: lookahead-cube (depth $3), certify cube coverage (complement check with DRAT),
#     and solve + DRAT-check every leaf.
# usage: case49.sh mvec direct_tl depth
cd $(dirname $0)/..
m=$1; TL=${2:-300}; DEP=${3:-10}
O=results/cert49/$m; S=results/cert49/summary.txt
mkdir -p $O; grep -q "^$m " $S 2>/dev/null && exit 0
CNF=/tmp/e85k_$m.cnf
tools/venv/bin/python scripts/gen49.py --mvec $m --sym -o $CNF 2>/dev/null
ch=$(shasum -a 256 $CNF | cut -c1-64)
T=$(mktemp -d /tmp/e85d.XXXX)
s=$(date +%s); tools/kissat/build/kissat -q --time=$TL $CNF $T/p.drat > $T/out; r=$?; e=$(( $(date +%s)-s ))
if [ $r = 20 ]; then
  sz=$(du -k $T/p.drat | cut -f1); ph=$(shasum -a 256 $T/p.drat | cut -c1-64)
  v=$(tools/drat-trim/drat-trim $CNF $T/p.drat -t 50000 | tr -d "\r" | grep "^s ")
  echo "$m DIRECT exit=$r solve=${e}s cnf_sha256=$ch proof=${sz}KB proof_sha256=$ph $v" >> $S
  rm -rf $T $CNF; exit 0
fi
if [ $r = 10 ]; then cp $T/out $O/SAT_model.out; echo "$m SAT!!! cnf_sha256=$ch" >> $S; rm -rf $T $CNF; exit 0; fi
rm -rf $T
echo " 0" > $O/root.txt
tools/venv/bin/python scripts/lacube.py $CNF $O/root.txt 0 --depth $DEP --maxcand 300 > $O/leaves.txt 2> $O/lacube.log
: > $O/complement.txt
bash scripts/complement_check.sh $CNF $O/leaves.txt $O/complement.txt
N=$(grep -vc '^c' $O/leaves.txt); : > $O/results.txt
for i in $(seq 0 $((N-1))); do bash scripts/run_cube.sh $CNF $O/leaves.txt $i 3600 $O 1; done
nv=$(grep -c " VERIFIED" $O/results.txt); nsat=$(grep -c "^[0-9]* 10 " $O/results.txt)
echo "$m CNC cnf_sha256=$ch leaves=$N verified=$nv sat=$nsat complement=[$(cat $O/complement.txt)]" >> $S
rm -f $CNF
