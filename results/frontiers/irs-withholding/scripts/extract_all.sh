#!/bin/sh
# Re-extract all editions (pdfplumber) and cross-validate against poppler.
cd "$(dirname "$0")/.."
for y in 2020 2021 2022 2023 2024 2025 2026 2027; do
  pdftotext -layout pdfs/p15t-$y.pdf data/p15t-$y.txt
  .venv/bin/python -I scripts/extract.py pdfs/p15t-$y.pdf $y data/t$y.json || echo "EXTRACT FAIL $y"
  .venv/bin/python -I scripts/crossval.py data/p15t-$y.txt data/t$y.json
done
