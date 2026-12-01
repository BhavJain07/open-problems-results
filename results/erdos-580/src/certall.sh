#!/bin/bash
# certall.sh M : certify all trees on M vertices (PAR parallel), append to runs/cert_m$M.jsonl
M=$1; D=$(cd "$(dirname "$0")/.." && pwd)
cut -d' ' -f1 $D/runs/trees$M.txt | xargs -P ${PAR:-3} -I{} bash -c "$D/src/certify.sh $M {} >> $D/runs/cert_m$M.jsonl"
