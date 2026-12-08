#!/bin/zsh
# Stream all federal Acts: download EN+FR XML, align, delete XML (core 7 instruments are kept in data/).
cd ./lean-frontiers/canada-bilingual
B=https://raw.githubusercontent.com/justicecanada/laws-lois-xml/main
mkdir -p work/all tmpdl/eng tmpdl/fra
while read c; do
  [[ -s work/all/$c.jsonl ]] && continue
  curl -sfL -o tmpdl/eng/$c.xml $B/eng/acts/$c.xml || { echo "dlfail $c"; continue; }
  curl -sfL -o tmpdl/fra/$c.xml $B/fra/lois/$c.xml || { echo "dlfail-fr $c"; rm -f tmpdl/eng/$c.xml; continue; }
  python3 -I src/align.py tmpdl/eng/$c.xml tmpdl/fra/$c.xml work/all/$c.jsonl $c > work/all/$c.stats 2>work/all/$c.err || echo "alignfail $c"
  rm -f tmpdl/eng/$c.xml tmpdl/fra/$c.xml
done < work/all_acts.txt
echo DONE
