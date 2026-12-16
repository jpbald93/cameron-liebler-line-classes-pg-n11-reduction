#!/usr/bin/env bash
# Re-check everything claimed in the paper (about 60 minutes on 2 cores).
set -euo pipefail
cd "$(dirname "$0")"
LOG="$(mktemp)"; TMP="$(mktemp)"; trap 'rm -f "$LOG" "$TMP"' EXIT
check() { grep -q "$1" "$LOG" || { echo "FAILED: $1"; exit 1; }; }
echo "== checksums"; sha256sum -c --quiet SHA256SUMS && echo "SHA256SUMS OK"
echo "== sieve cross-check"; python3 scripts/sieve_check.py | tee "$LOG"; check "VERDICT SIEVE OK"
echo "== Theorem D(d): the 32 certificates for PG(3,11) (about 5 minutes)"
(cd pg3sys && python3 check_gm.py certs/gm_q11_x*.json) 2>/dev/null | tail -n 3 | tee "$LOG"; check "VERDICT: all certificates valid"
echo "== Theorem 1.1: every refutation for PG(4,11) re-checked against freshly built systems (about 25 minutes)"
(cd code && python3 check_certs.py 11 pg3sys ../runs/p11) 2>/dev/null | tail -n 2 | cut -c1-200 | tee "$LOG"; check "VERDICT: 98 pairs without exact certificate"
echo "== Theorem 1.3: integer solutions of Sigma_11"
(cd code && python3 check_intsol.py ../runs/intsol) 2>/dev/null | tail -n 1 | tee "$LOG"; check "VERDICT: 11 integer solutions of Sigma_q valid"
echo "== Theorem 1.4: the ten conditional runs, all residues (about 15 minutes)"
for a in none 40 41 42 45 50 53 56 57 58; do
  if [ $a = none ]; then d=../runs/known; m=pg3test:48+61; else d=../runs/known_$a; m=pg3test:48+61+$a; fi
  (cd code && python3 check_certs.py 11 $m $d) 2>/dev/null | grep "^VERDICT" | sed "s/^/$m: /" | tee "$LOG"; check "VERDICT: all pairs certified"
done
echo "== Theorem 6.1: the maximal harmless sets, residue by residue (about 15 minutes)"
rm -f "$TMP"; (cd code && python3 check_harm.py "$TMP") 2>/dev/null | tee "$LOG"; check "VERDICT HARM: all maximal harmless sets certified"
echo "== Proposition 5.1: rational solution of the line-solid subsystem at (0,667584)"
(cd code && python3 check_ls.py ../runs/flags/ls_solution_0_667584.json.gz) 2>/dev/null | tee "$LOG"; check "VERDICT: line-solid subsystem has a non-negative rational solution"
echo "ALL CHECKS PASSED"
