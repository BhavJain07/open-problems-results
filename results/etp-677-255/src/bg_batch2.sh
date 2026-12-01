#!/bin/bash
cd "$(dirname "$0")/.."
src/batch2a.sh &
src/batch2b.sh &
wait
