#!/bin/bash
# usage: fetch.sh NAME URL  -> downloads to /tmp/sweep_dl/NAME.raw, strips to sources/sweep/NAME.txt
set -u
N="$1"; U="$2"
D=/tmp/sweep_dl; S=./lean-frontiers/election-deadlines/sources/sweep
T=./lean-frontiers/election-deadlines/src/sweep_tools/strip.py
curl -sL --max-time 40 --max-filesize 20000000 -A "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36" -o "$D/$N.raw" -w "%{http_code} %{size_download} %{content_type}\n" "$U"
if file "$D/$N.raw" | grep -q PDF; then pdftotext -layout "$D/$N.raw" "$S/$N.txt" 2>/dev/null; else python3 -I "$T" "$D/$N.raw" "$S/$N.txt" >/dev/null; fi
{ echo "SOURCE URL: $U"; echo "RETRIEVED: 2026-12-12"; cat "$S/$N.txt"; } > "$S/$N.tmp" && mv "$S/$N.tmp" "$S/$N.txt"
wc -c "$S/$N.txt"
