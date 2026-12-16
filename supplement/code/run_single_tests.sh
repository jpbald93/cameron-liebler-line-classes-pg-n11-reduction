#!/bin/sh
# conditional runs: known parameters 48, 61 (74 = 122-48) plus one further parameter a
for a in 37 40 41 42 45 49 50 53 56 57 58; do
  d=../runs/known_$a; [ -f $d/done ] && continue; mkdir -p $d
  MAXNODES=6 LPTIME=20 python3 pipeline.py 11 pg3test:48+61+$a $d 0 1 3 4 6 7 9 10 2>&1 | grep -v -E "HiGHS|Includes" > $d/log.txt
  touch $d/done
done
