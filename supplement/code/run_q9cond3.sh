#!/bin/sh
# Theorem 11.1 strengthened: line-flag system + certified per-solid bounds from PG(3,9) (WITH_BOUNDS=1)
cert() {
  for attempt in 1 2 3; do
    WITH_BOUNDS=1 timeout 1200 python3 cert_flags.py "$1" "$2" "$3" 2>&1 | grep -v "HiGHS\|THIRD" && [ -f "$2/flags_$(echo $3 | tr ',' '_').json.gz" ] && return 0
    echo "retry $3 ($attempt)"
  done
}
A=$1; M="pg3test:40+41+$A"; D="runs/q9b_$A"
LPTIME=120 timeout 6000 python3 pipeline.py 9 "$M" $D 0 1 2 3 4 5 6 7 8 9 2>&1 | grep -v "HiGHS\|THIRD" | grep "^r=\|q=9"
for r in 0 1 5 6; do
  for L in $(python3 -c "import json; print(' '.join(map(str, json.load(open('$D/summary_q9_${M}_r$r.json')).get('open', []))))"); do
    f="$D/flags_${r}_$L.json.gz"; [ -f "$f" ] || cert "$M" "$D" "$r,$L"
  done
done
