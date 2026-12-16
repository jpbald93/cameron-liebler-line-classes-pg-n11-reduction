#!/bin/sh
# exact re-check of the conditional runs (known parameters 48, 61 and at most one further parameter)
out=../runs/check_known.txt
for a in none 40 41 42 45 50 53 56 57 58; do
  if [ $a = none ]; then d=../runs/known; m=pg3test:48+61; else d=../runs/known_$a; m=pg3test:48+61+$a; fi
  grep -q "^== $m " $out 2>/dev/null && continue
  v=$(python3 check_certs.py 11 $m $d 2>&1 | grep -E "^VERDICT")
  echo "== $m $v" >> $out
done
