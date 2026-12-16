#!/usr/bin/env bash
# Exact line-flag certificates for PG(4,11) configurations.  usage: ./run.sh r,L [r,L ...]
# Needs SOPLEX=/path/to/soplex (SoPlex 8.1.0 with GMP and Boost) and Python 3 with highspy 1.16.0, python-flint, numpy.
set -euo pipefail
cd "$(dirname "$0")/code"
: "${SOPLEX:?set SOPLEX to the soplex binary}"
export SOPLEX
for p in "$@"; do
  echo "== $p  $(date)"
  python3 redcert.py ../out "$p" 2>&1 | grep -v -E "^(Running HiGHS|Includes|Copyright)" | tee -a ../out/log.txt
done
ls -l ../out
