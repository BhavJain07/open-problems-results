#!/bin/sh
cd "$(dirname "$0")/.."
for y in 2020 2021 2022 2023 2024 2025 2026 2027; do
  python3 -I scripts/check.py $y > data/summary$y.json || echo "CHECK FAIL $y"
done
