#!/bin/zsh
# usage: certify.sh L W l w N [node_limit] [checker_memo_log2]
# Streams the tilebb_cert refutation trace through a FIFO into the independent checker (no disk use).
D=${0:A:h}/../bin
F=$(mktemp -u /tmp/plcert.XXXXXX); mkfifo $F
nice -n 10 $D/checkproof $1 $2 $3 $4 $5 ${7:-24} < $F &
CP=$!
nice -n 10 $D/tilebb_cert $1 $2 $3 $4 $5 22 ${6:-50000000} -x -p $F
wait $CP; RC=$?
rm -f $F
exit $RC
