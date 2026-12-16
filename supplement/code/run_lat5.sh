#!/bin/sh
# usage: sh run_lat5.sh q mode r L [L ...]
# lattice reformulation (lat_export.py) -> exact B&B with VIPR output (bb5.py) -> viprchk -> compare_lat.py
VD=${VIPRDIR:-/tmp/viprbuild}; q=$1; mode=$2; r=$3; shift 3
mkdir -p runs/lat
for L in "$@"; do
  b=runs/lat/q${q}_${mode}_r${r}_L${L}
  [ -f $b.ref.pkl ] || [ -f $b.latinf.json ] || { python3 lat_export.py $q $mode $r $L $b > $b.export.log 2>&1; grep -v -E 'HiGHS|Includes' $b.export.log; }
  if [ -f $b.latinf.json ]; then python3 check_latinf.py $b.latinf.json 2>&1 | grep -v -E 'HiGHS|Includes' > $b.compare.log; cat $b.compare.log; sha256sum $b.latinf.json > $b.sha256; continue; fi
  python3 bb5.py $q $mode $r $L $b.bb5.vipr > $b.bb5.log 2>&1; grep -v -E 'HiGHS|Includes' $b.bb5.log | tail -1
  $VD/viprchk $b.bb5.vipr 2>&1 | tail -n 30 > $b.bb5.viprchk.log; grep -E "verified|failed" $b.bb5.viprchk.log
  python3 compare_lat.py $q $mode $r $L $b.ref.pkl $b.bb5.vipr > $b.bb5.compare.log 2>&1; grep -v -E 'HiGHS|Includes' $b.bb5.compare.log
  sha256sum $b.ref.pkl $b.bb5.vipr > $b.bb5.sha256
done
