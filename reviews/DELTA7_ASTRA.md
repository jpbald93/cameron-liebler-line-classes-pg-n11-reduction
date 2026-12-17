**Verdict: minor revision.** Theorem 5.1 no longer relies on treating Table 5 as a per-residue list. The remaining edits concern the scope of the solver runs and what can be inferred from them; they do not change any certified exclusion.

**F1 — Resolved (a). §5, paragraph before Theorem 5.1 and its proof; §6, “What this run re-checked.”** Every harmful set at a fixed residue contains a *globally* minimal harmful set. Thus avoidance of Table 5 places \(F\) inside a tested maximal harmless set for that residue. The 9 and 14 are counts from the separate searches at \(r=3,4\), not counts inferred from Table 5 or from the 17 global maxima. No proof change needed.

**F2 — Minor (b). §1.1, “two further exact formulations”; §4.3, “Two further exact formulations”; §6, final paragraph.** The abstract’s count of two is consistent: the row-scaled master is a variant, not a third formulation. The run locations are compatible but ambiguous. §1.1 can be read as saying *both* formulations ran at other pairs, whereas §4.3 reports additional pairs for the master and §6 mentions only \((6,1349076)\). State in §§1.1 and 6 that both were tried at \((6,1349076)\) and that the master was also tried at two other pairs; identify those two in §4.3 from the run record.

**F3 — Resolved (c). Abstract, “assuming the author’s reduction theorem”; §1.1, “What is used.”** The abstract explicitly conditions the geometric conclusion on the reduction, identified in §1.1 as Theorem B of [CL8]. No change needed.

**F4 — Minor (d). §1.1, “we can solve its linear relaxation in minutes”; §4.3, “This solves the linear relaxation”; §4.5, “integrality would be needed.”** The 42/7 statuses themselves are properly reported as numerical. For consistency, describe the timed computation as *returning a numerical status* in one to six minutes. In §4.5, match §4.3: if feasibility were certified, it would rule out refutation **from that relaxation alone**; integrality **or additional constraints** could still give a refutation.

**F5 — Resolved (e). §1.1, first paragraph, final sentence.** In context, \(11\) is the smallest prime for which the cited results do not settle the conjecture for **all** \(n\ge4\). The sentence no longer claims [CL8] did not treat that order. No substantive change needed.

**F6 — Resolved (f). §1.1, immediately before and after Theorem 1.3.** The obstruction is stated for 11 of 49 representatives and is limited to the counting constraints for which integer witnesses exist. No change needed.

**F7 — Minor overclaim. §4.3, “Outcome,” sentence beginning “Deciding them would need.”** The failed runs do not establish that a different solver or substantially more time is *necessary*, or that another pass cannot succeed. Present these as suggested next experiments, as §4.5 does.

Checked: the six delta items and their cross-section implications in the supplied passages; this was a text comparison, not a rerun of the computations.