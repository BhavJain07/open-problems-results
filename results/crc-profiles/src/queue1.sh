#!/bin/bash
# sequential job queue, 3 threads, nice 10
cd "$(dirname "$0")"
R=../runs
NV=0xd6c9e91aca649b2c; JO=0xd6c9e91aca649ad4
nice -n 10 ./crcsearch -n 64 -p $NV -w 5 -N 200000 -T 3 > $R/nvme_w5.txt 2> $R/nvme_w5.log
nice -n 10 ./crcsearch -n 64 -p $NV -w 7 -N 6000 -T 3 > $R/nvme_w7.txt 2> $R/nvme_w7.log
nice -n 10 ./zech -p ad93d23594c93659 -m e -w 6 -N 26000 -P 2 -T 3 > $R/nvme_w6.txt 2> $R/nvme_w6.log
