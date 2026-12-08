#!/bin/sh
# Polite sequential download of NIST-JANAF text tables (one request at a time, 0.3 s gap).
cd "$(dirname "$0")/../data"
while read id; do
  [ -s janaf/$id.txt ] && continue
  curl -s -m 30 -A "thermo-consistency-research (polite, sequential)" "https://janaf.nist.gov/tables/$id.txt" -o janaf/$id.txt
  sleep 0.3
done < ids.txt
