# ACSC Independent Metric Proposal v0.1

**Research track:** Arithmetic–Cosmic Structure Conjecture (ACSC)  
**Status:** Candidate source metric; definition and metric proof supplied, computational canonicalization not yet implemented  
**Domain:** Rational-isomorphism classes of elliptic curves over $\mathbb Q$  
**Independence requirement:** The metric must be defined without using $\mathcal A_0$, its weights, or its observed fibers

## 1. Motivation

The weighted distance induced by the existing four-coordinate signature is only a pseudometric on the rational-isomorphism domain because the signature is non-injective. A distortion comparison requires a source metric that separates distinct rational-isomorphism classes and is defined independently of that signature.

This document proposes one explicit arithmetic construction. It is not asserted to be the unique, natural, or preferred metric on elliptic curves. The model-height minimization, lexicographic tie-break, signed-log transform, and Euclidean norm are declared choices.

## 2. Global minimal models

For a rational-isomorphism class $x=[E]$, let $W(E)\subseteq\mathbb Z^5$ be the set of coefficient tuples

$$
\mathbf a=(a_1,a_2,a_3,a_4,a_6)
$$

of global minimal integral Weierstrass equations representing $E$:

$$
y^2+a_1xy+a_3y=x^3+a_2x^2+a_4x+a_6.
$$

Néron's theorem gives existence of a global minimal Weierstrass equation over $\mathbb Q$, and states that any two global minimal equations for the same curve are related by an admissible change of variables with $u=\pm1$ and $r,s,t\in\mathbb Z$. Thus $W(E)$ is a nonempty, well-defined set determined by the rational-isomorphism class.

Define the integer coefficient height

$$
H_\infty(\mathbf a)=\max_{1\le i\le5}|a_i|.
$$

Since $W(E)$ is nonempty and $H_\infty$ takes values in $\mathbb Z_{\ge0}$, the minimum

$$
h_W(E)=\min_{\mathbf a\in W(E)}H_\infty(\mathbf a)
$$

exists. The set of tuples attaining this minimum is finite, because it lies in the finite box $[-h_W(E),h_W(E)]^5\cap\mathbb Z^5$.

Order coefficient tuples lexicographically in the fixed coordinate order $(a_1,a_2,a_3,a_4,a_6)$. Define $\mathbf c(E)$ to be the lexicographically least tuple among the minimizers of $H_\infty$.

This gives a unique tuple for each rational-isomorphism class. Equal tuples define the same Weierstrass equation and therefore the same rational-isomorphism class.

## 3. Candidate metric

For $n\in\mathbb Z$, define the injective signed-log transform

$$
\eta(n)=\operatorname{sgn}(n)\log(1+|n|),
$$

with $\eta(0)=0$. Let

$$
\Psi_W:X\longrightarrow\mathbb R^5,\qquad
\Psi_W([E])=
\big(\eta(c_1(E)),\eta(c_2(E)),\eta(c_3(E)),\eta(c_4(E)),\eta(c_5(E))\big).
$$

Define

$$
d_W([E],[E'])=
\|\Psi_W([E])-\Psi_W([E'])\|_2.
$$

**Proposition 1.** $d_W$ is a metric on $X$.

**Proof.** Non-negativity, symmetry, and the triangle inequality follow from the Euclidean norm. The signed-log map $\eta$ is injective, and the canonical tuple $\mathbf c(E)$ uniquely determines the represented rational-isomorphism class. Hence $\Psi_W$ is injective. Therefore $d_W([E],[E'])=0$ implies $[E]=[E']$. $\square$

## 4. Independence from the ACSC signature

The construction uses the full coefficient tuple of a canonically selected global minimal integral model. It does not use conductor, minimal discriminant, $j$-invariant, rank, $\mathcal A_0$, the feature weights, or observed signature fibers as coordinates or optimization objectives.

The model is arithmetic and depends only on the rational-isomorphism class. The global-minimal-model restriction is part of the model-equivalence convention; the metric does not use the numerical minimal-discriminant coordinate of $\mathcal A_0$ as a distance coordinate or optimization objective.

## 5. What is not canonical

The metric is a candidate source metric, not an intrinsic metric supplied uniquely by arithmetic geometry. In particular:

- $H_\infty$ is a selected coefficient height.
- Lexicographic order is a deterministic tie-break, not a natural geometric structure.
- The signed-log transform and Euclidean norm are declared scale choices.
- Other complete canonicalizations or coefficient norms generally produce different metrics.

The image $\Psi_W(X)$ lies in $\eta(\mathbb Z)^5$. Since $\eta(\mathbb Z)$ meets every bounded interval in finitely many points, this image is locally finite in $\mathbb R^5$. Therefore the metric $d_W$ induces the discrete topology on $X$. This is a consequence of the integer coefficient encoding and chosen transform, not an independently established topology on the moduli of elliptic curves; its suitability as a source metric for geometric distortion studies requires separate justification.

Accordingly, $d_W$ should be called the **canonical-minimal-model coefficient metric proposal** only when the complete minimization and tie-break procedure is used. It must not be described as the canonical metric on the moduli of elliptic curves.

## 6. Relation to the existing feature pseudometric

For any fixed positive weight vector $\boldsymbol\lambda$, let $d_{\boldsymbol\lambda}$ be the pullback pseudometric from the parent ACSC geometry specification.

The known non-injectivity witnesses already imply that $d_{\boldsymbol\lambda}$ cannot be a metric on $X$, and that no positive lower Lipschitz bound

$$
c\,d_W(x,y)\le d_{\boldsymbol\lambda}(x,y)
$$

with $c>0$ can hold for all $x,y\in X$: for a distinct pair in the same $\mathcal A_0$-fiber, the feature distance is zero while $d_W(x,y)>0$.

This is a direct failure of injective or bi-Lipschitz embedding under the proposed source metric. It is not a physical no-go result and does not establish that every possible successor representation is non-injective.

## 7. Required computational work before adoption

The proposal is not yet adopted as the repository's preferred source metric. The next implementation must:

1. Implement exhaustive enumeration of integral five-tuples in increasing coefficient-height boxes. At each height, test the finite box for membership in the class's global-minimal-model set; stop at the first nonempty box and choose its lexicographically least member. Termination follows from the existence of a global minimal integral model, provided exact model-membership and minimality predicates are implemented.
2. Verify exact invariance under the three frozen rational Weierstrass representatives for all 222 classes.
3. Verify that distinct rational-isomorphism labels never receive the same canonical tuple.
4. Publish the selected tuples, canonicalization certificates, software hash, and deterministic metric report.
5. Predeclare the coordinate transform and any weights before examining feature-distance correlations.
6. Report zero-distance collisions in $\mathcal A_0$ separately from finite nonzero distance ratios. Do not report a finite distortion constant when injectivity fails.

Until these checks are implemented, $d_W$ is a mathematically defined proposal, not an executed metric experiment.

## 8. Reference

A. W. Knapp, *Elliptic Curves*, Mathematical Notes 40, Princeton University Press (1992), Chapter 10, Theorem 10.3 (Néron's theorem on global minimal equations). The theorem states that a global minimal equation exists over $\mathbb Q$ and that two such equations differ by an admissible transformation with $u=\pm1$ and $r,s,t\in\mathbb Z$.
