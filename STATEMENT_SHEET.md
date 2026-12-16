# STATEMENT_SHEET — PaperCLN11

Every numbered result of PAPER.md, its label (Lean / checked computation / prose), and the evidence.
Pinned Lean tree: `Segre/CameronLieblerPG11.lean` (shipped), `Segre/CLPG11Count.lean` (new),
`Segre/Bridge.lean` (new); Lean 4.25.0, Mathlib v4.25.0 (`1ccd71f89c`).

| paper item | kind | Lean / check | notes |
|---|---|---|---|
| Lemma 2.1 | prose | [CL8] Lemmas 2.2, 2.3 | cited, no Lean |
| Theorem 2.2 | prose | [CL8] Theorem B | reduction, cited |
| Theorem 2.3 | checked computation | `pg3sys/certs/gm_q11_x*.json`; shipped `check_gm.py`; fresh `checks/fresh_gm_check.py` 32/32 valid | cited input from [CL8], re-checked here |
| Lemma 3.1 (Sieve) | Lean 4 | `theta2_dvd`, `sieve11`, `sieve11_of_moment` (`CameronLieblerPG11.lean`) | general `theta2_dvd` is a [CL8] instance |
| Table 1 (S_r, residues empty) | Lean 4 | `S11_table`, `S11_empty` (`CameronLieblerPG11.lean`) | exact list arithmetic |
| Theorem 1.1 (10,738 → 10,412 → 228 → 98, 49 up to complement) | checked computation | `verify.sh` ALL CHECKS PASSED; fresh `checks/fresh_check.py`: 10738/326/98/49, 10640 trees, 228 leaf certs, min margin 239767 | sieve part also Lean; open table complementarity also Lean |
| Table 2 (49 representatives) | checked computation + Lean | `runs/p11/open_pairs.json`; fresh checker Table 2 exact; Lean `openReps11`, `openPairs11`, `comp11_*`, `open_reps_pairing` | complement map fixed-point-free, 98 = 2·49 |
| Corollary 1.2 | prose, conditional | Theorem 1.1 + [CL8] Thm B + [Fil26] + [DIMS21]; Grassmann-scheme facts in Filmus Lean repo | not formalised here |
| Theorem 1.3 (11 pairs) | checked computation + Lean table | fresh `checks/fresh_check.py` 11/11 integer solutions exact (bounded integers, all rows of freshly built Σ_11, non-trivial parameter); Lean `intsol11`, `intsol11_table` (pair list, length 11, subset of `openReps11`, 10 of 14 r=0) | solution vectors checked in exact integer arithmetic, not Lean |
| Table 3 | checked computation | `runs/intsol/r*_L*.json`; `check_intsol.py`; fresh checker | |
| Theorem 1.4 | checked computation + prose + Lean finite part | ten conditional runs via `verify.sh` (check_certs all pairs certified); Lean `single_harmless_thm14`, `thm14_finite` | geometric step prose |
| Theorem 5.1 (harmful sets) | checked computation + prose + Lean finite part | 30 maximal harmless runs via `verify.sh`; fresh checker 22 harmful sets, 65 avoiding subsets, 17 maximal; Lean `harmful11`, `harmless_count`, `maxHarmless11`, `harmless_covered` | pipeline refutations checked computation |
| Table 5 | checked computation + Lean data | `harmful11` (22 sets), fresh checker | |
| Proposition 4.1 | checked computation | `runs/flags/ls_solution_0_667584.json.gz`; `check_ls.py` in `verify.sh` ALL CHECKS PASSED (34549 rows, 61664 unknowns) | exact rational vector |
| Section 4.3 line-flag relaxation 42/49 vs 7 | floating-point guidance | `runs/dwfull/summary.txt` | not a proof; exact solves reported below |
| Section 4.3 four exact SoPlex solves | checked computation | see `RECORD_SOLVES.md` / Section 4.3 text after solves finished | exact certificates only if produced |
| Table 4 bound tightening | checked computation / prose | `runs/lobbt`; not re-run by this task | labelled as shipped record |
| Section 4.1 lattice numbers | prose | `runs/intsol`, `runs/lobbt` | |
| Complementarity (hand prose) | Lean 4 | `CLPG11Count.lean` `comp11_*`, `openPairs11_split`, `open_reps_pairing`; `Bridge.lean` `comp11_apply` | new finite arithmetic |
| Moment identities | Lean 4 | `CLPG11Count.lean` `global_solid_second/third`, `global_plane_second/third`, `global_fourth`, `insolid_plane_second`, `insolid_point_second`, `pg3_incident_degree` | reused identities from [CL8] |
| Section 7 Lean module | Lean 4 | 866 build jobs; `gate.sh` PASS (57 declarations, standard axioms only); tamper 6/6 | layers 1–9 report in deposit |
