#!/bin/bash
# Supervisor: N crash-safe workers (default 3), each relaunched until no work is left. Safe to re-run after a restart.
cd "$(dirname "$0")/.."; OUT=build/proposal4; N=${1:-3}; ORDER=${ORDER:-2,3,4,5,6,7,8,9,10,11,12,13,14,15}
rm -f $OUT/frames/*/.claim_* $OUT/frames/*/*.tmp
for w in $(seq 1 $N); do
  ( while true; do node render/farm.js $OUT --ss 2 --max 240 --order $ORDER >> $OUT/farm_w$w.log 2>&1; rc=$?; [ $rc -eq 3 ] && break; sleep 5; done ) &
  sleep 90
done
wait; echo FARM_DONE >> $OUT/farm_w1.log
