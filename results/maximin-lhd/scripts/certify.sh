#!/bin/bash
# usage: certify.sh n D   -> proves "no k=3 LHD with squared-L2 min distance >= D" (monolithic,
# --refl symmetry breaking), streaming binary LRAT from CaDiCaL into cake_lpr through a FIFO.
cd "$(dirname "$0")/.."
T=../five-sages/tools; n=$1; D=$2
W=work/cert_n${n}_D${D}; mkdir -p $W
python3 scripts/gen3.py $n $D --refl -o $W/F.cnf 2> $W/gen.log
h=$(shasum -a 256 $W/F.cnf | cut -d' ' -f1)
rm -f $W/p.fifo; mkfifo $W/p.fifo
nice -n 10 $T/cake_lpr $W/F.cnf $W/p.fifo > $W/cake.out 2>&1 & cp=$!
/usr/bin/time -p nice -n 10 $T/cadical -q --lrat --binary=true $W/F.cnf $W/p.fifo > $W/cad.out 2> $W/cad.time
wait $cp
echo "n=$n D=$D cnf_sha256=$h | $(grep '^s' $W/cad.out) | cake: $(grep -o 's VERIFIED UNSAT' $W/cake.out || echo FAIL) | cadical_user=$(grep user $W/cad.time | awk '{print $2}')s" | tee -a logs/certify.log
rm -f $W/p.fifo
