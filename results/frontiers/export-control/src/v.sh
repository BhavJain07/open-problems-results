#!/bin/sh
# v.sh POS LANGS [MAX] [TAG]
python3 -I "$(dirname "$0")/show.py" "work/${4:-r2288}_%s.jsonl" "$1" "$2" "${3:-600}"
