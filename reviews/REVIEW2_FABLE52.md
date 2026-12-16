# Referee report (AFM layer 12) on PAPER.md rev2, sha256 35cfa40f…

No BLOCKER found. The headline chain (10,738 → 326 → 98 → 49, Tables 1, 2, 3, 5 and the harmless-set combinatorics) reproduces by hand. The findings concern apparatus, labelling and a few overclaims. I had the paper, GATE.md and the evidence records only, not the Lean sources, deposit or logs, so the Lean-related findings are consistency checks against those records.

## Findings

**F1 — MAJOR — §4.1, last paragraph, against Table 3 and Theorem 1.3.**
- Problem: the text says the integer search was not run "at the open pairs with r ∈ {3,4,6}". Table 3 and Theorem 1.3 include a solution at (3,632814), and the fresh checker validated all 11 solutions.
- Fix: rewrite the sentence, e.g. "for r ∈ {3,4,6} we ran it only at (3,632814)", and say why that pair was chosen.

**F2 — MAJOR — Abstract; §1.1 paragraph after Theorem 1.3; §4.3 "So the seven are the only candidates…"; §4.5.**
- Problem: feasibility of the line-flag relaxation at the 42 representatives is a floating-point Dantzig–Wolfe status (phase-one value below 10⁻⁷). The elimination of "most line types" is also floating point. Yet the abstract says "is feasible at 42", §4.5 says "its linear relaxation is feasible, so integrality must be used", and §1.1 says the 42 "therefore need integrality". §4.3 itself warns that such statuses "carry no weight", and §7 lists them as guidance only.
- Fix: write "numerically feasible (floating point, not certified)" throughout. Replace "must be used" and "only candidates" by "suggests". Alternatively produce exact rational feasible points at the 42, as was done for Proposition 4.1.

**F3 — MAJOR — §6, battery paragraph (and the evidence record).**
- Problem: layer 8 reports "0 hypothesis-bearing statements to certify". The same paragraph reports hypothesis ablation with 16 needed hypotheses and a contradiction probe over 9 statements. `theta2_dvd` and `sieve11_of_moment` are described as conditional forms. So the satisfiability layer appears to have run on nothing, and its result is presented as a clean pass.
- Fix: re-run layer 8 so that it picks up the hypothesis-bearing declarations, with the local-model pass enabled. Otherwise state that layer 8 was not effective and that hypothesis consistency rests only on the contradiction probe.

**F4 — MINOR — §3 "(Section 4.4)" and Table 2 caption.**
- Problem: the missing HiGHS status at (4,1234640) is referred to Section 4.4, which never mentions that pair. The 48/1 split is also absent from the §6 table.
- Fix: add the explanation to §4.4 or correct the reference, and add the split to the "shipped record, not re-derived" row.

**F5 — MINOR — §1.2 against Table 2 caption and §6 table.**
- Problem: `openPairs11_split` is cited in the Table 2 caption and the Verification table but is missing from the §1.2 inventory. That inventory lists `openPairs11_length`, `comp11_involutive`, `comp11_closed`, `comp11_no_fixed` and `open_reps_pairing`.
- Fix: add it to §1.2 with its statement, or cite a listed declaration instead.

**F6 — MINOR — §1.2 against §6 (bridges).**
- Problem: §1.2 names seven bridge lemmas on seven apparently distinct notions and says Bridge.lean "ties the local definitions to their standard meaning". §6 reports only 4 of 23 notions bridged, with 19 unbridged. Either the layer-9 inventory predates Bridge.lean or the §1.2 wording overstates. No record shows that the Lean literal lists (`openPairs11`, `intsol11`, `harmful11`, `maxHarmless11`) were mechanically compared with the deposit files or printed tables.
- Fix: reconcile the counts, soften §1.2 to "some local definitions", and add a scripted comparison of the Lean literals with `open_pairs.json` and Tables 2, 3 and 5.

**F7 — MINOR — §1.2 "`X11_complement` of the 26-element list".**
- Problem: 61 = 122 − 61, so X₁₁ ∪ (122 − X₁₁) has 25 distinct elements. A 26-entry list must repeat 61, and "lower half" is then inexact.
- Fix: say "25 parameters (61 self-complementary)", or state that the Lean list has 26 entries with 61 twice.

**F8 — MINOR — Abstract and §1.2 labels.**
- Problem: "the 11-pair integer-solution table … formalised in Lean" covers only the list of pairs (length, distinctness, membership), not the solutions. "The single-parameter case of Theorem 1.4 (`single_harmless_thm14`, `thm14_finite`)" is a finite list fact, not Theorem 1.4. The five mutation survivors show its literal list is not pinned by the statement.
- Fix: in the abstract write "the list of the 11 pairs". Rename the second label to "finite list check underlying Theorem 1.4". Consider strengthening the statement to an iff so the mutations are killed.

**F9 — MINOR — §4.3 "Exact solves in this run" against the evidence record.**
- Problem (a): the paper quotes the SoPlex status as `problem is solved [error]`; the record supplied says "status error [unspecified]". "Floating pre-solve" is not in the record either.
- Problem (b): the stop reason is given for only one of the four runs.
- Problem (c): (4,732488), the seventh numerically infeasible pair, has never had an exact attempt, and the paper does not say so.
- Fix: quote the log verbatim, give a per-run stop reason, and state explicitly that (4,732488) was not attempted. In the §6 table change "exact certificates if any" to "none obtained".

**F10 — MINOR — Version labels (header, §4.3, §7).**
- Problem: the header says "Draft v1.0", the frozen file is rev2, the text says "In v3" and "the v3 feasibility record", and the gate names "Draft v3" and `cl-pg-n11-v3.zip`.
- Fix: use one version scheme and define what "v3" refers to.

**F11 — MINOR — GATE.md against paper numbering and counts.**
- Problem: the gate uses a different numbering: Theorem 6.1/6.2, Proposition 5.1, Lemma 4.1, Theorem 3.1, §5.3, §7. The paper has Theorem 5.1, Proposition 4.1, Lemma 3.1, Theorem 2.3, §4.3, §6, and no Theorem 6.2. Gate row C16 says "30 maximal harmless sets"; the paper says 17, with 30 residue-local run directories. Gate row C1 says "98 pairs of Table 2"; the table prints 49. §7 dates SCOUT.md 16 December; the gate cites the 9 December scout.
- Fix: add a concordance table (gate id → paper number) to the Statement Sheet, and annotate C16 and C1.

**F12 — MINOR — §5 and Theorem 5.1 proof (residue-local data).**
- Problem: the proof uses sets "harmful for residue r" and residue-local maximal sets, 30 run directories in all. Only the global minimal list (Table 5) and the 17 global maximal sets are printed. The proof step "F contains no set harmful for r" needs every residue-local harmful set to contain a Table 5 set, which is not stated. The figures 162 and 30 cannot be reconstructed from the paper.
- Fix: print or deposit the per-residue minimal harmful and maximal harmless lists, state the containment explicitly, and add 162 and 30 to the §6 table with their check status.

**F13 — MINOR — §6 table, Theorem 1.4 / 5.1 row.**
- Problem: the certificates of the ten conditional runs and the 30 maximal-set runs were re-checked only by the shipped `verify.sh`. The fresh checker covered only the set combinatorics. The "What this run re-checked" prose does not make this asymmetry explicit.
- Fix: state it, or extend the fresh checker to those certificates.

**F14 — MINOR — §5 last paragraph and §3 (pipeline description).**
- Problem: "With the pipeline settings of Section 3 we used at most six branch-and-bound nodes", but §3 states no node limit and describes the 228 refutations as root LP infeasibilities. §6 then speaks of "10,640 trees / 228 leaf certificates".
- Fix: state the node limit in §3, and say that the 228 are single-node trees (if so) and that the 10,412 sieve cases are counted as trees.

**F15 — MINOR — §1.1 "So these configurations are not counting artefacts…".**
- Problem: this is shown for 11 of the 49 only.
- Fix: "So these 11 configurations…".

**F16 — MINOR — §1.3 not-formalised list.**
- Problem: Lemma 2.1 and Corollary 1.2 appear in the §6 table as prose but are omitted from the §1.3 list.
- Fix: add them so that §1.2, §1.3 and §6 partition the ten numbered results.

**F17 — MINOR — References and citation keys.**
- Problem: the list has two Ihringer 2024 entries, while the text uses [Ih23] and [Ih24]. Keys are printed only for [CL8] and [PA]. [PA] has no identifier, though the q = 9 status leans on it.
- Fix: print keys for every entry, resolve Ih23/Ih24, and give [PA] a DOI or arXiv number.

**F18 — MINOR — §7 prior art.**
- Problem: the gate timestamps give a two-minute search window (18:09–18:11). Zenodo, where [CL8] and [Mar26] live, returned 403. The paper lists the Zenodo gap but not how short the search was.
- Fix: re-query Zenodo, zbMATH and OpenAlex before release, or add the search duration and its reliance on the 9 December scout to the stated gaps.

**F19 — MINOR — small wording and notation points.**
- Table 4 text: "No pair is closed, in line with Theorem 1.3", but (0,696864) is in Table 4 and not in Table 3. Restrict the remark to the three pairs that are.
- Proposition 4.1: "in five to thirteen minutes" for a single solve. Explain the range.
- §2 and §4–5: S_i and S_r, T_i (solids, then planes), Σ (system and covariance), A (matrix and parameter set), U (unimodular, bound, U_r) are overloaded. Rename.
- Theorem 2.3 proof sketch: "the counts per (x,ν) are in the certificate files" is confusing, because |R₁₁(x)| summed over the twelve parameters is exactly 32, i.e. one certificate per (x,ν). Say so.
- Corollary 1.2: "configuration realised" should be defined as "a class with a non-trivial solid section and that pair (r,|L|)".

## Checked and found correct

- **Counts and sieve:** θ₂, θ₃, θ₄ and the line count 1,964,810; 2·1343 + 6·1342 = 10,738; 10,738 − 10,412 = 326; 326 − 228 = 98; 10,412 + 228 = 10,640; the sieve congruence proof and the CRT classes 0, 12, 19, 126.
- **Table 1:** every S_r recomputed from R₁₁(x); residues 2, 5, 8, 11 empty; all index ranges; six or seven relevant parameters per residue; 32 = Σ|R₁₁(x)| over the twelve excluded parameters.
- **Table 2:** row counts 14 + 12 + 12 + 11 = 49; every |L| has the right fractional C for its residue and D in an allowed class; r = 0 symmetry about 665.5; the 0.31–0.69 range; complement residues {1, 10, 9, 7}; 1,964,810 − 778,848 = 1,185,962.
- **Table 3:** 11 pairs, 10 with r = 0; solid totals and first moments Σ x·N_x = |L| are consistent in all four printed rows (exact for r = 3).
- **Table 5 and Theorem 5.1:** 22 sets (2 + 11 + 8 + 1), each inside the relevant set of its annotated residues and mutually minimal; 65 harmless subsets; exactly the 17 printed maximal sets; the 17-element example set.
- **Other:** the second-moment identities of §2; the seven-pair list and "13 of 14"; solve times and Lean battery figures against the records; 22 gate rows; all section, theorem and table cross-references other than F4; no duplicate numbers.