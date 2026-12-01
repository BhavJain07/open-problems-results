#!/bin/bash
cd "$(dirname "$0")/.."
timeout 300 python3 src/fib.py F31 1 --trans --nofail
timeout 300 python3 src/fib.py F31 2 --trans --nofail --timeout 200
timeout 300 python3 src/fib.py F31 2 --trans --timeout 200
timeout 300 python3 src/fib.py F31 2 --trans --hol 2 --timeout 200
