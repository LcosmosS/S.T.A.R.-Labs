# Mathematical Foundations

**Version:** 0.1  
**Status:** Foundational specification; not a statement that the proposed S.T.A.R. theories are established

## 1. Purpose and standard

This document identifies the mathematical objects and distinctions required before the project makes claims about arithmetic-to-geometric representation, cohomology, or relativistic thermodynamic dynamics.

The phrase **first principles** is reserved for deductions from explicit definitions, assumptions, and independently established mathematical or physical results. A data-driven construction, fitted relation, or symbolic-regression expression is not a first-principles derivation merely because it is written as an equation.

The foundations below are a starting specification. Individual theory documents must supply any additional assumptions and conventions.

## 2. Arithmetic geometry

### 2.1 Elliptic curves over the rationals

An elliptic curve over the rational numbers, denoted by $E/\mathbb Q$, is a smooth projective curve of genus one equipped with a specified rational point. In characteristic zero it admits a Weierstrass model of the form

$$
y^2+a_1xy+a_3y=x^3+a_2x^2+a_4x+a_6,
\qquad a_i\in\mathbb Q.
$$

A model is nonsingular precisely when its discriminant is nonzero.

For integral Weierstrass coefficients, define

$$
\begin{aligned}
b_2&=a_1^2+4a_2,\\
b_4&=a_1a_3+2a_4,\\
b_6&=a_3^2+4a_6,\\
b_8&=a_1^2a_6+4a_2a_6-a_1a_3a_4+a_2a_3^2-a_4^2,\\
c_4&=b_2^2-24b_4,\\
\Delta&=-b_2^2b_8-8b_4^3-27b_6^2+9b_2b_4b_6,\\
j&=\frac{c_4^3}{\Delta}.
\end{aligned}
$$

These algebraic quantities must be computed exactly before any floating-point transformation is applied.

### 2.2 Invariants and model-dependent data

The following quantities are candidate inputs for arithmetic investigations, but they do not all have the same mathematical status:

- **Conductor $N_E$:** an arithmetic invariant of the elliptic curve over its base field.
- **Discriminant Δ:** a quantity attached to a Weierstrass model; a theory must specify whether it uses a model discriminant or the minimal discriminant.
- **$j$-invariant:** an isomorphism invariant that classifies elliptic curves over an algebraically closed field up to isomorphism, but does not by itself classify their rational forms over ℚ.
- **Mordell–Weil rank $r_E$:** the rank of the finitely generated group $E(\mathbb Q)$; algebraic rank must be distinguished from analytic rank and from computational rank bounds.
- **Regulator:** defined using the Néron–Tate height pairing and a specified basis convention; its definition and normalization must be stated.
- **Periods:** depend on a chosen invariant differential and integration convention; a normalized period must state both.

A feature map must record the exact model, minimality convention, differential normalization, and arithmetic source used for each quantity.

### 2.3 Equivalence relations

At minimum, distinguish:

1. Isomorphism over ℚ.
2. Isomorphism over an algebraic closure.
3. Isogeny over ℚ.
4. Equality of selected numerical invariants.

These relations are not interchangeable. A map defined on individual Weierstrass equations may behave differently from a map defined on isomorphism classes or isogeny classes.

The domain of every proposed ACSC map must declare which objects are being identified.

## 3. Geometric structures

### 3.1 Manifolds and maps

A smooth manifold is a space locally modeled on Euclidean space with a compatible smooth structure. A map between smooth manifolds must be assigned a domain and codomain; differentiability, rank, injectivity, surjectivity, and invertibility are separate properties.

A coordinate representation is not automatically an intrinsic geometric object. Coordinate dependence must be separated from invariant structure.

### 3.2 Metrics and distances

A metric is additional structure on a set or manifold. A feature vector does not possess a unique physically meaningful metric by virtue of being a feature vector.

For every geometric representation, specify:

- The set or manifold on which the metric is defined.
- The metric tensor or distance function.
- Coordinate and normalization conventions.
- Whether the metric is intrinsic, induced, or chosen for an experiment.
- The invariance or distortion property being claimed.

A rescaling of one coordinate can change Euclidean distances and nearest-neighbor relations. Therefore, normalization constants must be treated as model choices unless independently derived.

### 3.3 Curvature and connections

For a specified metric and compatible connection, curvature is derived from the connection. A scalar-valued data feature or Hessian is not automatically a curvature tensor.

Any proposed symbolic or entropy curvature must be defined by its tensor type, transformation behavior, connection, and relation to an established geometric construction.

## 4. Differential forms and cohomology

Let $X$ be a smooth manifold. The exterior derivative maps $k$-forms to $(k+1)$-forms:

$$
d:\Omega^k(X)\rightarrow\Omega^{k+1}(X),
\qquad d^2=0.
$$

A form α is **closed** when $d\alpha=0$, and **exact** when there exists a form β such that $\alpha=d\beta$. Every exact form is closed, but a closed form need not be exact.

The de Rham cohomology group is

$$
H^k_{\mathrm{dR}}(X)
=
\frac{\ker(d:\Omega^k\to\Omega^{k+1})}
{\operatorname{im}(d:\Omega^{k-1}\to\Omega^k)}.
$$

A nontrivial cohomology claim requires a specified closed form and proof that it is not exact, or an equivalent nonzero class calculation.

### 4.1 Consequence for scalar-derived forms

If $\mathcal M:X\to\mathbb R$ is a globally defined smooth scalar field and

$$
\theta=d\mathcal M,
$$

then

$$
d\theta=d^2\mathcal M=0
$$

and

$$
[\theta]=0\in H^1_{\mathrm{dR}}(X).
$$

Thus a globally defined scalar potential cannot, by itself, produce a nonzero de Rham class through its differential. Any alternative ECC construction must specify a mathematically different object, such as a closed non-exact form, local potentials with nontrivial transition data, or curvature of a nontrivial bundle.

These possibilities are distinct theories until a derivation establishes a relationship between them.

## 5. Topology and finite data

Persistent homology studies topological features of a filtration constructed from specified data and a specified notion of distance or adjacency.

For a finite point cloud, the reported persistence depends on:

- The sampled points.
- The metric or dissimilarity.
- The filtration.
- The coefficient field.
- The scale range.
- The sampling and preprocessing procedures.

A persistent feature in a finite point cloud is not, by itself, proof that the source of the data is a smooth manifold with a corresponding nontrivial de Rham cohomology class.

Computational topology, abstract topology of a proposed space, and physical topology inferred from observations must be reported as separate claims.

## 6. Variational and physical foundations

A field theory requires a defined configuration space and an action. In a spacetime formulation, a typical action has the structure

$$
S[\psi,g,\ldots]
=
\int_{\mathcal M}
\mathscr L(\psi,\nabla\psi,g,\ldots)\,d\mu_g
+
S_{\partial\mathcal M},
$$

where $\mathscr L$ is a scalar Lagrangian, $d\mu_g$ is the metric volume measure (locally $\sqrt{|\det g|}\,d^dx$), and the field content and boundary contribution are explicitly specified. For Lorentzian metrics, the determinant and volume-measure convention must be stated consistently with the chosen signature.

A complete derivation must state:

1. The independent fields and allowed variations.
2. The spacetime dimension, signature, and curvature conventions.
3. The dimensions and units of every term.
4. Boundary conditions and any necessary boundary terms.
5. The Euler–Lagrange equations.
6. The stress-energy tensor obtained from the same action.
7. The relevant Noether identities and conservation equations.
8. The regularity and stability assumptions required by the equations.

A conservation equation cannot be inferred solely from the closure of a differential form. Its derivation must be consistent with the action, field equations, and geometric identities.

### 6.1 Recovery limits

A proposed physical extension must identify a parameter or controlled limit in which established physics is recovered. The limit must be derived from the same action and conventions used to obtain the proposed field equations.

A numerical fit near a conventional solution is not a proof of an analytic recovery limit.

## 7. Computational discipline

Computational work must preserve the distinction between exact and approximate operations.

- Use exact integer or rational arithmetic for algebraic identities whenever feasible.
- State the precision, algorithm, and error controls for numerical calculations.
- Identify any floating-point conversion and logarithm branch choices.
- Record random seeds and the generator algorithm.
- Test edge cases and known identities with positive and negative fixtures.
- Separate synthetic fixtures from empirical inputs.
- Preserve failed runs and discrepancies.

A software test verifies only the property it actually tests. It does not prove a larger mathematical or physical interpretation.

## 8. Initial reference shelf

The following works provide standard entry points for the foundational subjects. Specific theorem use must be checked against the relevant edition and statement.

### Elliptic curves and arithmetic geometry

- Joseph H. Silverman, *The Arithmetic of Elliptic Curves*, Graduate Texts in Mathematics 106, Springer.
- Joseph H. Silverman, *Advanced Topics in the Arithmetic of Elliptic Curves*, Graduate Texts in Mathematics 151, Springer.

### Algebraic geometry and topology

- Robin Hartshorne, *Algebraic Geometry*, Graduate Texts in Mathematics 52, Springer.
- Raoul Bott and Loring W. Tu, *Differential Forms in Algebraic Topology*, Graduate Texts in Mathematics 82, Springer.
- Allen Hatcher, *Algebraic Topology*, Cambridge University Press.

### Differential geometry and relativity

- John M. Lee, *Introduction to Smooth Manifolds*, Graduate Texts in Mathematics 218, Springer.
- Robert M. Wald, *General Relativity*, University of Chicago Press.
- Sean M. Carroll, *Spacetime and Geometry: An Introduction to General Relativity*, Addison-Wesley.

This reference shelf is introductory, not exhaustive. Theory-specific claims require primary sources and more specialized references.
