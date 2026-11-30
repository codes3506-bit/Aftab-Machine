#!/bin/bash
# Supervisor: N crash-safe workers (default 3), each relaunched until no work is left. Safe to re-run after a restart.
# v5: 4K page (device scale 2, crisp text) with the WebGL scene at pixel ratio 1 (QS), reused v4 interiors are skipped.
cd "$(dirname "$0")/.."; OUT=${OUT:-build/proposal5}; N=${1:-3}; ORDER=${ORDER:-0,1,2,3,4,5,6,7,15}
export QS=${QS:-'&gl=1&shm=8192'}
mkdir -p $OUT; rm -f $OUT/FARM_DONE $OUT/frames/*/.claim_* $OUT/frames/*/*.tmp
for w in $(seq 1 $N); do
  ( while true; do node render/farm.js $OUT --ss 2 --max 240 --order $ORDER >> $OUT/farm_w$w.log 2>&1; rc=$?; [ $rc -eq 3 ] && break; sleep 5; done ) &
  sleep 20
done
wait; touch $OUT/FARM_DONE
