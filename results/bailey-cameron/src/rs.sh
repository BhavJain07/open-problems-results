#!/bin/bash
cd $(dirname $0)/..
P=$(pgrep -f "batch52.sh|batch53c.sh|queue.sh|nauty2_8_9/geng|tools/lap opt|tools/lap q53|nauty2_8_9/multig")
kill -STOP $P
nice tools/regsearch "$@"
kill -CONT $P
