Verdict: minor revision

F1 (minor) — §1.1, “The reduction from PG(4,11) to integer systems is Theorem B of [CL8], valid for every q.” This clashes with §7, where Theorems 1.1, 1.4, 5.1 and Corollary 1.2 are conditional on that prose result (row generator checked only on trivial classes of PG(4,2) and PG(4,3)). The abstract “So every class … is trivial unless one of these 49 … is realised” still reads as unconditional. Fix: replace “valid for every q” by a statement-scope phrase (e.g. “stated for every q, used here as a hypothesis”) and add one pointer in the abstract or §1.1 to the §7 condition.

F2 (minor) — §1.1, last sentence of the opening paragraph: “So q = 11 is the smallest open prime order.” That undercuts the new q = 7, 8 qualification in the same paragraph (author’s unrefereed preprint). Fix: qualify the “open” claim on [CL8] (e.g. “smallest prime order not treated in [CL8]” / “once [CL8] is granted”).

F3 (minor) — Abstract and §1.1 vs §4.3. Abstract/§1.1 put “two further exact formulations (one in two variants)” at one pair, named (6,1349076). §4.3 has an exact Dantzig–Wolfe master that “the same happens at two other pairs,” plus a cutting-plane dual repair and a stopped multiprecision run. Fix: make the count and the pair list the same in all three places; name which experiments ran only at (6,1349076).

F4 (low) — §4.5, “since their relaxation is infeasible in floating point.” Elsewhere the same statuses are “reported numerically.” Fix: use that wording here too.

Checked: Table 4 vs Tables 2–3 (three intsol, (0,696864) not; all four open); first-pass times vs the four pairs; retry as four aborts; PG(3,11) 288–338 / 20–6718 / 14–162; per-residue 4, 9, 14, 3; FP/priority/needs/only; numbering; q=7,8 preprint; Theorem B conditionality; narrow-search wording.