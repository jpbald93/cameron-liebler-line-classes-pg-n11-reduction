### Findings

**F1 — MAJOR**
- **Location:** Section 3, paragraph following the proof of Lemma 3.1 (`for (4,1234640) HiGHS returns no status (Section 4.4).`).
- **Problem:** Misdirected cross-reference. Section 4.4 ("Certified bound tightening in lattice coordinates") never mentions `(4,1234640)`, the 48/49 LP-status split, or HiGHS returning no status; lattice coordinates are introduced in Section 4.1, and Table 2's caption attributes the 48/1 split to `runs/p11`.
- **Suggested fix:** Either add a brief sentence in Section 4.1 (or Section 4.4) documenting the lattice-coordinate LP status check on the 49 representatives and the unresolved HiGHS status at `(4,1234640)`, or replace `(Section 4.4)` in Section 3 with a pointer to Section 4.1 (for lattice coordinates) and `runs/p11` (matching Table 2's caption).

**F2 — MAJOR**
- **Location:** Section 4.1, final sentence before Table 3 (`and we did not run it at (0,1281000) or at the open pairs with r ∈ {3,4,6}.`).
- **Problem:** Direct contradiction with Table 3 immediately below, which reports an integer solution at `(3,632814)`—an open pair with $r = 3 \in \{3,4,6\}$.
- **Suggested fix:** Change `or at the open pairs with r ∈ {3,4,6}` to `or at the other open pairs with r ∈ {3,4,6}`.

**F3 — MAJOR**
- **Location:** Section 1.2 vs. Table 2 caption (`Lean: openPairs11_split, comp11_closed`) and Section 6 Verification table (`complementarity of Table 2 (openPairs11_split, open_reps_pairing)`).
- **Problem:** Lean declaration inventory mismatch. `openPairs11_split` is cited in both Table 2's caption and the Section 6 Verification table as a formalised result for Table 2, yet it is absent from Section 1.2's inventory of `Segre/CLPG11Count.lean` (which instead lists `openPairs11_length`, `comp11_involutive`, `comp11_closed`, `comp11_no_fixed`, `open_reps_pairing`). Either `openPairs11_split` was omitted from §1.2 or it is a stale/renamed declaration name.
- **Suggested fix:** Check the actual declaration name(s) in `Segre/CLPG11Count.lean`; if `openPairs11_split` exists, add it to the complementarity bullet in Section 1.2, and otherwise replace `openPairs11_split` in Table 2's caption and Section 6's Verification table with the actual declaration name (e.g., `open_reps_pairing` / `openPairs11_length`).

**F4 — MAJOR**
- **Location:** Section 1.1, Corollary 1.2 (`and for Cameron–Liebler line classes of AG(n,11):`) and Section 3, Proof of Corollary 1.2 (`If a class of PG(4,11), or its complement, had a non-trivial solid section, then by Theorem 1.1 it would realise one of them.`).
- **Problem:** The dimension bound on $n$ for `AG(n,11)` is omitted in Corollary 1.2. Because the immediately preceding clause binds `n ≥ 5` (for $J_{11}(n,k)$, whose $n$ is shifted by 1 relative to $\mathrm{PG}(n,11)$), `AG(n,11)` can be misread either as excluding $n=4$ or as unquantified (falsely including $n=3$). In addition, the proof sentence is slightly imprecise because a class $\mathcal{L}$ with a non-trivial solid section might realise the complement of a Table 2 pair while its complement $\overline{\mathcal{L}}$ realises the Table 2 pair itself.
- **Suggested fix:** In Corollary 1.2, write `and for Cameron–Liebler line classes of AG(n,11), n ≥ 4:`. In the proof, write `If a class L of PG(4,11) had a non-trivial solid section, then by Theorem 1.1 either L or its complement would realise one of the 49 configurations of Table 2.`

**F5 — MAJOR**
- **Location:** Abstract (`feasible at 42 of the 49 representatives and floating-point infeasible at 7; four exact line-flag solves are reported.`) and Section 4.5 (`At the other 42 its linear relaxation is feasible, so integrality must be used`).
- **Problem:** (a) Calling the 42 representatives unqualifiedly "feasible" right next to "floating-point infeasible at 7" in the Abstract—and stating unconditionally in §4.5 that the relaxation "is feasible"—overstates floating-point feasibility verdicts (phase-one value $<10^{-7}$) as exact, contrary to §4.3 and §7 ("What is not claimed: ... any floating-point feasibility status as a theorem"). (b) Reporting "four exact line-flag solves are reported" in the Abstract without stating their outcome omits that all four failed numerically and removed no pair.
- **Suggested fix:** In the Abstract, write `numerically feasible in floating point at 42 of the 49 representatives and floating-point infeasible at 7; four attempted exact line-flag solves failed numerically without producing certificates, leaving all 49 representatives open.` In Section 4.5, change `its linear relaxation is feasible` to `its linear relaxation is numerically feasible in floating point`.

**F6 — MINOR**
- **Location:** Section 1.1 (`[Ih23; FI26]` and two uses of `[Ih24]`) and References.
- **Problem:** Citation/bibliography mismatches: (a) `[Ih23]` does not match any 2023 entry in References (Ihringer's PAMS paper is listed with publication year 2024); (b) References contains two 2024 papers by Ihringer (the PAMS article and the survey `arXiv:2411.16288`), making `[Ih24]` ambiguous; (c) aside from `[CL8]` and `[PA]`, none of the bibliography entries print their bracketed citation keys.
- **Suggested fix:** Print the bracketed key on every reference entry, distinguish the two 2024 Ihringer papers (e.g., `[Ih24a]` for PAMS 152 (2024) and `[Ih24b]` for `arXiv:2411.16288`), replace `[Ih23]` with `[Ih24a]`, and disambiguate the two `[Ih24]` citations in Section 1.1.

**F7 — MINOR**
- **Location:** Section 5, Proof of Theorem 5.1 (`Let L be a class with residue r. Replacing L by its complement if necessary, we may assume r ∈ {0,3,4,6}`).
- **Problem:** Small proof gap: if $r \in \{2,5,8,11\}$, its complement has residue $(1-r) \bmod 12 \in \{11,8,5,2\}$, not in $\{0,3,4,6\}$. The argument relies silently on first restricting to a class with a non-trivial solid section (otherwise $\mathcal{L}$ is already trivial by Theorem 2.2), which excludes $r \in \{2,5,8,11\}$ via Theorem 2.3 and Table 1 and supplies the non-triviality hypothesis needed to apply Theorem 2.2.
- **Suggested fix:** Replace the first two sentences of the proof with: `Let L be a class of PG(4,11) with residue r. If every solid section of L is trivial, then L is trivial by Theorem 2.2. Otherwise r ∉ {2,5,8,11} by Theorem 2.3 and Table 1, and replacing L by its complement if necessary we may assume r ∈ {0,3,4,6}.`

**F8 — MINOR**
- **Location:** Section 6 Verification table (`exact certificates if any (Section 4.3)`), Section 4.3 (`In v3, exact single-threaded SoPlex runs...`), and Section 7 (`the v3 feasibility record`).
- **Problem:** (a) `exact certificates if any` in the Verification table is stale pre-run phrasing; Section 4.3 already reports that none of the four solves produced a certificate. (b) `v3` is used in §§4.3 and 7 without ever being defined in `PAPER.md` (whose header calls the paper `Draft v1.0`), as it refers to the earlier deposit archive mentioned only in `GATE.md`.
- **Suggested fix:** In the Section 6 Verification table, change `exact certificates if any (Section 4.3)` to `no exact certificates produced (Section 4.3; records/solves/)`. Replace `In v3` / `the v3 feasibility record` with self-contained wording (e.g., `In earlier runs included in the deposit` / `the deposited floating-point feasibility record`).

**F9 — MINOR**
- **Location:** Section 1.3 ("What is not formalised"), Abstract (`10,738 a priori possible pairs`), and Section 5 (`x ∈ X11\{48,61}`).
- **Problem:** (a) Section 1.3 omits Lemma 2.1 and Corollary 1.2 from its summary of unformalised results, whereas Section 6's Verification table classifies both as `prose`. (b) Calling 10,738 "a priori possible pairs" in the Abstract elides that the four residues $\{2,5,8,11\}$ have already been ruled out (Section 6 more accurately calls them "10,738 admissible pairs"). (c) `X11\{48,61}` in Section 5 lacks math formatting.
- **Suggested fix:** (a) Mention Lemma 2.1 and Corollary 1.2 (prose) in Section 1.3 so §§1.2–1.3 cover all ten numbered results consistently with Section 6. (b) Change `10,738 a priori possible pairs` in the Abstract to `10,738 admissible pairs`. (c) Format `$X_{11}\setminus\{48,61\}$` in Section 5.

**Checked and found correct:** All 10 numbered results (Theorems 1.1, 1.3, 1.4, 2.2, 2.3, 5.1; Corollary 1.2; Lemmas 2.1, 3.1; Proposition 4.1) have unique numbers and appear in the Section 6 Verification table; all PG(4,11) parameters, all 8 printed moment identities in §2, the modular-equality sets $R_{11}(x)$ and index ranges in Table 1, the 32 PG(3,11) $(x,\nu)$ pairs, the sieve derivation and survivor count ($10{,}738 \to 10{,}412 + 326 \to 228 + 98 \to 49$), Table 2 counts/symmetry/size range, Table 3 memberships and solid-count/first-moment checks, the 22 minimal harmful sets of Table 5 and 17 maximal harmless sets (plus the worked example) of Theorem 5.1, the exact-solve runtimes and Lean/fresh-check battery figures against the Appendix Evidence Records, and all `REFRAME` prior-art boundaries against `GATE.md` are verified and consistent.