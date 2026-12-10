# ACSC Mathematical Specification v0.1

**Version:** 0.1  
**Status:** Formal mathematical specification in development  
**Research track:** Arithmetic–Cosmic Structure Conjecture (ACSC)  
**Scope of this version:** Arithmetic signatures of elliptic curves over $\mathbb Q$, invariant feature representations, and the proof obligations for any subsequent geometric or physical correspondence

## 1. Executive statement

ACSC investigates whether arithmetic structures admit mathematically controlled geometric representations and whether any such representation supports a nontrivial correspondence with independently defined geometric or physical structures.

Version 0.1 deliberately separates three questions:

1. **Arithmetic well-definedness:** Can arithmetic data be assigned to rational elliptic-curve isomorphism classes without dependence on the chosen Weierstrass equation?
2. **Geometric structure:** Does a specified feature representation carry a useful topology, metric, or other structure whose properties can be proved rather than selected to obtain a desired result?
3. **Cosmic correspondence:** Is there a map from the arithmetic representation to an independently defined physical or cosmological state space that yields a falsifiable consequence?

The first question is formalized below. A candidate arithmetic feature map and its induced pseudometric are defined. The injectivity and completeness of the feature signature are not assumed. The second question is only partially answered by defining a representation space and identifying the noncanonical choices involved. The third question remains open: no cosmological target space, physical mechanism, or empirical prediction is asserted in this version. Subsequent PR #5 pilot results refute injectivity of this specific v0.1 core signature under the stated witness and rank premises; see the finite-cohort counterexample lemma. The full fiber structure over the mathematical domain remains open.

**Central limitation:** a map from arithmetic invariants to a vector of real numbers is a representation, not by itself a discovery of cosmic structure. A physical interpretation requires additional mathematics and independent evidence.

## 2. Scope, exclusions, and epistemic status

### 2.1 Arithmetic test domain

The initial test domain is the set of elliptic curves over the rational numbers. This is a controlled arithmetic setting with established notions of rational isomorphism, conductor, minimal discriminant, (j)-invariant, and Mordell–Weil rank.

Let

$$
\mathscr E_{\mathbb Q}^{\mathrm{iso}}
$$

denote the set of $\mathbb Q$-isomorphism classes of elliptic curves over $\mathbb Q$. An element is written $[E]$.

The restriction to elliptic curves is a research choice, not a claim that elliptic curves exhaust arithmetic geometry or that the proposed correspondence extends automatically to higher-genus curves, abelian varieties, modular forms, or other arithmetic objects.

### 2.2 Explicit exclusions

This specification does not:

- Assume the Birch–Swinnerton-Dyer conjecture or use its conjectural formula as a premise.
- Identify algebraic rank with analytic rank.
- Treat a numerical rank estimate or rank bound as a proven algebraic rank.
- Treat the (j)-invariant as a complete classifier of elliptic curves over $\mathbb Q$.
- Treat a Weierstrass equation as an invariant object independent of its admissible coordinate changes.
- Assert that a feature vector is an embedding in the topological or differential-geometric sense.
- Assign physical units, cosmological meanings, or observational interpretations to arithmetic invariants.
- Claim that correlations between arithmetic features and observational measurements establish a causal or first-principles relation.

The BSD conjecture may be discussed as a separate item of mathematical context. No result in this document depends on it.

### 2.3 Status vocabulary

- **Definition:** an object introduced with its domain and conventions.
- **Established result:** a theorem or standard mathematical fact used with its hypotheses stated.
- **Proposition:** a claim proved in this document.
- **Conjecture / research hypothesis:** an unproved statement retained as a target of investigation.
- **Computational status:** the degree to which an invariant or calculation has actually been determined for a particular record.

Mathematical existence and computational knowledge are different. The algebraic rank $r_E$ is a well-defined invariant even when a database records only a lower bound or an unresolved value.

## 3. Arithmetic objects and equivalence

### Definition 3.1 — Elliptic curve over $\mathbb Q$

An elliptic curve $E/\mathbb Q$ is a smooth, projective, geometrically integral curve of genus one, together with a specified rational point. It admits a Weierstrass equation

$$
y^2+a_1xy+a_3y = x^3+a_2x^2+a_4x+a_6,
\qquad a_i\in\mathbb Q,
$$

with nonzero discriminant.

### Definition 3.2 — Rational isomorphism

Two elliptic curves $E,E'/\mathbb Q$ are rationally isomorphic if there is an isomorphism of elliptic curves defined over $\mathbb Q$ that preserves the identity point. The initial domain $\mathscr E_{\mathbb Q}^{\mathrm{iso}}$ identifies precisely curves related by this equivalence.

A change of Weierstrass coordinates of the admissible form

$$
x=u^2x'+r,
\qquad
y=u^3y'+u^2sx'+t,
$$

with $u\in\mathbb Q^\times$ and $r,s,t\in\mathbb Q$, gives a rationally isomorphic Weierstrass model when the transformed coefficients are defined over $\mathbb Q$.

A map on $\mathscr E_{\mathbb Q}^{\mathrm{iso}}$ must be unchanged under replacement of a curve by any rationally isomorphic model.

### 3.3 Why the equivalence relation is fixed first

Isomorphism over $\mathbb Q$, isomorphism over an algebraic closure, and isogeny over $\mathbb Q$ are different relations.

The (j)-invariant classifies elliptic curves over an algebraically closed field of characteristic zero up to isomorphism. It does not by itself classify rational isomorphism classes: distinct rational forms, including suitable twists, can share a (j)-invariant.

An isogeny is a surjective morphism of elliptic curves with finite kernel. Rationally isogenous curves have the same conductor and Mordell–Weil rank, but need not have the same (j)-invariant or minimal discriminant. Consequently, the feature map defined below is a map on rational isomorphism classes, not on rational isogeny classes.

## 4. Core arithmetic invariants

For $[E]\in\mathscr E_{\mathbb Q}^{\mathrm{iso}}$, define the following.

### Definition 4.1 — Conductor

$N_E\in\mathbb Z_{>0}$ is the conductor of $E/\mathbb Q$. It is an isomorphism invariant and records the arithmetic bad-reduction exponents at the finite primes.

Write

$$
N_E=\prod_p p^{f_p(E)},
$$

where all but finitely many exponents $f_p(E)$ vanish.

### Definition 4.2 — Absolute minimal discriminant

Let $\Delta_E^{\min}$ denote the discriminant of a global minimal Weierstrass model over $\mathbb Q$. In this specification, the feature is

$$
D_E=|\Delta_E^{\min}|\in\mathbb Z_{>0}.
$$

Using the minimal discriminant rather than the discriminant of an arbitrary input equation removes dependence on a nonminimal choice of model. The absolute value avoids assigning significance to a sign convention that is not needed for the present representation.

Write

$$
D_E=\prod_p p^{\delta_p(E)},
\qquad
\delta_p(E)=v_p(D_E).
$$

### Definition 4.3 — (j)-invariant

The invariant $j_E\in\mathbb Q$ is the usual rational (j)-invariant of the elliptic curve. For a nonsingular Weierstrass model,

$$
j_E=\frac{c_4^3}{\Delta},
$$

where the discriminant and $c_4$ refer to the same model. The ratio is unchanged by admissible Weierstrass changes of variables.

### Definition 4.4 — Algebraic Mordell–Weil rank

The group of rational points is finitely generated:

$$
E(\mathbb Q)\cong \mathbb Z^{r_E}\oplus E(\mathbb Q)_{\mathrm{tors}}.
$$

The integer $r_E\geq 0$ is the algebraic Mordell–Weil rank. It is an isomorphism invariant. It is not interchangeable with the analytic rank, a numerical estimate, or a lower bound produced by a computation.

### 4.5 Additional quantities deliberately excluded from the core signature

The regulator, real and complex periods, Tamagawa numbers, torsion subgroup, local reduction symbols, and special values or derivatives of an (L)-function may be valuable in later specifications. They are not mixed into the core feature vector until the exact normalization, basis convention, differential, local convention, and computational proof status have been fixed.

In particular, any later regulator coordinate must specify the Néron–Tate height pairing and basis convention. Any period coordinate must specify the invariant differential and integration domain. A zero-rank regulator convention must be stated rather than left to software defaults.

## 5. Core arithmetic signature

### Definition 5.1 — Core signature

Define the dimensionless arithmetic signature

$$
\mathcal A_0:
\mathscr E_{\mathbb Q}^{\mathrm{iso}}
\longrightarrow
\mathbb R^4
$$

by

$$
\boxed{
\mathcal A_0([E]) = \left(
\log N_E,
\log D_E,
\arctan(j_E),
r_E
\right).
}
$$

The logarithms are natural logarithms. Since $N_E,D_E$ are positive integers, their logarithms are defined. Since $j_E\in\mathbb Q\subset\mathbb R$, the principal real $\arctan$ is defined and injective on its domain.

The $\arctan$ coordinate is a convenient one-to-one bounded encoding of the real rational value $j_E$. It is not claimed to be a canonical arithmetic normalization. It avoids treating positive and negative values of $j_E$ as if a logarithm of $j_E$ were defined.

Every coordinate is dimensionless. This is a mathematical feature representation, not a physical coordinate system.

### Definition 5.2 — Weighted representation

For a fixed vector of positive dimensionless weights

$$
\boldsymbol\lambda=(\lambda_1,\lambda_2,\lambda_3,\lambda_4),
\qquad \lambda_i>0,
$$

let $D_{\boldsymbol\lambda}$ be the diagonal matrix with diagonal entries $\lambda_i$. Define

$$
\Phi_{\boldsymbol\lambda} = D_{\boldsymbol\lambda}\circ\mathcal A_0.
$$

Thus

$$
\Phi_{\boldsymbol\lambda}([E]) = \left(
\lambda_1\log N_E,
\lambda_2\log D_E,
\lambda_3\arctan(j_E),
\lambda_4r_E
\right).
$$

The weights preserve equality of signatures when they are all nonzero. Their numerical values nevertheless change distances and geometric appearance. No preferred values are derived in v0.1.

### 5.3 Computational record

A data record must store, separately from the feature coordinates:

- The curve identifier and exact Weierstrass model used as input.
- The rational isomorphism class identifier, where available.
- The source and version for each arithmetic invariant.
- The minimal-model and minimal-discriminant convention.
- Whether rank is proven, bounded, analytic, or unresolved.
- Exact integer/rational values before real-valued transformation.
- Precision and rounding used for logarithms and inverse tangent.
- Software, version, command, and any independent cross-check.

A record with unresolved algebraic rank must not silently substitute analytic rank or a rank bound into the fourth coordinate. The mathematical signature remains defined, but the computational record must mark that coordinate as unresolved.

## 6. Local arithmetic refinement

### Definition 6.1 — Finite-support local signature

For each rational prime $p$, define

$$
\mathcal L_E(p) = \big(f_p(E),\delta_p(E)\big) = \big(v_p(N_E),v_p(D_E)\big).
$$

The local refinement is the function

$$
\mathcal A_{\mathrm{loc}}(E):
p\longmapsto\mathcal L_E(p),
$$

which has finite support: only finitely many primes have a nonzero pair.

This refinement records the prime-by-prime distribution of the conductor and minimal discriminant exponents. It is more informative than the two global logarithmic coordinates alone, but it is not asserted to encode the complete local isomorphism class of $E/\mathbb Q_p$.

The global quantities are recovered from the local exponents:

$$
\log N_E=\sum_p f_p(E)\log p,
\qquad
\log D_E=\sum_p \delta_p(E)\log p.
$$

The local refinement is therefore an arithmetic decomposition of two coordinates, not an independent physical dimension.

## 7. Basic propositions

### Proposition 7.1 — Well-definedness on rational isomorphism classes

The core signature $\mathcal A_0([E])$ is independent of the chosen rational Weierstrass model representing $[E]$.

**Proof.** Rationally isomorphic elliptic curves have the same conductor, the same rational (j)-invariant, and isomorphic Mordell–Weil groups over $\mathbb Q$, hence the same algebraic rank. The absolute minimal discriminant is an invariant of the rational isomorphism class. The functions $\log$ on positive reals and $\arctan$ on real numbers are well-defined. Each coordinate is therefore independent of the chosen representative. $\square$

### Proposition 7.2 — Well-definedness of the local refinement

For rationally isomorphic elliptic curves $E$ and $E'$,

$$
\mathcal A_{\mathrm{loc}}(E) = \mathcal A_{\mathrm{loc}}(E').
$$

**Proof.** The conductor and minimal discriminant are invariants of the rational isomorphism class. Their prime valuations are consequently equal for every prime. $\square$

### Proposition 7.3 — Weighted signature equality

For any fixed $\boldsymbol\lambda$ with strictly positive entries,

$$
\Phi_{\boldsymbol\lambda}([E]) = \Phi_{\boldsymbol\lambda}([E'])
\quad\Longleftrightarrow\quad
\mathcal A_0([E]) = \mathcal A_0([E']).
$$

**Proof.** The diagonal linear map $D_{\boldsymbol\lambda}$ is invertible because every $\lambda_i$ is nonzero. Applying its inverse proves the reverse implication; the forward implication follows directly from composition. $\square$

### Proposition 7.4 — Induced pseudometric

For fixed positive weights, define

$$
d_{\boldsymbol\lambda}([E],[E']) = \left\|
\Phi_{\boldsymbol\lambda}([E])
-
\Phi_{\boldsymbol\lambda}([E'])
\right\|_2.
$$

Then $d_{\boldsymbol\lambda}$ is a pseudometric on $\mathscr E_{\mathbb Q}^{\mathrm{iso}}$.

**Proof.** Non-negativity, symmetry, and the triangle inequality follow from the Euclidean norm on $\mathbb R^4$. The finite-cohort counterexample lemma gives distinct rational-isomorphism classes with identical v0.1 signatures under its stated witness and rank premises. Therefore zero distance occurs for distinct classes, and the identity-of-indiscernibles axiom fails on the original rational-isomorphism domain. The induced distance is a pseudometric, not a metric, on that domain. $\square$

### Corollary 7.5 — Metric on the signature quotient

Define an equivalence relation on rational isomorphism classes by

$$
[E]\sim_{\mathcal A_0}[E']
\quad\Longleftrightarrow\quad
\mathcal A_0([E])=\mathcal A_0([E']).
$$

The induced distance on the quotient

$$
\mathscr E_{\mathbb Q}^{\mathrm{iso}}/\!\sim_{\mathcal A_0}
$$

is a metric.

**Proof.** The pseudometric is constant on equivalence classes. By the definition of the quotient relation, zero quotient distance occurs precisely when the quotient classes coincide. The remaining metric axioms descend from the pseudometric axioms. $\square$

This quotient metric distinguishes arithmetic signatures, not necessarily elliptic curves. It must not be described as a metric that separates all rational isomorphism classes unless injectivity is proved.

## 8. Isogeny behavior and the domain boundary

### Proposition 8.1 — The core signature is not defined as an isogeny-class invariant

The domain in v0.1 is the set of rational isomorphism classes, not the set of rational isogeny classes.

**Explanation.** Rationally isogenous elliptic curves have the same conductor and the same Mordell–Weil rank. However, isogenous curves can have different (j)-invariants and different minimal discriminants. The last two pieces of information in $\mathcal A_0$ can therefore change within an isogeny class. The map is not asserted to descend to the isogeny-class quotient.

A future isogeny-invariant signature would need to retain only features proved invariant under rational isogeny or replace the non-invariant features with appropriately defined isogeny-class data. It would be a separate specification.

## 9. What the representation proves—and what it does not

### 9.1 Established in v0.1

The following are established by the definitions and propositions above:

1. The chosen arithmetic feature signature is well-defined on rational isomorphism classes.
2. The local refinement is well-defined on rational isomorphism classes.
3. Positive coordinate weights preserve equality of feature signatures.
4. The Euclidean distance induced by the representation is a pseudometric on rational isomorphism classes.
5. A metric is obtained on the quotient by equality of the selected signature.

### 9.2 Refuted and open obligations following the pilot

The injectivity question for the v0.1 core signature is resolved negatively under the exact witness premises documented in the finite-cohort counterexample lemma and the observed pilot analysis. It is therefore not an open question.

The following questions remain open:

- Whether an augmented signature, with each additional coordinate first proved invariant under rational isomorphism, can separate the remaining classes and satisfy a stated completeness target.
- Completeness of the selected arithmetic invariants as a classification system.
- A preferred weighting vector $\boldsymbol\lambda$.
- A canonical topology or smooth structure on the image.
- A canonical metric on elliptic curves induced by arithmetic alone.
- Preservation of arithmetic operations, isogenies, local-global relations, or other morphisms by the representation.
- Any correspondence between the feature space and cosmological or physical observables.

A feature map can be mathematically well-defined and still be non-injective, non-canonical, or scientifically uninformative. These are separate proof obligations.

## 10. Geometric interpretation: required conditions

The image of $\Phi_{\boldsymbol\lambda}$ lies in $\mathbb R^4$, which has its standard Euclidean topology and metric. This fact does not make the arithmetic domain a smooth manifold and does not establish a natural geometric structure on the set of elliptic curves.

Any stronger geometric claim must specify:

1. **Underlying set:** the exact arithmetic objects or quotient being represented.
2. **Structure:** topology, metric, differentiable structure, graph, bundle, or other object.
3. **Construction rule:** how the structure follows from arithmetic data.
4. **Invariance:** how the construction behaves under the chosen equivalence relation and relevant morphisms.
5. **Non-degeneracy:** which distinct objects the structure separates.
6. **Stability:** how the representation changes under admissible perturbations, extensions, or changes of input data.
7. **Uniqueness or choice dependence:** which parts are canonical and which depend on selected weights, normalization, metric, or preprocessing.

The Euclidean metric in Definition 5.2 is a declared representation choice. It must not be described as an intrinsic arithmetic metric without a separate theorem establishing that status.

## 11. The cosmic correspondence problem

### 11.1 Required target

A proposed arithmetic-to-cosmic correspondence must define a target object independently of the arithmetic features. Denote a future target by

$$
(\mathcal C,\mathfrak S_{\mathcal C}),
$$

where $\mathcal C$ is a precisely specified set or space and $\mathfrak S_{\mathcal C}$ includes the relevant topology, metric, fields, observables, or physical structure.

A candidate map would have the form

$$
\Psi:\mathscr D_{\mathrm{arith}}\longrightarrow\mathcal C,
$$

where $\mathscr D_{\mathrm{arith}}$ is explicitly chosen: it may be the rational isomorphism classes, their feature signatures, or a proved quotient. The choice must be made before fitting or interpreting observational outcomes.

No such $\mathcal C$ or $\Psi$ is defined in v0.1.

### 11.2 Minimum conditions for a meaningful correspondence

A future candidate must satisfy all of the following:

- **Well-definedness:** equivalent arithmetic representatives map to the same target object.
- **Independent target definition:** target variables, units, topology, and measurement procedures are not reverse-engineered solely to reproduce a desired arithmetic pattern.
- **Structural content:** at least one nontrivial relation or operation is preserved, reflected, or otherwise characterized by a theorem.
- **Non-degeneracy:** the map's collisions and information loss are characterized.
- **Mechanistic or mathematical explanation:** the correspondence is derived from stated assumptions, not inferred solely from visual similarity or correlation.
- **Falsifiability:** it yields at least one prediction or structural consequence that could fail.
- **Independent validation:** empirical tests use provenance-controlled data, suitable null models, declared uncertainty, and held-out data or an equivalent independent validation design.

A fitted transformation from $\mathbb R^4$ to a physical feature vector does not meet these conditions by itself.

### 11.3 Working conjecture, not a theorem

**ACSC Research Hypothesis v0.1.** There may exist an independently defined geometric or physical target space and a nontrivial correspondence from a precisely specified arithmetic domain to that target, such that the correspondence is well-defined under rational isomorphism, has provable structural properties beyond feature encoding, and yields at least one independently falsifiable consequence.

This statement is a research hypothesis only. It is not yet a fully testable conjecture because the target space, preserved structure, and prediction have not been specified. Those must be supplied before any empirical test can be called a test of ACSC.

## 12. Proof and research obligations

The next formal developments are organized as proof obligations rather than presumed results.

| ID | Obligation | Required result | Status in v0.1 |
|---|---|---|---|
| ACSC-P01 | Arithmetic invariance | Prove all selected coordinates are invariant on the declared domain | Proved for the core signature |
| ACSC-P02 | Signature separation | Determine whether equal core signatures imply rational isomorphism; otherwise classify collisions | Core injectivity refuted by exact witnesses; observed pilot fibers classified and executable analysis reproduced in PR #7; augmented-signature separation remains open |
| ACSC-P03 | Signature completeness | Compare the core signature with known classification data and identify information loss | Open |
| ACSC-P04 | Isogeny behavior | State and prove the behavior of each feature under rational isogeny | Boundary identified; no isogeny quotient claimed |
| ACSC-P05 | Local-global structure | Relate local signatures to global features and specify any additional local data | Partially defined |
| ACSC-P06 | Geometric structure | Derive or justify a topology/metric/other structure independent of arbitrary fitting | Open |
| ACSC-P07 | Cosmic target | Define the target space, map, preserved structure, and falsifiable prediction | Open |
| ACSC-P08 | Empirical validation | Pre-specify data, nulls, controls, statistics, uncertainty, and validation split | Not started |

An obligation may be closed only by a proof, a counterexample, or an explicit resolution that narrows the claim. A failed injectivity claim is not a failure of the entire research program; it changes the mathematical object that can legitimately be studied.

## 13. Initial computational research protocol

The first computational work should test the arithmetic specification, not search observational data for a desired physical correlation.

1. **Freeze the object domain.** Each record must represent a rational isomorphism class, not an arbitrary Weierstrass equation treated as a distinct curve.
2. **Acquire versioned arithmetic records.** Preserve the source identifier, source version, exact model, and relevant data provenance.
3. **Recompute core invariants independently.** Validate conductor, minimal discriminant, and (j)-invariant with at least two independently implemented methods where feasible. Record the exact rank evidence separately.
4. **Test rational-isomorphism invariance.** Generate or collect alternate rational Weierstrass models for selected curves and confirm that the core signature is unchanged.
5. **Analyze collisions exactly.** Group by exact arithmetic signature before applying real-valued transforms. Report every collision and the number of distinct rational isomorphism classes in each fiber.
6. **Separate isogeny classes.** Record isogeny-class identifiers so that isogeny invariants and non-invariants are not conflated.
7. **Report metric sensitivity.** If weighted distances are used, publish the weights and a sensitivity analysis. Do not optimize weights against future physical outcomes and then describe the result as canonical.
8. **Retain null and negative results.** A high correlation, cluster, persistence diagram, or visualization is not itself proof of a natural geometric structure or physical correspondence.

No fixed rank-to-distance conversion, angle assignment, elevation, or physical scale is specified by v0.1. Such a parameter can be introduced later only with a derivation or as a clearly labelled experimental hyperparameter.

## 14. Acceptance criteria for a later v0.2

A later version should not advance to a physical or cosmological test merely because the initial arithmetic feature table has been generated. At minimum it should contain:

- A declared arithmetic object domain and equivalence relation.
- A complete data dictionary and exact source/provenance record.
- A documented collision analysis and a defensible statement about injectivity or non-injectivity.
- A proof or counterexample for each claimed invariance.
- A geometric structure with its metric/topology and choice dependence stated.
- An independently defined target, if a cosmic correspondence is proposed.
- At least one theorem about the proposed structural correspondence.
- A falsifiable prediction and a prospective validation design, if empirical work is proposed.

## 15. References for the mathematical baseline

The following standard references support the arithmetic foundations used in this specification. They do not support or establish the ACSC research hypothesis.

1. J. H. Silverman, *The Arithmetic of Elliptic Curves*, 2nd ed., Graduate Texts in Mathematics 106, Springer, 2009.
2. J. H. Silverman, *Advanced Topics in the Arithmetic of Elliptic Curves*, Graduate Texts in Mathematics 151, Springer, 1994.
3. J. E. Cremona, *Algorithms for Modular Elliptic Curves*, 2nd ed., Cambridge University Press, 1997.

## 16. Version history

- **v0.1:** Defines the rational elliptic-curve domain, core arithmetic signature, local refinement, weighted representation, induced pseudometric, proved elementary properties, isogeny boundary, open geometric obligations, and the still-unspecified cosmic correspondence problem.
