#!/bin/sh
# usage: sh run_exact.sh SCIP VIPRCOMP VIPRCHK q mode r L [L ...]      (env: TL time limit, SKIP_SCIP=1 to reuse a certificate)
# exact SCIP (VIPR certificate) -> viprcomp (complete weak steps) -> viprttn (tighten) -> viprchk -> compare_cert.py
SCIP=$1; COMP=$2; CHK=$3; q=$4; mode=$5; r=$6; shift 6
TTN=$(dirname $CHK)/viprttn
mkdir -p runs/exact
for L in "$@"; do
  b=runs/exact/q${q}_r${r}_L${L}
  python3 export_lp.py $q $mode $r $L $b.lp
  t0=$(date +%s); [ -n "$SKIP_SCIP" ] || $SCIP -c "set exact enable TRUE set certificate filename $b.vipr set limits time ${TL:-3000} read $b.lp optimize quit" > $b.scip.log 2>&1
  echo "L=$L wall $(( $(date +%s) - t0 )) s"; grep -E "SCIP Status|Solving Time|Solving Nodes" $b.scip.log
  [ -f ${b}_complete.vipr ] || { $COMP $b.vipr > $b.viprcomp.log 2>&1; tail -1 $b.viprcomp.log; }
  $TTN ${b}_complete.vipr 2>&1 | tail -n 3 > $b.viprttn.log; tail -1 $b.viprttn.log
  $CHK ${b}_complete.vipr.opt 2>&1 | tail -n 30 > $b.viprchk.log; grep -E "verified|failed" $b.viprchk.log
  python3 compare_cert.py $q $mode $r $L ${b}_complete.vipr.opt > $b.compare.log 2>&1; cat $b.compare.log
  sha256sum $b.lp ${b}_complete.vipr.opt > $b.sha256
  rm -f $b.vipr $b.vipr_ori ${b}_complete.vipr
done
