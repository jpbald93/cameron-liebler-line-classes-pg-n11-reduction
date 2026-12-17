# PaperCLN11 deposit

Cameron–Liebler line classes of PG(n,11), n ≥ 4: a certified reduction to forty-nine configurations
(AFM pipeline candidate, Draft v1.1, 16 December 2026).

Repository: <https://github.com/jpbald93/cameron-liebler-line-classes-pg-n11-reduction> (the deposit unpacked
byte-identically at the root, plus the deposit zip, its SHA-256, a citation file and the two licence files).

* `PAPER.md`, `paper.pdf` — house-format paper, Draft v1.1 (14 pp) and source `paper.tex`.
* `GATE.md`, `SCOUT.md`, `GATE_CONCORDANCE.md` — stage-0 prior-art gate (decision REFRAME).
* `STATEMENT_SHEET.md`, `VERIFICATION.md`, `LAYER10_BRIDGES.md`, `LAYER13_BLIND.md`, `REVIEW_TRIAGE.md` —
  labelling of every numbered result, the verification records, layers 10 and 13, and review triage.
* `RECORD_SOLVES.md` — the four exact SoPlex line-flag solve attempts, first pass and retry
  (`records/RECORD_SOLVES_retry.md` and the solver logs in `records/solves_retry/`).
* `lean/` — clean Lean 4.25.0 / Mathlib v4.25.0 project (shipped module + `CLPG11Count.lean` + `Bridge.lean`);
  `lean/gate.sh` and `lean/tests/tamper.sh`.
* `supplement/` — the shipped v3 package unchanged (paper, code, runs, pg3sys, verify.sh, original SHA256SUMS).
* `q11-runner/` — the shipped exact-certificate runner (unchanged code in `q11-runner/code`).
* `checks/` — the two fresh checkers written for this task (`fresh_check.py`, `fresh_gm_check.py`).
* `records/` — logs: shipped verify.sh, fresh checks, Lean battery report, gate/tamper logs, solve logs.
* `reviews/` — the overlapping vendor reports and blind-restatement material.

Verify from a fresh unpack:

```
sha256sum -c SHA256SUMS
cd supplement && bash verify.sh            # ~12 min on 2 cores; ALL CHECKS PASSED
python3 ../checks/fresh_check.py . ../records/fresh_check_result2.json
python3 ../checks/fresh_gm_check.py pg3sys/certs
```
