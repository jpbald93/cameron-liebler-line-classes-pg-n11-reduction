# Cameron–Liebler line classes of PG(n,11), n ≥ 4: a certified reduction to forty-nine configurations

*Draft v1.2 — 2026-12-17. AFM pipeline candidate: prior-art gate `REFRAME` (the method and the PG(3,11) parameter list are the author's earlier paper; the q = 11 reduction is new, and no earlier certified q = 11 reduction was found in the stated searches); the gate preceded the two new Lean modules and the shipped module was assessed post hoc; independent re-check of the finite content; Lean arithmetic core extended. v1.1 recorded the retry of the four exact line-flag solves; v1.2 applies the fourth review round (overlapping full-remit reviews) and corrects the reporting of the exact-solve record, the row/pattern sizes and the prior-art qualification. Numbers from the pinned Lean tree and the records in the deposit.*

## Abstract

A Cameron–Liebler line class of PG(n,q) is a set of lines whose characteristic vector lies in the row
space of the point–line incidence matrix; equivalently, a Boolean degree one function on the Grassmann
graph. For n ≥ 4 only the trivial classes are believed to exist; this is known for q ≤ 5, for q = 7, 8 (the author's
preprint, not yet refereed), and, assuming an unrefereed computation, for q = 9. We apply the certified counting method to the next
order, q = 11. A class of PG(4,11) has a residue r and a size |L|. Of the 10,738 admissible pairs
(r,|L|), a divisibility sieve removes 10,412, exact Farkas certificates refute 228 more, and 98 pairs
remain, 49 up to complementation. These exclusions concern classes with a non-trivial solid section. So, assuming the author's reduction theorem, every class of PG(n,11), n ≥ 4, is trivial unless one of these
49 explicit configurations is realised. For 11 of the 49 the counting system has non-negative integer
solutions, checked exactly in rational arithmetic; a conditional theorem reduces the conjecture to the
parameters of PG(3,11), whose 32 exact certificates are re-checked here. The line–solid subsystem is
feasible at (0,667584), and the Dantzig–Wolfe relaxation of the line-flag system is reported numerically feasible in
floating point at 42 of the 49 representatives and reported numerically infeasible at 7. Four exact line-flag solves,
and a retry of the same four with power-of-ten row scaling and presolve, end without a certificate, as do two
further formulations, neither of which produced a certificate, so all 49 representatives stay open. The
sieve, moment identities, the complement pairing of the 98 pairs, the 11-pair integer-solution table and
the finite harmful-set combinatorics are formalised in Lean 4 with Mathlib; the geometric and
computational statements are labelled checked computation or prose.

## 1. Introduction

### 1.1 The theorem

Let q be a prime power and n ≥ 3. A set $\mathcal{L}$ of lines of PG(n,q) is a *Cameron–Liebler line class* if its
characteristic vector lies in the real row space of the point–line incidence matrix [CL82; P91; Dru98].
These are the Boolean degree one functions on $J_q(n+1,2)$ [FI19; Ih24]. The *trivial* classes are the empty
set, a point-star $\operatorname{Star}(P)$, the set $\operatorname{Line}(H)$ of lines in a hyperplane,
$\operatorname{Star}(P)\cup\operatorname{Line}(H)$ with $P\notin H$, and their complements. In PG(3,q) many
non-trivial classes are known [BD99; FMX15; FMRXZ21; Ih24]. For n ≥ 4 none is known and none is conjectured
to exist [CL82; FI19]. The conjecture is known for q = 3 [Dru98], q = 4 [GMo14], q = 5 [Mat18; GaMa18] (and
q ≤ 5 with general k [FI19]), q = 7 and q = 8 in the author's earlier, not yet refereed, paper [CL8], q = 9 assuming an
unrefereed computer result of Marshall [Mar26; CL8; PA], and for n large compared with q [Ih23; FI26]. So
q = 11 is the smallest prime order not covered by the results above.

**Theorem 1.1.** Let $\mathcal{L}$ be a Cameron–Liebler line class of PG(4,11) with residue r, and suppose that
some solid section of $\mathcal{L}$ is non-trivial. Then r ∈ {0,1,3,4,6,7,9,10}, and (r,|L|) is one of the 49 pairs
in Table 2 or the complement of one of those 49 pairs.

**Corollary 1.2.** If none of the 49 configurations of Table 2 is realised by a class of PG(4,11) (a class with a
non-trivial solid section and that pair (r,|L|)), then every
Cameron–Liebler line class of PG(n,11), n ≥ 4, is trivial. The same then holds for Boolean degree one functions
on $J_{11}(n,k)$ with n ≥ 5 and 2 ≤ k ≤ n−2, and for Cameron–Liebler line classes of AG(n,11), n ≥ 4: such a class
is then empty, the set of lines through a point, its complement, or the set of all lines.

*What is used.* About PG(3,11) we use the classification of classes with parameter x ≤ 2 [CL82; P91], Metsch's
theorem that there is no class with 2 < x ≤ q [Met10], the modular equality of Gavrilyuk and Metsch [GaMe14], and
Theorem D(d) of [CL8]: a non-trivial class of PG(3,11) has parameter x or 122−x in
{37,40,41,42,45,48,49,50,53,56,57,58,61}. Theorem D(d) is proved in [CL8] by exact Farkas certificates; we
re-check them (Section 6). The reduction from PG(4,11) to integer systems is Theorem B of [CL8], stated for every q and used here as a
hypothesis; Theorems 1.1, 1.4, 5.1 and Corollary 1.2 all rest on it (Section 7).

For q = 7 and q = 8, the pairs left by single Farkas certificates were closed by certified bound tightening and
branch and bound [CL8]. For q = 11 this is impossible at 11 of the 49 representative pairs:

**Theorem 1.3.** At the 11 pairs of Table 3, among them 10 of the 14 open pairs with r = 0, the counting system
$\Sigma_{11}(r,S_r,|L|)$ has a non-negative integer solution with non-trivial solid parameters.

So these 11 configurations cannot be refuted by these counting constraints, whatever solver is used. Closing them needs finer
information, as it did for q = 9 [CL8, Sec. 11]. The natural candidate is the line-flag system of [CL8, Sec. 11],
which has about 346,000 to 540,000 unknowns here. Decomposing it by line type, we can solve its linear relaxation in
minutes (Section 4.3). Many line types are reported numerically impossible, and the relaxation is reported
numerically infeasible at 7 of the 49 representatives and numerically feasible at the other 42; the latter would
need integrality or new information if the numerical feasibility were certified. At four of the seven, exact
reduced-system solves were attempted twice — the first pass as shipped, the retry with power-of-ten row scaling
and presolve — and two further formulations were tried at (6,1349076), the master also at (3,1134966) and (6,1183644); none
produced a certificate (Section 4.3), so all 49 representatives remain open.

Let $A_{11}\subseteq X_{11}$ (Theorem 2.3 below) be the set of x such that PG(3,11) has a Cameron–Liebler line
class with parameter x or 122−x. Known constructions give 48, 61 ∈ $A_{11}$ [FMRXZ21; BD99], and no other element
of $A_{11}$ is known.

**Theorem 1.4.** If $A_{11}\subseteq\{48,61,a\}$ for some $a\in X_{11}\setminus\{37,49\}$, then every
Cameron–Liebler line class of PG(n,11), n ≥ 4, is trivial, and the other conclusions of Corollary 1.2 hold.

In particular the conjecture for q = 11 holds if the known parameters are the only ones. Section 5 lists the sets
of parameters for which our certificates do not suffice.

### 1.2 What is formalised

The Lean 4 development (Lean 4.25.0, Mathlib v4.25.0) is the arithmetic core of the paper, in three modules.
`Segre/CameronLieblerPG11.lean` (the shipped module, 78 lines, six declarations) proves the sieve
`theta2_dvd`, `sieve11`, `sieve11_of_moment`, the admissible-set table `S11_table`, the emptiness
`S11_empty` for residues 2,5,8,11, and complement symmetry `X11_complement` of the 25-element complement-closed
list $X_{11}\cup(122-X_{11})$ (the printed 13-element half; 61 is fixed by 122−x).
`Segre/CLPG11Count.lean` (new) proves:

- complementarity of the 98-pair open table: `openPairs11 = openReps11 ++ openReps11.map comp11`
  (`openPairs11_split`), `comp11` is a fixed-point-free involution on `openPairs11` and every open pair is one
  of the 49 representatives in `openReps11` or its complement (`openPairs11_length`, `comp11_involutive`,
  `comp11_closed`, `comp11_no_fixed`, `open_reps_pairing`);
- the 11-pair integer-solution table `intsol11`: its length, distinctness, membership in the open
  representatives, and the count 10 of 14 for r = 0 (`intsol11_table`);
- the finite combinatorics of the harmful sets: 22 minimal harmful sets `harmful11`, 65 of the 2^11 subsets
  avoid them (`harmless_count`), the 17 maximal harmless sets `maxHarmless11` (`maxHarmless11_ok`), every
  harmless subset lies in one of them (`harmless_covered`), and the finite avoidance implication used in Theorem 1.4 for this encoded
  obstruction list (`single_harmless_thm14`, `thm14_finite`); the identification of `harmful11` with the pipeline
  search output is checked computation;
- the moment identities of Section 2, as the same algebraic identities formalised in [CL8] (`global_solid_second`,
  `global_solid_third`, `global_plane_second`, `global_plane_third`, `global_fourth`, `insolid_plane_second`,
  `insolid_point_second`, `pg3_incident_degree`).

`Segre/Bridge.lean` (new, layer 10) ties the local definitions to their standard meaning for four of the 23
inventory notions (`th2q_eq`, `th3q_eq`,
`nlines11_eq`, `comp11_apply`, `subsetList_iff`, `harmless11_iff`, `open_reps_pairing_iff`). The shipped six
declarations are an instance of [CL8]'s general sieve formalisation and are recorded as post-hoc for that module;
the new declarations were written after the prior-art gate. The interpretation-gap caveat of §6 (layers 1–8 show
proof acceptance, not that every Lean statement matches the prose) applies to this inventory.

### 1.3 What is not formalised

Lemma 2.1, Corollary 1.2, the geometric reduction (Theorem 2.2, from a line class to a solution of $\Sigma_{11}$), the sieving and
Farkas-certificate computations of Theorems 1.1 and 1.4, the harmful-set search of Theorem 5.1, Proposition 4.1
and the integer solutions whose pair table is `intsol11` are checked computation or prose, not Lean. Theorems 1.1,
1.3, 1.4 and 5.1 are labelled accordingly in Section 6. The PG(3,11) parameter list (Theorem 2.3) is a cited input
from [CL8], re-checked computationally here.

## 2. Setup and statements

We follow [CL8]. Let $\theta_d=(q^{d+1}-1)/(q-1)$. For q = 11: $\theta_2=133=7\cdot19$, $\theta_3=1464$ and
$\theta_4=16105$; PG(4,11) has 16,105 points and 16,105 solids, and 1,964,810 lines and as many planes.
A Cameron–Liebler line class $\mathcal{L}$ of PG(4,q) has unique rational point weights $c_P$ with
$\chi_{\mathcal{L}}(\ell)=\sum_{P\in\ell}c_P$ for every line ℓ. Let $C=\sum_P c_P$; then $|L|=\theta_3 C$. Every
solid section is a class of PG(3,q), with parameter $x_T=\sum_{P\in T}c_P$.

**Lemma 2.1** ([CL8, Lemmas 2.2, 2.3]). There is r ∈ {0,…,q}, the *residue*, such that every plane contains
≡ r (mod q+1) lines of $\mathcal{L}$, and $C+qr/(q+1)\in\mathbb{Z}$. Every point has an integer *index* $k_P$ with
$q(q+1)c_P=(q+1)k_P-r$.

By the modular equality applied inside each solid, every solid parameter x satisfies $r\in R_q(x)$, where $R_q(x)$
is the set of residues m mod (q+1) with $\binom{x}{2}+m(m-x)\equiv0$. For q = 11, the *admissible set* $S_r$
consists of the non-trivial parameters left by Metsch's theorem and Theorem 2.3 with $r\in R_{11}(x)$, and the
trivial parameters whose classes have residue r; these are 0,1,$q^2-1,q^2$ for r = 0, and 1,2,$q^2,q^2+1$ for
r = 1 [CL8, Sec. 2.3]. Theorem 2.2 is the general-q statement of [CL8]; in the q = 11 application below $S_r$
is this set.

The counting system $\Sigma_q(r,S,L)$ of [CL8, Definition 3.4] has non-negative integer unknowns: the numbers
$n_k$ of points of index k, $N_x$ of solids with parameter $x\in S$, and $M_j$ of planes with $(q+1)j+r$ lines of
$\mathcal{L}$; and the numbers $a_{k,x}$, $b_{k,j}$, $e_{x,j}$ of incident point–solid, point–plane and plane–solid
pairs of each type. Its equations are the global moment identities up to order four, which come from the Boolean
identity $\chi_{\mathcal{L}}^2=\chi_{\mathcal{L}}$; the local moment identities around each point; the moment
identities inside solids and planes; the incidence identities; and, for trivial parameters, the exact
distributions of indices and plane types.

**Theorem 2.2** ([CL8, Theorem B]). Let $\mathcal{L}$ be a class of PG(4,q) with residue r. If every solid section
of $\mathcal{L}$ is trivial, then $\mathcal{L}$ is trivial. If some solid section is non-trivial, then
$\Sigma_q(r,S,|L|)$, together with $\sum_{x\text{ non-trivial}}N_x\ge1$, has a non-negative integer solution.
Here $S$ is the admissible parameter set of [CL8, Section 2.3]; in the q = 11 application below it is the set
$S_r$ defined above.

The system was validated in [CL8] on all trivial classes of PG(4,2) and PG(4,3), where every unknown was computed
from the geometry and every equation checked exactly. Its rows are generated by the same code for every q.

The moment identities formalised in Lean are the algebraic consequences of $\chi_{\mathcal{L}}^2=\chi_{\mathcal{L}}$
used in [CL8, Lemma 3.1 and 3.3]. With $S_i=\sum_P c_P^i$, $T_i=\sum_T x_T^i$, $P_i=\sum_\pi c(\pi)^i$ and the
tuple decomposition of the proof there: $T_2 = q^3 S_2 + \theta_2 C^2$; $T_3 = \alpha S_3 + \theta_2\theta_3 C
+ (q+1)(C^3-\theta_3 C)$ with $\alpha=\theta_3-\theta_2\theta_3+(q+1)(\theta_3-1)$;
$P_2 = ((q^2+1)\theta_2-\theta_2)S_2+\theta_2 C^2$; $P_3 = \beta S_3+\theta_2\theta_3 C+C^3-\theta_3 C$ with
$\beta=(q^2+1)\theta_2-\theta_2\theta_3+\theta_3-1$; $T_4-qP_4=q^6S_4-q^3\theta_3 C+C^4$. Inside a fixed
solid T with parameter x, write $S_i=\sum_{P\in T}c_P^i$ and $T_i=\sum_{\pi\subset T}c(\pi)^i$ over the planes
of T: then $T_2=q^2S_2+(q+1)x^2$ and $(q^2+q)S_2=\theta_2x-x^2$. The incident-degree identity is the regrouping
$(q^2+q)c_P+x+(q+1)c'=x+(q+1)(qc_P+c')$, with $u_P=(q^2+q)c_P+x$, $w_\pi=(q+1)c'$ and $s(P,\pi)=qc_P+c'$. Lean:
`global_solid_second`, `global_solid_third`, `global_plane_second`, `global_plane_third`, `global_fourth`,
`insolid_plane_second`, `insolid_point_second`, `pg3_incident_degree`.

**Theorem 2.3** ([CL8, Theorem D(d)]). A Cameron–Liebler line class of PG(3,11) with parameter 2 < x < 120 has x
or 122−x in $X_{11}=\{37,40,41,42,45,48,49,50,53,56,57,58,61\}$.

The proof in [CL8] works as follows. By Metsch's theorem and the modular equality, the parameters 12 ≤ x ≤ 61 with
$R_{11}(x)\ne\emptyset$ are those of $X_{11}$ together with 13,16,17,18,21,24,25,26,29,32,33,34. For each of these
twelve and each residue ν ∈ $R_{11}(x)$, the line-pattern system $\Pi_{11}(x,\nu)$ has an infeasible linear
relaxation; this gives 32 exact Farkas certificates (one for each of the 32 pairs (x,ν), since
$\sum_x |R_{11}(x)|=32$ over the twelve parameters). Each certificate is supported on 14 to 162 rows of systems with
up to 6,718 patterns, and has multipliers of at most 199 bits. The supplement contains these certificates; we
re-checked all 32 in exact rational arithmetic against a freshly built system (Section 6). The parameters
48 = (q+1)²/3 and 61 = (q²+1)/2 are realised by known classes [FMRXZ21; BD99].

Table 1 lists the admissible sets $S_r$. Four residues are impossible.

| r | $S_r$ (trivial types in bold) | index range |
|---|---|---|
| 0 | **0**, **1**, 40, 48, 49, 57, 64, 72, 73, 81, **120**, **121** | [−10,11] |
| 1 | **1**, **2**, 41, 49, 50, 58, 65, 73, 74, 82, **121**, **122** | [−10,11] |
| 3 | 37, 42, 45, 58, 61, 66, 69, 82, 85 | [−6,8] |
| 4 | 40, 41, 49, 56, 64, 65, 73, 80 | [−6,8] |
| 6 | 37, 40, 45, 48, 61, 64, 69, 72, 85 | [−6,8] |
| 7 | 37, 50, 53, 58, 61, 74, 77, 82, 85 | [−6,8] |
| 9 | 42, 49, 57, 58, 66, 73, 81, 82 | [−6,8] |
| 10 | 37, 40, 53, 56, 61, 64, 77, 80, 85 | [−6,8] |
| 2,5,8,11 | ∅ | — |

**Table 1.** Admissible solid parameters in PG(4,11) by residue (Lean: `S11_table`, `S11_empty`). The index
range is the arithmetic range of $k_P$ with $0\le x+12k_P-r\le133$ over the listed parameters; it is checked
arithmetic, not a separate Lean declaration.

## 3. Certificates and the reduction

By Lemma 2.1, C = t − 11r/12 with t ∈ ℤ. Put D = 12C ∈ ℤ. Then residues 0 and 1 have 1,343 possible sizes each,
and the other six possible residues 1,342 each; in all there are 10,738 pairs (r,|L|).

**Lemma 3.1 (Sieve).** For a class of PG(4,11), 133 divides D(12−D); equivalently, D ≡ 0, 12, 19, 126 (mod 133).

*Proof.* By [CL8, Lemma 5.1], $\theta_2\mid D(q+1-D)$ for every q; this is the integrality of the second moment of
the point weights. In integral form the second moment says that for some integer s,
$(q^2+q+1)s = qD((q+1)^2(q^2+1)-D)$; modulo $\theta_2$ we have $(q+1)^2\equiv q$ and $q^2+1\equiv -q$, so
$(q+1)^2(q^2+1)\equiv -q^2\equiv q+1\pmod{\theta_2}$; with $\gcd(\theta_2,q)=1$, this gives
$\theta_2\mid D(q+1-D)$. For 133 = 7·19 the four solutions follow by the
Chinese remainder theorem. (Lean: `theta2_dvd` for the conditional form, `sieve11` and `sieve11_of_moment` for
q = 11.) *q.e.d.*

In the computation, the sieve appears as a non-integral right-hand side of the second-moment equation of
$\Sigma_{11}$. It removes exactly the 10,412 pairs excluded by Lemma 3.1. For each of the remaining 326 pairs we
build $\Sigma_{11}(r,S_r,|L|)$ (with the non-triviality row at sizes of trivial classes) and solve its linear
relaxation with HiGHS; branching uses at most six nodes per pair (`MAXNODES=6`). For 228 pairs it is infeasible
at the root (single-node trees); a dual ray converted to exact rationals is then a Farkas
certificate, checked in exact rational arithmetic, with integer multipliers of at most 147 bits. The remaining 98
pairs are those of Table 2, where the computation stopped at its node or time limit; the 10,640 stored trees consist
of the 10,412 sieve leaves and the 228 exact certificate trees. In lattice coordinates the LP
relaxation solves to optimality for 48 of the 49 representatives; for (4,1234640) HiGHS returns no status
(Table 2 caption and `runs/p11`). The checker rebuilds every system from scratch and re-checks every certificate; it reports all
10,640 refutations valid and lists exactly these 98 pairs as open. A second, freshly written checker reproduced
these counts and all 228 leaf certificates in exact arithmetic (Section 6).

| r | \|L\| (with C = \|L\|/1464) |
|---|---|
| $0$ | $667584$, $696864$, $778848$, $780312$, $862296$, $891576$, $973560$, $975024$, $1057008$, $1086288$, $1168272$, $1169736$, $1251720$, $1281000$ |
| $3$ | $632814$, $634278$, $716262$, $745542$, $910974$, $940254$, $1022238$, $1023702$, $1105686$, $1134966$, $1300398$, $1329678$ |
| $4$ | $732488$, $761768$, $843752$, $845216$, $927200$, $956480$, $1038464$, $1039928$, $1121912$, $1151192$, $1233176$, $1234640$ |
| $6$ | $681492$, $682956$, $764940$, $794220$, $959652$, $988932$, $1070916$, $1072380$, $1154364$, $1183644$, $1349076$ |

**Table 2.** The 49 pairs up to complementation, not refuted by the certified counting-system pipeline. The
complement of a class with residue r and size |L| has residue (1−r) mod 12 and size 1,964,810−|L|. This gives the 49
further pairs with r ∈ {1,10,9,7}, which were computed separately and agree (Lean: `openPairs11_split`,
`comp11_closed`). The 48/one LP-status split is recorded by the computation in `runs/p11`; the one unresolved
HiGHS status at (4,1234640) does not affect the exact certificates.

*Proof of Theorem 1.1.* Let $\mathcal{L}$ be a class with residue r and a non-trivial solid section. By Theorem 2.3
and the modular equality, every solid parameter lies in $S_r$; so r ∉ {2,5,8,11} by Table 1. By Theorem 2.2,
$\Sigma_{11}(r,S_r,|L|)$ with the non-triviality row has a non-negative integer solution. For every pair not in
Table 2 and not the complement of one, we have shown that no such solution exists: by Lemma 3.1, or by an exact
Farkas certificate. *q.e.d.*

*Proof of Corollary 1.2.* Suppose none of the configurations is realised. If a class L of PG(4,11) had a non-trivial
solid section, then by Theorem 1.1 either L or its complement would realise one of the 49 configurations of
Table 2. So every solid section is trivial, and
$\mathcal{L}$ is trivial by Theorem 2.2. For n ≥ 5 and the Grassmann graphs, $J_{11}(5,2)$ is then degree-one
trivial, and this passes to $J_{11}(n,k)$ for all n ≥ 5 and 2 ≤ k ≤ n−2 [Fil26, Prop. 4.1, Lemma 4.2, Cor. 4.3], as
in [CL8, proof of Theorem A]. The affine statement follows from [DIMS21, Thm. 1.2]. *q.e.d.*

## 4. The remaining configurations

*Structure.* In each residue class the open sizes come in a regular pattern. For r = 0, the values of
C = |L|/1464 are symmetric about 665.5, and they fill all four classes of D = 12C modulo 133 allowed by Lemma 3.1.
The other residues do not all share this within-residue reflection; their pairing is the proved between-residue
complement map of Table 2. The r = 6 row has 11 open pairs, one fewer than r = 3 and r = 4. All open pairs lie in the middle range 0.31 ≤ |L|/1,964,810 ≤ 0.69,
away from the sizes of trivial classes.

### 4.1 Integer solutions of the counting system

We use the lattice reformulation of [CL8, Sec. 5.3]. Let Az = b be the equations of $\Sigma_{11}$. Every integer
solution is $z=z_0+Q^{\mathsf T}w$ with w ∈ ℤ^d, where $z_0$ is one integer solution and the rows of Q are a basis
of the integer kernel of A. The lattice dimension d is 161 for r = 0, 156 for r = 3,6 and 144 for r = 4. The
bounds 0 ≤ z ≤ u and the inequalities become a polytope P ⊂ ℝ^d, and integer solutions of $\Sigma_{11}$ are the
integer points of P.

In the coordinates w, the polytope P is long and thin in many directions, and branch and bound or CP-SAT make no
progress. We therefore change the basis of ℤ^d once more, now adapted to the shape of P. (1) Sample about 400
vertices of P by optimising random linear objectives, and let Σ be their covariance matrix. (2) LLL-reduce ℤ^d
with respect to the quadratic form $c\mapsto c^{\mathsf T}\Sigma c$; the reduced basis consists of integer
directions c along which P is narrow. (3) In these coordinates v = Uw (U unimodular), compute the range of each
$v_i$ over P and solve the integer program with HiGHS [HH18].

This follows Aardal, Hurkens and Lenstra [AHL00], who reduce with respect to the equations and the box; here the
reduction uses the shape of P itself [LLL82]. At (0,667584), after certified bound tightening (Section 4.4), the
narrowest direction we found has width about 30 and the median width is about 10⁵. So P is wide in every direction
we tested, and integer points are easy to find. Without bound tightening, the integer program was solved in under
ten minutes at each pair of Table 3. Each solution is mapped back to the unknowns of $\Sigma_{11}$ and checked
against every row and every bound in exact integer arithmetic. This proves Theorem 1.3. At (0,696864),
(0,1168272) and (0,1251720) the search stopped at its time limit, and we did not run it at (0,1281000) or at
the other open pairs with r ∈ {3,4,6}, apart from (3,632814).

| (r,\|L\|) | indices | solids by parameter (trivial parameters omitted) |
|---|---|---|
| (0,667584) | −2,…,6 | N₄₀=13801, N₄₈=1920, N₄₉=65, N₅₇=102, N₆₄=3, N₇₂=86, N₇₃=93, N₈₁=6 |
| (0,862296) | −2,…,4 | N₄₀=5, N₄₈=292, N₄₉=7451, N₅₇=7892, N₆₄=5, N₇₂=445, N₇₃=4, N₈₁=3 |
| (0,1086288) | −3,…,3 | N₄₀=2, N₄₈=10, N₄₉=407, N₅₇=29, N₆₄=7960, N₇₂=7457, N₇₃=191, N₈₁=40 |
| (3,632814) | −2,…,6 | N₃₇=11950, N₄₂=423, N₄₅=3540, N₅₈=8, N₆₁=31, N₆₆=86, N₆₉=8, N₈₅=59 |
| other | — | (0,L) for L ∈ {778848, 780312, 891576, 973560, 975024, 1057008, 1169736} |

**Table 3.** Integer solutions of $\Sigma_{11}$ (Theorem 1.3): the four rows above and the seven pairs in the last
row, 11 pairs in all; all unknowns are in the supplement (`runs/intsol`). The list of 11 pairs is formalised as
`intsol11` (`intsol11_table`).

The solutions use many parameters at once, and they are generic points of P rather than structured objects. For
q = 9 the integer solutions at the open pairs pointed to sets of type (2,5) and affine sets of type (3,6) [CL8,
Sec. 11]. We see no such structure here.

### 4.2 Line types and solid sections

The line-flag system of [CL8, Sec. 11] adds to $\Sigma_q$ the numbers $\ell_t$ of lines of each *index type* t,
the multiset of the indices of the points of a line. It also adds the numbers $\mu_{t,x}$, $\lambda_{t,j}$ and
$\nu_{t,x,j}$ of incident pairs line–solid and line–plane and of flags line–plane–solid, with equations (F1)–(F4)
there. Among them is the pattern condition: a line of type t lies in a solid of parameter x only if the line
pattern of [GaMa18] allows it.

**Proposition 4.1.** At (0,667584) the subsystem of the line-flag system formed by $\Sigma_{11}$, the line types,
and the line–solid pairs $\mu_{t,x}$ (equations (F1), the two μ-equations of (F2) and the solid equations of (F4)
in [CL8]) has a non-negative rational solution.

SoPlex [GSW16] found such a solution in exact rational arithmetic, on 34,549 equations in 61,664 unknowns, in five
to thirteen minutes (the range is over repeated runs on the two host machines). The solution has 263 non-zero entries; it is in the supplement and re-checked row by row by
`check_ls.py` (and confirmed by the shipped `verify.sh` run here).

### 4.3 The line-flag system by decomposition

The full line-flag system is large: 346,806 unknowns and 262,492 equations at (0,667584), and between 11,473 and
48,658 line types at the open pairs. Neither HiGHS (dual simplex, 15 minutes) nor SoPlex (floating-point simplex,
40 minutes and 10⁵ iterations) solved its linear relaxation directly. But it has a block structure. The equations
(F2) and (F3) of [CL8] involve only the unknowns $\ell_t$, $\mu_{t,\cdot}$, $\lambda_{t,\cdot}$,
$\nu_{t,\cdot,\cdot}$ of one line type t, and they are homogeneous. The other equations (those of $\Sigma_{11}$,
(F1) and (F4)) link the line types; there are only 876 to 1,315 of them.

*Screening: most line types are reported numerically impossible.* If the block equations of t have no non-negative real solution with $\ell_t=1$,
then $\ell_t=0$ in every solution, and with it all unknowns of t. The screening reports that this applies to all but 1,181
to 2,895 line types at the open pairs, and to 15,189 of the 16,916 at (0,667584). (These counts come from one small linear program per
line type, in floating point; the certificates below do not use them.)

*Dantzig–Wolfe decomposition.* The master problem has the linking equations, the unknowns of $\Sigma_{11}$, one
column for each generated point of a block (normalised by $\ell_t=1$), and artificial variables; pricing is one
small linear program per line type. This solves the linear relaxation of the line-flag system in one to six
minutes per pair (floating point; the counts of removed line types are numerical guidance as well). In floating
point it is reported numerically infeasible at the seven pairs
(0,696864), (3,632814), (3,1134966), (4,732488), (4,1121912), (6,1183644), (6,1349076), and numerically feasible
at the other 42 representatives (phase-one value below 10⁻⁷). So the seven are the priority candidates for an exact
LP refutation from this relaxation; at the other 42 the relaxation is reported feasible in floating point, and if
that feasibility held exactly, an exact refutation from this relaxation alone would be excluded and integrality or
new information would be needed.

*Exact certificates.* The floating-point duals of the master are not accurate enough for a certificate: the bound
$\ell_t\le1,964,810$ magnifies every rounding error in a block. We therefore solve the *reduced* system (the line
types above and the block unknowns that vanish in every block point removed; between 59,683 × 33,303 and
96,712 × 56,293) exactly with SoPlex, keep its multipliers on the linking equations, and recompute the multipliers of
every block exactly from a small linear program. A successful lift, checked against the full system, would give a Farkas
certificate, checked by `check_certs.py` like the certificates of [CL8]. In earlier runs included in the deposit,
exact single-threaded SoPlex runs at (0,696864) and (3,632814) had run for more than an hour each without
finishing, so no pair was removed.

*Exact solves in this revision.* We ran four exact reduced-system solves with SoPlex 8.1.0 built from source
(GMP 6.3.0, Boost 1.88): (3,1134966), (4,1121912), (6,1183644) and (6,1349076). We did not retry (0,696864) and
(3,632814), and did not attempt (4,732488). In the first pass the reduced system was passed as it stands, with
presolve off; all four stopped without an exact certificate, at 4028 s, 5678 s, 2999 s and 2369 s respectively.
The failure text of the first pass was not captured for all four (logging was added afterwards). Details are in
`RECORD_SOLVES.md` and `records/solves/`.

The retry divides every row of the reduced system by the power of ten nearest the magnitude of its largest
coefficient — the raw system
mixes coefficients up to 7.2 × 10⁹ with right-hand sides up to 1.15 × 10¹³ — and enables presolve. All four abort
again inside the solver's own floating base solve: (3,1134966) after 356,035 iterations and 2422 s, (6,1183644)
after 320,933 iterations and 1536 s, (6,1349076) after 341,516 iterations and 1811 s, and (4,1121912) after
358,542 iterations and 2830 s. Three report "Basis is singular (numerical troubles, feastol = 1e-09,
opttol = 1e-09)" and one "Abort solving due to looping"; each ends with status `error [unspecified]` and no
rational dual. The primal infeasibility keeps decreasing (6.6 × 10⁻⁴ at (4,1121912)) while the phase-one value
stalls, so the abort is a conditioning failure inside the exact solve's floating start, not an infeasibility
certificate and not evidence of feasibility.

*Two further formulations (one in two variants: an exact master, and a row-scaled master with exact packed
pricing).* An exact Dantzig–Wolfe master over the 876–923 linking equations, with exact
block pricing, drives its phase-one value from 125,207 to 24,929 over seven rounds and then fails in the degenerate
master itself; the same happens at (3,1134966) and (6,1183644). A row-scaled master with exact packed pricing solves in
floating point and generates 283 to 400 columns per round, but its master becomes numerically unusable at round 2; written with an exact rational master it fails at once
with the same singular basis.
The informative attempt is a cutting-plane repair of the dual in the linking-row multipliers: start from the
floating-point Dantzig–Wolfe duals, price every line type exactly, add the maximising block points as cuts, and
solve the small exact LP in 923 free multipliers, 712 base variables and 356 base equations. It moves the Farkas
margin from −2.80 × 10¹⁰ to −1.18 × 10³ and drives every one of the 1,181 live line types to an exact price of
+5.09 × 10⁻⁷, which is the reciprocal 1/1,964,810 of the bound ℓ_t ≤ 1,964,810 to three figures; multiplied
out, the remaining price costs about 1 per line type, which is the bound-magnification effect named above. It is a
diagnostic, not a certificate: the margin stays negative. Multiprecision mode
(`--arithmetic=2`) ran for an hour without an exception but far from convergence and was stopped; it is recorded
as inconclusive, not as evidence either way.

*Outcome.* No run on any of the three routes produced a certificate. The four pairs, and (0,696864), (3,632814)
and (4,732488), remain open: no pair is removed in this revision, Table 2 still has 49 representatives, and the
seven reported numerically infeasible candidates stay undecided. The retry does not settle whether their relaxation is
feasible — a very flat dual or a genuinely infeasible LP would both be consistent with the failed runs. Deciding
them would need a different exact solver, or substantially more exact simplex time than this stack has had, not
another pass of the same stack. The full table, failure texts and diagnostic numbers are in `records/RECORD_SOLVES_retry.md`.

*A warning about floating point.* The interior-point solver of HiGHS reported the full line-flag system
infeasible at all 14 open pairs with r = 0, in about a minute each; by the decomposition, 13 of these 14 are
reported numerically feasible. It reported the same for the subsystem of Proposition 4.1, which is feasible. At this size and with
coefficients up to 10¹⁰ and right-hand sides up to 10¹³, a floating-point infeasibility status carries no weight. None
of our results depends on one:
every refutation is an exact certificate, and every feasibility claim used as a result is an exact rational
solution; the floating-point statuses are guidance only.

### 4.4 Certified bound tightening in lattice coordinates

Bound tightening [CL8, Sec. 5.3] proves bounds $z_j\le U$ by showing that $z_j\ge U+1$ has no real solution. In
[CL8] each bound was certified by an exact SoPlex solve; on $\Sigma_{11}$ this takes one to two minutes per bound.
We now certify bounds from floating-point information, in the w-coordinates. HiGHS maximises $z_j$ over P. At the
optimal basis, d constraints of P are active. We solve the d × d system $\sum_i y_i a_i=Q_{\cdot j}$ on these
constraints exactly (FLINT). Then $z_j\le(z_0)_j+\sum_{y_i>0}y_i u_i+\sum_{y_i<0}y_i l_i$ for every real point,
where $l_i,u_i$ are the bounds of constraint i. The bound is accepted only if this exact value is less than U+1. A
pass over all unknowns takes one to three minutes. Table 4 shows the fixpoints at four pairs. Three of them, (0,667584), (0,778848) and (0,780312), are among the
11 pairs of Table 3, whose counting system has an exactly checked integer solution, so no contradiction can occur
there; the fourth, (0,696864), is not. All four are open pairs of Table 2 and remain open: a counting solution is
not a geometric realisation, and Theorem 1.3 asserts none.

| (r,\|L\|) | certified bounds | unknowns fixed | time | reduced dimension |
|---|---|---|---|---|
| (0,667584) | 399 | 84 of 484 | 92 s | 123 |
| (0,696864) | 394 | 113 of 484 | 104 s | — |
| (0,778848) | 404 | 58 of 484 | 150 s | — |
| (0,780312) | 405 | 57 of 484 | 174 s | — |

**Table 4.** Certified bound tightening in lattice coordinates (`lobbt.py`): all four runs end at a fixpoint with
no contradiction detected (the reported feasibility is numerical, not an exact witness).

### 4.5 How to finish

Three possible routes remain. *The line-flag system.* The seven pairs of Section 4.3 are candidates for exact certificates,
since their relaxation is reported numerically infeasible. At four of them the reduced solves fail in the solver's own
conditioning; the exact Dantzig–Wolfe master stops in its degenerate master, and the cutting-plane repair of the
dual stops at the bound-magnification barrier (Section 4.3). A different exact solver, or much more exact simplex
time, is the next experiment this route suggests. At the other 42 its linear relaxation is reported numerically feasible in floating
point, so, if that reported feasibility were exact, a refutation from this relaxation alone would be excluded,
and integrality or additional constraints would be needed: every unknown is a count. *Solid types.* Use the Dantzig–Wolfe method of [PA]: one column
per possible index distribution of a solid, with exact pricing. *Classes of PG(3,11).* By Theorem 5.1, the case
q = 11 is settled by any result showing that $A_{11}\setminus\{48,61\}$ contains none of the sets of Table 5, for
example a classification of the classes of PG(3,11) with parameters 37 and 49 together with suitable pairs.

## 5. Which classes of PG(3,11) are needed

For a set $A\subseteq X_{11}$ let $S_r(A)$ consist of the parameters x with x or 122−x in A and $r\in R_{11}(x)$,
together with the trivial parameters of residue r. If every non-trivial solid section of a class has its parameter
(up to complement) in A, then the counts of the class satisfy $\Sigma_{11}(r,S_r(A),|L|)$: the derivation in [CL8]
only needs S to contain every parameter that occurs, and the unknowns of the other parameters are zero. In
particular the system for a smaller A is the system for a larger A with some unknowns set to zero, so a refutation
for A covers every subset of A.

*Proof of Theorem 1.4.* We ran the pipeline of Section 3 for the ten sets A = {48,61} and A = {48,61,a} with
a ∈ {40,41,42,45,50,53,56,57,58}, for all residues (branch and bound with at most six nodes, exact Farkas
certificates at the leaves). Every pair (r,L) is refuted, except (1,1185962) for each A. This pair is the
complement of (0,778848), which is refuted for the same A; since the set A ∪ (122−A) is closed under complements,
the complement of a class realising (1,1185962) would realise (0,778848). The checker rebuilds all systems and
re-checks all certificates, including this complementation step; its verdict is "all pairs certified" for each of
the ten sets. So under the hypothesis every solid section is trivial, and we conclude as in the proof of
Corollary 1.2. *q.e.d.*

Theorem 1.4 is the simplest case of the following statement. Call a set $F\subseteq X_{11}\setminus\{48,61\}$
*harmful for a representative residue* r ∈ {0,3,4,6} if the pipeline with A = {48,61} ∪ F leaves some pair
(r,L) open for that residue. Only the additional parameters $x\in X_{11}\setminus\{48,61\}$ with
$r\in R_{11}(x)\cup R_{11}(122-x)$ are relevant for r; there are six or seven for each residue. For each
representative residue we tested the sets of relevant parameters in order of size, skipping supersets of harmful
sets, until every set was either tested or contained a harmful one. This took 162 runs of the pipeline, each for
a single residue and under a minute; the per-residue lists are the records `runs/harm/r*_*/`, and §6 counts the
30 maximal harmless run directories (4, 9, 14 and 3 for r = 0, 3, 4, 6). Table 5 lists the inclusion-minimal harmful sets over all four residues; a set harmful at one residue need not
be minimal there, so the per-residue families are larger (19 and 23 minimal harmful sets at r = 3 and r = 4), and
the maximal harmless sets of r = 3 and r = 4 are 9 and 14. The complementary residues are covered by passing to
complements, not by a claim that raw solver outcomes are symmetric.

**Theorem 5.1** (assuming Theorem 2.2). If $A_{11}\setminus\{48,61\}$ contains none of the sets of Table 5, then every Cameron–Liebler
line class of PG(n,11), n ≥ 4, is trivial. Among the $2^{11}$ subsets of $X_{11}\setminus\{48,61\}$, 65 contain none
of the sets of Table 5. Their maximal elements are the 14 sets of size three or four
{41,42,45,56}, {41,42,45,58}, {41,45,56,58}, {41,53,56,58}, {42,45,56,57}, {42,45,56,58}, {41,42,53}, {41,45,53}, {42,50,53}, {42,50,56}, {42,53,57}, {45,53,57}, {50,53,56}, {53,56,57},
together with the three pairs {40,42}, {40,45}, {40,56}. For example, every class of PG(n,11), n ≥ 4, is trivial if every
class of PG(3,11) has a parameter in {0,1,2,42,45,48,56,58,61,64,66,74,77,80,120,121,122}.

*Proof.* Let $\mathcal{L}$ be a class of PG(4,11) with residue r. If every solid section of $\mathcal{L}$ is trivial,
then $\mathcal{L}$ is trivial by Theorem 2.2. Otherwise r ∉ {2,5,8,11} by Theorem 2.3 and Table 1, and replacing
$\mathcal{L}$ by its complement if necessary we may assume r ∈ {0,3,4,6} (the complement has residue (1−r) mod 12,
and the set of parameters is closed under complements).
Let $U_r\subseteq X_{11}\setminus\{48,61\}$ be the set of additional parameters relevant for r and put
$F=(A_{11}\setminus\{48,61\})\cap U_r$. Then F contains no set harmful for representative residue r, so it lies
in a maximal such set M. The search tested the relevant sets in order of size and skipped a set only when it contained one already
found harmful. Table 5 lists the inclusion-minimal harmful sets over all residues, so every harmful set at any
residue contains one of them; F therefore contains no harmful set, and the tested maximal harmless set M that
contains F was certified. The search ran the pipeline for every maximal M, and it refuted every pair with residue r and a non-trivial solid section;
the certificates are re-checked. Since $S_r(A_{11})\subseteq S_r(\{48,61\}\cup M)$, the class has only trivial
solid sections, and it is trivial on PG(4,11). The passage to PG(n,11), n ≥ 4, and to the Grassmann and affine
statements is the same as in the proof of Corollary 1.2. *q.e.d.*

| size | minimal harmful sets F (residues r at which F leaves pairs open) |
|---|---|
| $1$ | \{37\} $(6)$, \{49\} $(0)$ |
| $2$ | \{40,41\} $(0)$, \{40,50\} $(0,6)$, \{40,53\} $(6)$, \{40,57\} $(0)$, \{40,58\} $(0)$, \{41,50\} $(0)$, \{41,57\} $(0)$, \{45,50\} $(6)$, \{50,57\} $(0)$, \{50,58\} $(0,6)$, \{57,58\} $(0)$ |
| $3$ | \{40,42,45\} $(3)$, \{40,42,56\} $(3)$, \{40,45,56\} $(3)$, \{42,45,53\} $(3)$, \{42,53,56\} $(3)$, \{42,53,58\} $(3)$, \{45,53,56\} $(3)$, \{45,53,58\} $(3)$ |
| $4$ | \{41,42,56,58\} $(4)$ |

**Table 5.** The minimal sets $F\subseteq X_{11}\setminus\{48,61\}$ for which the representative-residue
procedure with A = {48,61} ∪ F leaves pairs open (residues r ∈ {0,3,4,6} represent the complementary pairs).
Every set of parameters containing none of them is covered by Theorem 5.1. (Lean: `harmful11`, `maxHarmless11`, `harmless_count`,
`harmless_covered`.)

The sets in Table 5 are harmful for our certificates, which does not mean that the corresponding configurations
exist. With the pipeline settings of Section 3 we used at most six branch-and-bound nodes per pair. Several open
pairs may close with deeper search, which would change the minimal-obstruction table (eliminating a small
obstruction can expose larger minimal ones); it would not weaken the theorem.

## 6. Verification

Every numbered result is one of: a Lean 4 theorem, a checked computation re-run here from the deposit, or a prose
proof. No proof uses a floating-point verdict.

| result | kind | where it is checked |
|---|---|---|
| Lemma 2.1 | prose | [CL8] Lemmas 2.2, 2.3 |
| Lemma 3.1 (conditional arithmetic form), Table 1 sets | Lean 4 | `Segre/CameronLieblerPG11.lean` (`theta2_dvd`, `sieve11`, `sieve11_of_moment`, `S11_table`, `S11_empty`, `X11_complement`); the geometric moment premise is cited from [CL8] |
| complementarity of Table 2 (`openPairs11_split`, `open_reps_pairing`), `intsol11` table, harmful-set combinatorics, moment identities | Lean 4 | `Segre/CLPG11Count.lean`; bridges in `Segre/Bridge.lean` |
| Theorem 1.1: $10{,}738 \xrightarrow{-10{,}412} 326 \xrightarrow{-228} 98$, 49 complement orbits | checked computation | `verify.sh`; fresh `checks/fresh_check.py` |
| Theorem 1.3, the 11 integer solutions | checked computation | `check_intsol.py`; fresh `checks/fresh_check.py` |
| Theorem 1.4 and Theorem 5.1 (certificates for the conditional runs) | checked computation | `verify.sh` steps 6–7; finite combinatorics in Lean |
| Theorem 2.3, the 32 PG(3,11) certificates | checked computation | `check_gm.py`; fresh `checks/fresh_gm_check.py` |
| Proposition 4.1, line–solid rational solution | checked computation | `check_ls.py` (exact rational vector) |
| Section 4.3 Dantzig–Wolfe feasibility (42/49) | floating-point guidance only | `runs/dwfull/summary.txt`; no exact certificates produced (Section 4.3; `records/solves/`, `records/solves_retry/`) |
| Section 4.3 exact line-flag solves, first pass, retry and further formulations | run record, negative | `RECORD_SOLVES.md`; `records/RECORD_SOLVES_retry.md`; logs shipped; diagnostic figures not independently reproducible from the deposit; no certificate at any of the four pairs or from the further formulations |
| Table 1 index ranges, Table 4, lattice dimensions, per-type LP counts, multiplier sizes, system sizes | shipped record / checked arithmetic | not independently re-derived by the fresh checker; Table 4 not re-run |
| geometric reduction Theorem 2.2, Corollary 1.2 | prose, citing [CL8] and cited results | this paper |

*The Lean module.* The literals `openReps11`, `openPairs11`, `intsol11`, `harmful11` and `maxHarmless11` were
compared mechanically with `open_pairs.json`, the 11 pairs of Table 3 and the maximal harmless sets of
Theorem 5.1 by `checks/lean_literal_compare.py` (all equal; the run is recorded in `VERIFICATION.md`).
The tree was rebuilt at Lean 4.25.0 and Mathlib v4.25.0 (commit `1ccd71f89c`): 866 build
jobs, three modules, no `sorry`. `gate.sh` reports **PASS (57 declarations, standard axioms only)**; the 57 are all
public declarations of the three `Segre` modules, including helper definitions and auxiliary lemmas not printed
in §1.2. The sweep over all constants of the three modules finds no nonstandard axiom. The tamper suite rejects **6/6** planted
defects. Layers 1–9 of the AFM battery: baseline build 3/3 files; conclusion mutations 113/118 rejected, with 5
survivors all in the literal list of `single_harmless_thm14` / `thm14_finite` (a changed literal list still gives a
true statement, so they are benign statement-weakenings, not proof gaps); contradiction probe 0 contradictory
(9 probed); hypothesis ablation 16 needed, 0 unused, 0 skipped; unused-variable linter 0 warnings; satisfiability
layer 8 was not effective here: it picked up 0 hypothesis-bearing statements to certify (0 unresolved; the
optional local-model pass was skipped with `--fast`), so the hypothesis-consistency check is limited to those two diagnostics — the
contradiction probe (9 statements) and the 16 hypothesis-ablation jobs — which can detect inconsistency but do not
exhibit a satisfying assignment; bridge inventory 4 of 23 notions bridged, 19 concrete
list/function notions remain unbridged (listed in the deposit's layer 9 inventory). Layers 10–12 are recorded in `LAYER10_BRIDGES.md`, `STATEMENT_SHEET.md` and
`REVIEW_TRIAGE.md`; layer 13 is reported in `LAYER13_BLIND.md` (partial: five algebraic statements blind-restated, four
bidirectional and one one-way comparison; the finite list computations were not blind-restated). Coverage limit: layers 1–8 show the proofs are accepted and
axiom-clean, not that the Lean statements mean what the prose says; that interpretation gap is addressed only in
part by the bridges, the statement sheet and the reviews.

*What this run re-checked.* The shipped `verify.sh` was run on a fresh copy and printed **ALL CHECKS
PASSED** (checksums, sieve cross-check 326/10,738, 32 PG(3,11) certificates, 10,640 trees / 98 open pairs, 11
integer solutions, ten conditional runs, 30 frontier run directories, the maximal sets actually tested (4, 9, 14 and 3 for r = 0, 3, 4, 6; the 17
maximal harmless sets are the global maxima of Theorem 5.1), Proposition 4.1). Independently, a checker
written from the paper's definitions without importing the shipped modules reproduced:

- 10,738 admissible pairs, 326 sieve survivors, 98 open pairs, 49 representatives; Table 1 parameter sets and
  Table 2 exact;
  complement fixed-point-free and closed on the 98 pairs;
- all 10,640 refutation trees and all 228 leaf Farkas certificates valid in exact rational arithmetic (smallest
  normalised margin 239,767);
- all 11 integer solutions valid (integers in bounds, every row of a freshly built $\Sigma_{11}$ exact, a
  non-trivial solid parameter used) and equal to the 11 pairs of Table 3;
- the 22 minimal harmful sets of Table 5, 65 avoiding subsets, the 17 maximal harmless sets of Theorem 5.1;
- all 32 PG(3,11) certificates valid against a freshly built line-pattern system (systems of 288–338 rows and 20–6,718
  patterns; certificate supports of 14–162 rows as shipped).

The only discrepancy found in the shipped package, among the comparisons performed, is descriptive: `verify.sh` takes about 12 minutes on two cores
here, not 60. No number in the checked core failed to reproduce: the counts, Table 1 parameter sets, Tables 2, 3 and 5,
certificates, integer solutions and harmful-set list all matched. The figures not re-derived by the fresh checker are Table 4,
the lattice dimensions, the per-type LP statistics of Sections 4.1 and 4.3, the 162/30 run counts, the 42/7
Dantzig–Wolfe summary, the multiplier sizes (147 and 199 bits), the Proposition 4.1 system size (34,549 × 61,664,
263 non-zeros), the full line-flag size (346,806 unknowns and 262,492 equations at (0,667584)), the 876–1,315
linking equations and the 11,473–48,658 line types, which are shipped records; Table 4 was not re-run. The
floating-point statuses of the pattern systems were not re-run either. The ten conditional-run and
30 maximal-harmless certificate sets were re-checked by the shipped `verify.sh`; the fresh checker covered only the
harmful-set combinatorics, not those certificates. The four exact line-flag solves of Section 4.3 were run again
here, first as shipped and then with power-of-ten row scaling and presolve, and two further exact formulations were
tried at (6,1349076); none produced a certificate, and the record, with the solver logs, is
`records/RECORD_SOLVES_retry.md`. No theorem or certified exclusion depends on a
floating-point verdict, and the outcome of the retry removes no pair.

## 7. Prior art and what is not claimed

The prior-art gate (`GATE.md`, `SCOUT.md`, 16 December 2026) froze 22 claim rows before this task's Lean files
were written and signed **REFRAME**. The method (Theorem 2.2, the system $\Sigma_q$ and the line-pattern system
$\Pi_q$), the PG(3,11) parameter list (Theorem 2.3, 32 certificates), the general sieve `theta2_dvd`, the moment
identities and Farkas soundness are the author's earlier paper [CL8] (Zenodo 10.5281/zenodo.25093408); they are
cited and used as instances, not claimed as new. The shipped Lean module is post-hoc for this gate; the new
declarations were written after it.

What the searches found: arXiv `all:"Cameron-Liebler"` returns 33 papers (newest 2503.08260 on Klein quadrics;
survey 2411.16288), none with a PG(4,11) reduction; arXiv `abs:"Cameron-Liebler" AND abs:"11"` 0; GitHub Lean code
search 0; the Mathlib pin 1ccd71f89c has no Cameron–Liebler file and no Farkas lemma (only unrelated convex-cone
duality and Plücker Grassmannian files); the 2026-12-09 full scout found no development in AFP, HOL Light,
Rocq or Mizar. Filmus's Lean repository `YuvalFilmus/grassmann-degree-one` formalises the Grassmann-scheme
exposition, not the PG(4,11) tables. The fresh re-query was a two-minute window (18:09–18:11Z) and relies on the 2026-12-09 full scout for the
library coverage. The string search is narrow: it does not retrieve work that uses only the "Boolean degree one"
language, and two such 2026 items in the bibliography came from the full scout, not from this re-query; the
q = 11 claim rests on the absence of a PG(4,11) reduction in both, not on the string search alone. Gaps: Zenodo API returned HTTP 403 on 2026-12-16; zbMATH/paywalled issues were not re-queried; a
private development cannot be excluded.

What may be claimed: the certified reduction and its exact tables at q = 11; the conditional theorems and the
harmful-set table; Proposition 4.1; the deposited floating-point feasibility record (labelled guidance); the new finite
Lean declarations. What may not: the method, the PG(3,11) list or the general sieve as new. To our knowledge this
is the first certified reduction of the q = 11 case in the stated searches; we claim no priority over the method.

What is not claimed: an unconditional proof for q = 11, the existence or non-existence of any of the 49
configurations, or any floating-point feasibility status as a theorem. Theorems 1.1, 1.4, 5.1 and Corollary 1.2
are conditional on Theorem B of [CL8], a prose result whose row generator was validated only on the trivial
classes of PG(4,2) and PG(4,3). The package is not published, tagged or
uploaded to Zenodo; that is the author's step.

## 8. Acknowledgements and use of AI

A large-language-model AI assistant was used to write the Lean proofs and the Python
checking scripts, to run the prior-art searches, the numerical checks and the verification
battery, and to draft this paper. The research idea, the choice of problem and the
direction of the work were the author's, and the assistant worked under the author's
direction throughout. The author reviewed the paper, checked each numbered statement
against its informal counterpart by hand, and takes responsibility for all content. Every
formalised statement is checked by the Lean kernel; where a numbered result has no Lean
formalisation, the paper says so in its verification section.

## References

* [AHL00] K. Aardal, C. A. J. Hurkens, A. K. Lenstra, *Solving a system of linear Diophantine equations with lower and
  upper bounds on the variables*, Math. Oper. Res. 25 (2000) 427–442.
* [CL8] J. Bald, *Cameron–Liebler line classes of PG(n,7) and PG(n,8), n ≥ 4: a certified reduction to integer
  programs*, preprint (2026), doi:10.5281/zenodo.25093408. Cited as [CL8].
* [PA] J. Bald, *Affine two-intersection sets and Cameron–Liebler line classes, with an application to the case
  q = 9*, preprint (2026). Cited as [PA].
* [BD99] A. A. Bruen, K. Drudge, *The construction of Cameron–Liebler line classes in PG(3,q)*, Finite Fields Appl. 5
  (1999) 35–45.
* [CL82] P. J. Cameron, R. A. Liebler, *Tactical decompositions and orbits of projective groups*, Linear Algebra
  Appl. 46 (1982) 91–102.
* [DIMS21] J. D'haeseleer, F. Ihringer, J. Mannaert, L. Storme, *Cameron–Liebler k-sets in AG(n,q)*, Electron. J.
  Combin. 28(4) (2021) #P4.11.
* [Dru98] K. Drudge, *Extremal sets in projective and polar spaces*, PhD thesis, University of Western Ontario, 1998.
* [FMRXZ21] T. Feng, K. Momihara, M. Rodgers, Q. Xiang, H. Zou, *Cameron–Liebler line classes with parameter
  x = (q+1)²/3*, Adv. Math. 385 (2021) 107780.
* [FMX15] T. Feng, K. Momihara, Q. Xiang, *Cameron–Liebler line classes with parameter x = (q²−1)/2*, J. Combin.
  Theory Ser. A 133 (2015) 307–338.
* [Fil26] Y. Filmus, *Boolean degree one functions on the Grassmann scheme*, arXiv:2606.23465 (2026).
* [FI19] Y. Filmus, F. Ihringer, *Boolean degree 1 functions on some classical association schemes*, J. Combin.
  Theory Ser. A 162 (2019) 241–270.
* [FI26] Y. Filmus, F. Ihringer, *The structure of low degree Boolean functions on Grassmann graphs*,
  arXiv:2612.11396 (2026).
* [GaMa18] A. L. Gavrilyuk, I. Matkin, *Cameron–Liebler line classes in PG(3,5)*, J. Combin. Des. 26 (2018),
  doi:10.1002/jcd.21625.
* [GaMe14] A. L. Gavrilyuk, K. Metsch, *A modular equality for Cameron–Liebler line classes*, J. Combin. Theory Ser.
  A 127 (2014) 224–242.
* [GMo14] A. L. Gavrilyuk, I. Yu. Mogilnykh, *Cameron–Liebler line classes in PG(n,4)*, Des. Codes Cryptogr. 73
  (2014) 969–982.
* [GSW16] A. M. Gleixner, D. E. Steffy, K. Wolter, *Iterative refinement for linear programming*, INFORMS J. Comput.
  28 (2016) 449–464.
* [HH18] Q. Huangfu, J. A. J. Hall, *Parallelizing the dual revised simplex method*, Math. Program. Comput. 10
  (2018) 119–142.
* [Ih23] F. Ihringer, *The classification of Boolean degree 1 functions in high-dimensional finite vector spaces*,
  Proc. Amer. Math. Soc. 152 (2024) 5355–5365.
* [Ih24] F. Ihringer, *A survey of Cameron–Liebler sets and low degree Boolean functions in Grassmann graphs*,
  arXiv:2411.16288 (2024).
* [LLL82] A. K. Lenstra, H. W. Lenstra, Jr., L. Lovász, *Factoring polynomials with rational coefficients*, Math.
  Ann. 261 (1982) 515–534.
* [Mar26] L. Marshall, computer-assisted proof that PG(3,9) has no set of type (2,5) with respect to lines, software
  release `pg39-type25` v1.0.1, doi:10.5281/zenodo.24451165 (2026); not refereed.
* [Mat18] I. Matkin, *Cameron–Liebler line classes in PG(n,5)*, Trudy Inst. Mat. i Mekh. UrO RAN 24(2) (2018)
  158–172.
* [Met10] K. Metsch, *The non-existence of Cameron–Liebler line classes with parameter 2 < x ≤ q*, Bull. London
  Math. Soc. 42 (2010) 991–996.
* [P91] T. Penttila, *Cameron–Liebler line classes in PG(3,q)*, Geom. Dedicata 37 (1991) 245–252.
