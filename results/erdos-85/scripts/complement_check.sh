#!/bin/bash
# usage: complement_check.sh base.cnf cubes.txt outfile
# Checks that base.cnf AND (negation of every cube) is UNSAT, with a DRAT proof checked by drat-trim.
# This certifies that the cube list covers every solution of base.cnf.
D=$(cd $(dirname $0)/..; pwd); T=$(mktemp -d /tmp/e85x.XXXX)
hdr=$(grep -m1 '^p cnf' $1); nv=$(echo $hdr | cut -d' ' -f3); nc=$(echo $hdr | cut -d' ' -f4); NQ=$(grep -vc '^c' $2)
{ echo "p cnf $nv $((nc+NQ))"; grep -v '^[pc]' $1; grep -v '^c' $2 | awk '{s=""; for(i=1;i<NF;i++) s=s (-$i) " "; print s "0"}'; } > $T/f.cnf
s=$(date +%s); $D/tools/kissat/build/kissat -q $T/f.cnf $T/p.drat > /dev/null; r=$?; e=$(( $(date +%s)-s ))
chk=""
if [ $r = 20 ]; then $D/tools/drat-trim/drat-trim $T/f.cnf $T/p.drat -t 20000 | tr -d '\r' | grep -q '^s VERIFIED' && chk=VERIFIED || chk=NOTVERIFIED; fi
echo "complement $(basename $1) $(basename $2) exit=$r ${e}s $chk" >> $3
rm -rf $T
