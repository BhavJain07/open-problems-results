#!/bin/bash
# usage: multiopt.sh v b  -> A/D/E optima over all connected loopless multigraphs with v vertices, b edges
T=$(dirname $0)/../tools/nauty2_8_9
v=$1; b=$2
nice $T/geng -cq $v $((v-1)):$b | nice $T/multig -T -e$b -q | nice $(dirname $0)/../tools/lap opt
