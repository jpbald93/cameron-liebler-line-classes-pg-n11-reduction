#!/bin/bash
# tests/tamper.sh — six planted defects for PaperCLN11.
set -u
export PATH="$HOME/.elan/bin:$PATH"
cd "$(dirname "$0")/.." || exit 1
mkdir -p checks/evidence
LOG=checks/evidence/tamper_last.log
: > "$LOG"
log() { printf '%s\n' "$*" >> "$LOG"; }
FAILED=0
mutate() {
  local f="$1" expr="$2"
  cp "$f" "$f.bak"
  python3 - "$f" "$expr" <<'PY'
import sys
f, expr = sys.argv[1], sys.argv[2]
s = open(f).read()
t = eval(expr, {}, {"s": s})
assert t != s, "mutation did not change the file"
open(f, "w").write(t)
PY
  if [ $? -ne 0 ]; then log "MUTATION-FAILED-TO-APPLY $f"; FAILED=1; cp "$f.bak" "$f"; rm -f "$f.bak"; return 1; fi
}
check() {
  local name="$1" f="$2" expr="$3"
  mutate "$f" "$expr" || return
  out=$(lake env lean "$f" 2>&1); rc=$?
  if [ "$rc" -eq 0 ]; then
    log "NOT OK $name survived"; log "$(printf '%s\n' "$out" | tail -15)"
    echo "NOT OK $name survived"; FAILED=1
  else
    log "ok $name rejected (exit $rc)"; log "$(printf '%s\n' "$out" | tail -6)"
    echo "ok $name rejected"
  fi
  cp "$f.bak" "$f"; rm -f "$f.bak"
}
C=Segre/CameronLieblerPG11.lean
N=Segre/CLPG11Count.lean
check "sieve11" "$C" \
  "s.replace('D % 133 = 19', 'D % 133 = 18', 1)"
check "S11_table" "$C" \
  "s.replace('81, 0, 1, 120, 121]', '81, 0, 1, 120, 122]', 1)"
check "comp11" "$N" \
  "s.replace('def comp11 (p : ℕ × ℕ) : ℕ × ℕ := ((13 - p.1) % 12', 'def comp11 (p : ℕ × ℕ) : ℕ × ℕ := ((12 - p.1) % 12', 1)"
check "intsol11" "$N" \
  "s.replace('def intsol11 : List (ℕ × ℕ) :=\n  [    (0, 667584)', 'def intsol11 : List (ℕ × ℕ) :=\n  [    (0, 667585)', 1)"
check "harmful11" "$N" \
  "s.replace('[41, 42, 56, 58]]', '[41, 42, 56, 57]]', 1)"
check "harmless_count" "$N" \
  "s.replace('theorem harmless_count : countHarmless = 65', 'theorem harmless_count : countHarmless = 64', 1)"
if [ "$FAILED" -eq 0 ]; then
  echo "ALL 6 TAMPERING TESTS REJECTED"
else
  echo "TAMPERING TESTS FAILED"; exit 1
fi
