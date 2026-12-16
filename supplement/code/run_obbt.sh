#!/bin/sh
# usage: sh run_obbt.sh q mode r L [L ...]
# certified OBBT + lattice reformulation + exact B&B (obbt.py) -> viprchk -> check_obbt.py
VD=${VIPRDIR:-/tmp/viprbuild}; q=$1; mode=$2; r=$3; shift 3
mkdir -p runs/lat
for L in "$@"; do
  b=runs/lat/q${q}_${mode}_r${r}_L${L}
  python3 obbt.py $q $mode $r $L $b > $b.obbt.log 2>&1; grep -v -E 'HiGHS|Includes' $b.obbt.log | tail -1
  if grep -q "lattice-infeasible already" $b.obbt.log; then
    python3 lat_export.py $q $mode $r $L $b > $b.export.log 2>&1
    python3 check_latinf.py $b.latinf.json 2>&1 | grep -v -E 'HiGHS|Includes' > $b.compare.log; cat $b.compare.log; sha256sum $b.latinf.json > $b.sha256; continue
  fi
  [ -f $b.obbt.vipr ] && { $VD/viprchk $b.obbt.vipr 2>&1 | tail -n 30 > $b.obbt.viprchk.log; grep -E "verified|failed" $b.obbt.viprchk.log; }
  python3 check_obbt.py $q $mode $r $L $b > $b.obbt.check.log 2>&1; grep -v -E 'HiGHS|Includes' $b.obbt.check.log | tail -1
  sha256sum $b.obbt.* | grep -v -E '\.log$|sha256' > $b.obbt.sha256
done
