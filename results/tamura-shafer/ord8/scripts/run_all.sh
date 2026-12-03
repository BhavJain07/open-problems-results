#!/bin/sh
# Reproduce the order-8 non-3-nilpotent computation (about 4.5 CPU-h; <= 3 workers; ~1.1 GB temporary).
set -e
cd "$(dirname "$0")/.."
D=../tools/dl/smallsemi-0.7.4/data/data8
ND=../tools/nauty-src/nauty2_8_9
cc -O3 -march=native -o validate8 src/validate8.c
cc -O3 -march=native -o a8_inv src/a8_inv.c
cc -O3 -march=native -I$ND -o a8_exact src/a8_exact.c $ND/nauty.a
cc -O3 -march=native -o b8_inv src/b8_inv.c -lz
cc -O3 -march=native -o b8_exact src/b8_exact.c -lz
# work/diag_index.txt is extracted from data/info8.g.gz (diags, endpositions); see WRITEUP section 8.
./validate8 $D work/diag_index.txt > logs/validate8.log
./a8_inv $D work/diag_index.txt 0 16 work/a8_rec_0.bin & ./a8_inv $D work/diag_index.txt 17 68 work/a8_rec_1.bin & ./a8_inv $D work/diag_index.txt 69 318 work/a8_rec_2.bin & wait
./a8_exact $D work/diag_index.txt work/a8_groups.txt work/a8_rec_*.bin > logs/a8_exact.log
./b8_inv $D work/diag_index.txt 0 16 work/b8_rec_0.bin & ./b8_inv $D work/diag_index.txt 17 68 work/b8_rec_1.bin & ./b8_inv $D work/diag_index.txt 69 318 work/b8_rec_2.bin & wait
./b8_exact $D work/diag_index.txt work/b8_rec_*.bin > logs/b8_exact.log
./scripts/run_controls.sh
