# Counterexample Lemma: Non-Injectivity of the ACSC v0.1 Core Signature

**Research track:** Arithmetic–Cosmic Structure Conjecture (ACSC)  
**Protocol:** ACSC-EXP-COLLISION-001  
**Status:** Author-executed finite-cohort counterexample; rank and source assumptions stated below  
**Date:** 2026-12-07  
**Target:** PR #5, exact LMFDB pilot collision audit

## 1. Statement and notation

Let
$$
\mathscr E_{\mathbb Q}^{\mathrm{iso}}
$$
be the set of rational-isomorphism classes of elliptic curves over $\mathbb Q$, as in *ACSC Mathematical Specification v0.1*. For a class $[E]$, write
- $N_E$ for its conductor;
- $D_E=|\Delta_E^{\min}|$ for its absolute minimal discriminant;
- $j_E\in\mathbb Q$ for its rational $j$-invariant; and
- $r_E=\operatorname{rank} E(\mathbb Q)$ for its algebraic Mordell–Weil rank.

The v0.1 core arithmetic signature is
$$
\mathcal A_0([E]) = \left(\log N_E,\ \log D_E,\ \arctan(j_E),\ r_E\right)
\in\mathbb R^4.
$$

For exact collision testing, define the equivalent key
$$
K([E])=(N_E,D_E,j_E,r_E).
$$
Because $\log:(0,\infty)\to\mathbb R$ and the principal real
$\arctan:\mathbb R\to(-\pi/2,\pi/2)$ are injective,
$$
\mathcal A_0([E])=\mathcal A_0([E'])
\quad\Longleftrightarrow\quad
K([E])=K([E']).
$$
The audit therefore compares positive integer conductor and discriminant values,
reduced rational $j$-invariants, and integer ranks exactly; it does not decide
collisions by comparing rounded floating-point feature coordinates.

### Tested domain

Let
$$
\mathcal E_{\mathbb Q,[1,1000]}^{\mathrm{iso}} = \{[E]\in\mathscr E_{\mathbb Q}^{\mathrm{iso}}:1\leq N_E\leq1000\}.
$$
Let $\mathcal C_{1000}^{\mathrm{obs}}$ be the finite set of distinct
rational-isomorphism classes represented by the unique LMFDB labels in the
verified pilot snapshot. Thus
$$
\mathcal C_{1000}^{\mathrm{obs}}
\subseteq
\mathcal E_{\mathbb Q,[1,1000]}^{\mathrm{iso}},
\qquad
|\mathcal C_{1000}^{\mathrm{obs}}|=5{,}113.
$$

The first successful acquisition was performed against the read-only
LMFDB PostgreSQL mirror, table **public.ec_curvedata**, with conductor
bounds 1 and 1,000. The COUNT(*) query and ordered row export returned
5,113 records in the same read-only **REPEATABLE READ** transaction.
The initial acquisition time was 2026-12-07 16:37:07.349641 UTC.

PR #4 subsequently refreshed and froze the canonical snapshot on
2026-12-09 at **2026-12-09T07:42:15.780303Z**, as recorded in the current
manifest. It returned the same 5,113 records and preserved the same exact
normalized and source-export bytes. The normalized **curves.jsonl**
SHA-256 is **254521bad45439af7c45eb1179751dfcf05eb6ac7f717d7867ee1d071d74f33c**;
the raw **source_rows.jsonl** SHA-256 is
**a758e5a67b329e7e0da183bb287ae0115a787ac99bbdd4014e8fce491a1ec7a6**;
and the fixed **query.sql** SHA-256 is
**906b51b7ac5aded7a3b400e1573051eb22eb1294058a4f2813f85266bab09f43**.
The 2026-12-07 timestamp is retained as historical acquisition provenance;
the manifest's 2026-12-09 timestamp is the canonical retrieval time.

The source manifest records the cohort as complete on the basis of the
same-transaction count/export agreement and the cited LMFDB completeness
statement. This is a declared finite-cohort completeness basis, not a
measurement of mirror replication lag or an independent proof that the
mirror was synchronized with production at retrieval time. The counterexample
below requires the identified witness records and their invariants; a claim
that the 5,113 records exhaust every class of conductor at most 1,000 has
this additional mirror/completeness qualification.

## 2. Rank premise and evidence

The fourth coordinate of $\mathcal A_0$ is the algebraic Mordell–Weil
rank, not an analytic-rank field or a numerical estimate. For each of the
four witness records below, the normalized snapshot contains
$$
r_{\mathrm{an}}=0,\qquad r_{\mathrm{displayed}}=0,\qquad
r_{\mathrm{audit}}=0,
$$
and marks the rank status **certified** under the pilot's declared policy.

The rank justification is the reviewed LMFDB entry,
[“Reliability of elliptic curve data over $\mathbb Q$”](https://www.lmfdb.org/knowledge/show/rcs.rigor.ec.q).
It states that the analytic rank is computed using modular symbols and is
rigorous for $r_{\mathrm{an}}\leq3$ and conductor $N\leq500{,}000$;
it further states that for $r_{\mathrm{an}}\leq1$, equality of analytic
rank and Mordell–Weil rank is a theorem. Each witness has conductor 32 or
96 and analytic rank zero. Accordingly, the rank coordinate is taken to be
the algebraic rank zero under that stated theorem and the LMFDB reliability
conditions. This argument does not assume the Birch–Swinnerton-Dyer
conjecture.

This rank status is not a new descent computation performed by the pilot
runner. The runner applies the declared LMFDB reliability rule to the source
rank fields. The pinned **ecdata** files are a label/model ingestion cross-check
with shared LMFDB source provenance; their rank-field agreement is
descriptive only and is not used as rank certification.

## 3. Counterexample lemma

**Lemma (Non-injectivity of the ACSC v0.1 core signature).**  
Assume the witness records in the frozen pilot snapshot identify the stated
rational-isomorphism classes and their catalogued arithmetic invariants,
and accept the rank determination in Section 2. Then
$$
\mathcal A_0\big|_{\mathcal C_{1000}^{\mathrm{obs}}}
:
\mathcal C_{1000}^{\mathrm{obs}}\longrightarrow\mathbb R^4
$$
is not injective. In particular, the global map
$$
\mathcal A_0:
\mathscr E_{\mathbb Q}^{\mathrm{iso}}\longrightarrow\mathbb R^4
$$
is also not injective.

**Exact witnesses.** The pilot report records the following two collisions.

| Distinct LMFDB labels | Conductor $N$ | Absolute minimal discriminant $D$ | Exact $j$-invariant | Algebraic rank $r$ | Isogeny-class labels |
|---|---:|---:|---:|---:|---|
| $32.a1,\ 32.a2$ | $32$ | $512$ | $287496$ | $0$ | $32.a,\ 32.a$ |
| $96.a3,\ 96.b3$ | $96$ | $576$ | $21952/9$ | $0$ | $96.a,\ 96.b$ |

Consequently,
$$
K(32.a1)=K(32.a2)=(32,512,287496,0),
$$
and
$$
K(96.a3)=K(96.b3)=(96,576,21952/9,0).
$$
Equivalently,
$$
\begin{aligned}
\mathcal A_0(32.a1)
&=\mathcal A_0(32.a2)
=(\log32,\log512,\arctan(287496),0),\\
\mathcal A_0(96.a3)
&=\mathcal A_0(96.b3)
=(\log96,\log576,\arctan(21952/9),0).
\end{aligned}
$$

**Proof.** The LMFDB labels in each displayed pair identify distinct
rational-isomorphism classes in the tested domain. The exact snapshot
records give identical values of $N_E$, $D_E$, $j_E$, and $r_E$
within each pair. The rank coordinate is algebraic rank zero under the
rank justification in Section 2. Hence the exact keys $K$ agree in each
pair. By injectivity of the coordinate functions used to pass from $K$
to $\mathcal A_0$, the corresponding $\mathcal A_0$ values agree.
The input classes are distinct, so the defining implication for
injectivity fails. This proves non-injectivity on
$\mathcal C_{1000}^{\mathrm{obs}}$; since the same witness classes lie
in $\mathscr E_{\mathbb Q}^{\mathrm{iso}}$, global injectivity fails
as well. $\square$

The first witness pair lies within one rational isogeny class. The second
pair lies in two distinct rational isogeny classes, $96.a$ and $96.b$.
Thus the observed collisions are not confined to distinct curves within
a single isogeny class. This observation does not turn $\mathcal A_0$
into a map on the isogeny-class quotient: v0.1 explicitly does not assert
that the core signature is isogeny-invariant.

## 4. Exact audit result

The completed PR #5 audit report records:

| Quantity | Result |
|---|---:|
| Snapshot records | 5,113 |
| Distinct groups on $(N,D,j)$ | 4,896 |
| Candidate groups with repeated first-three-coordinate key | 217 |
| Candidate-group records with rank certified under the policy | 434 |
| Candidate-group records unresolved for rank | 0 |
| Exact pair entries in **collision_pairs** | 111 |
| Unresolved candidate groups | 0 |
| Weierstrass invariant records verified exactly | 5,113 |

The report conclusion is **COLLISION_FOUND_IN_OBSERVED_COHORT**.
The 111 figure counts pair entries in the report's collision list; it
should not be rephrased as 111 disjoint collision classes. The two pairs
in Section 3 are explicit witnesses and are sufficient to prove the
lemma.

The runner recomputes the Weierstrass $b$-invariants, $c_4$, the
discriminant, and the rational $j$-invariant from each supplied
five-coefficient model using exact integer and rational arithmetic.
The recomputed absolute discriminant and $j$-invariant are required to
match the catalog values. The conductor and minimal-model designation
remain catalog-supplied: the verifier does not independently prove
minimality or database completeness.

## 5. The exact claim that failed

The finite-domain injectivity statement tested by the audit is
$$
\boxed{
\forall x,y\in\mathcal C_{1000}^{\mathrm{obs}},\quad
\mathcal A_0(x)=\mathcal A_0(y)\ \Longrightarrow\ x=y.
}
$$
The lemma proves that this statement is false under the stated record and
rank premises.

Because $\mathcal C_{1000}^{\mathrm{obs}}$ is a subset of the full
rational-isomorphism domain, the stronger universal statement
$$
\boxed{
\forall x,y\in\mathscr E_{\mathbb Q}^{\mathrm{iso}},\quad
\mathcal A_0(x)=\mathcal A_0(y)\ \Longrightarrow\ x=y
}
$$
is false under the same witness premises. Thus the v0.1 injectivity
proof obligation is no longer merely open for this core signature:
it has explicit counterexamples.

The failure also persists for every weighted representation
$\Phi_{\boldsymbol\lambda}=D_{\boldsymbol\lambda}\circ\mathcal A_0$
with all $\lambda_i>0$, because the diagonal weight map is invertible
and preserves equality of signatures (Proposition 7.3 of the v0.1
specification). Accordingly, the induced Euclidean pseudometric takes
distance zero on the displayed distinct pairs; it is not a metric on
the full rational-isomorphism domain.

## 6. Scope and non-claims

This lemma establishes a negative result about the specific four-coordinate
core signature $\mathcal A_0$ defined in ACSC v0.1. It does **not** establish
any of the following:

1. That ACSC as a research program is false.
2. That every possible refinement or augmentation of $\mathcal A_0$ is
   non-injective.
3. That the local refinement $\mathcal A_{\mathrm{loc}}$, a future
   signature using regulators or periods, or another independently
   specified map has been tested by this experiment.
4. That the arithmetic representation has, or lacks, a physical or
   cosmological correspondence.
5. That the mirror's replication lag was measured, or that the observed
   5,113 records have been independently shown to exhaust the production
   LMFDB cohort.

The conclusion is not repaired by changing weights: positive weights
preserve the collisions. Any proposed replacement signature must be
specified as a new mathematical object, with its own domain, invariance
conditions, and prospective tests. The original v0.1 result and this
counterexample should remain in the research record.

## 7. Reproducibility references

- [ACSC Mathematical Specification v0.1](ACSC_MATHEMATICAL_SPECIFICATION_v0.1.md)
- [ACSC LMFDB Pilot Collision Experiment v0.1](ACSC_LMFDB_PILOT_EXPERIMENT_v0.1.md)
- [Frozen SQL snapshot manifest](../../data/ACSC-COLLISION-001/manifest.json)
- [Normalized frozen cohort](../../data/ACSC-COLLISION-001/curves.jsonl)
- [Exact collision audit report](../../reports/ACSC-COLLISION-001/audit_report.json)
- [LMFDB reviewed reliability statement](https://www.lmfdb.org/knowledge/show/rcs.rigor.ec.q)
- LMFDB witness records: [32.a1](https://www.lmfdb.org/EllipticCurve/Q/32.a1), [32.a2](https://www.lmfdb.org/EllipticCurve/Q/32.a2), [96.a3](https://www.lmfdb.org/EllipticCurve/Q/96.a3), and [96.b3](https://www.lmfdb.org/EllipticCurve/Q/96.b3).

The frozen snapshot and audit report are the operative computational
records. The reviewed LMFDB reliability statement supplies the stated
rank theorem used for the four witnesses. The conclusions should be read
with the source and completeness qualifications in this document and in
the pilot experiment protocol.
