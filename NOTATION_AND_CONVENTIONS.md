# Notation and Conventions

**Version:** 0.1  
**Status:** Shared baseline; theory-specific conventions must be declared explicitly

## 1. General notation

- ℚ: rational numbers.
- ℝ: real numbers.
- ℂ: complex numbers.
- $E/\mathbb Q$: an elliptic curve over the rational numbers.
- $X,Y,M$: spaces or manifolds; the meaning is stated at first use.
- $C^k$: $k$-times continuously differentiable.
- $C^\infty$: smooth.
- $\Omega^k(X)$: smooth differential $k$-forms on $X$.
- $H^k_{\mathrm{dR}}(X)$: degree-$k$ de Rham cohomology.
- $d$: exterior derivative.
- $\nabla$: a connection or covariant derivative; the connection must be identified.
- $g$: a metric tensor; its signature and geometric role must be stated.
- $S$: an action functional when used in a field-theory document.
- $\mathscr L$: a scalar Lagrangian when integrated against an invariant volume measure. If a Lagrangian density is used instead, define the density and do not multiply it by a second volume measure.

Do not reuse a symbol for different objects within the same document without an explicit declaration.

## 2. Arithmetic notation

For an elliptic curve $E/\mathbb Q$:

- $N_E$: conductor.
- $\Delta_E$: discriminant, with the model or minimal-discriminant convention stated.
- $c_4(E)$: fourth invariant of a specified Weierstrass model.
- $j(E)$: $j$-invariant.
- $r_E$: algebraic Mordell–Weil rank unless otherwise specified.
- $R_E$: regulator, with height and basis conventions stated.
- $\Omega_E$: period, with invariant differential and integration convention stated.

Use different notation for analytic rank, rank bounds, numerical estimates, and proven algebraic rank.

## 3. Mapping notation

A candidate map is written

$$
\Phi:X\rightarrow Y,
$$

where the domain $X$, codomain $Y$, and object-level equivalence relation are defined.

When several mapping families are considered, label them separately, for example $\Phi_1,\Phi_2,\ldots$. Do not call them one canonical map unless a result proves that they are equivalent in the relevant sense.

Every numerical feature map must state its normalization, units, and treatment of missing or undefined values.

## 4. Differential geometry conventions

Each theory involving curvature must declare:

- Metric signature.
- Riemann tensor definition.
- Ricci tensor contraction.
- Ricci scalar definition.
- Index placement and raising/lowering convention.
- Orientation and volume-form convention.
- Units and coordinate dimensions.

This repository does not impose one global curvature-sign convention. A theory document must state its convention at the beginning, and all derived equations in that document must use it consistently.

## 5. Differential forms and cohomology

Use $d\alpha$ for the exterior derivative of a form α.

Use:

- closed: $d\alpha=0$;
- exact: $\alpha=d\beta$ for a globally defined β on the stated domain;
- cohomology class: $[\alpha]$;
- de Rham class: $[\alpha]\in H^k_{\mathrm{dR}}(X)$, where the degree and domain are explicit.

A statement that a form is closed must not be paraphrased as a statement that its cohomology class is nonzero.

For local potentials or bundle connections, specify charts, transition functions, overlap conditions, and the relevant global object.

## 6. Units and normalization

- State whether a quantity is dimensional or dimensionless.
- State the unit system and whether $c$, ℏ, or $k_B$ are set to one.
- Never add terms with incompatible physical dimensions.
- Do not assign physical units to arithmetic invariants without a derivation or an explicitly declared model convention.
- A coordinate scale chosen for visualization is not a physical calibration.
- Logarithms must have dimensionless arguments.
- Specify the logarithm base and complex branch where relevant.

## 7. Numerical conventions

Every numerical experiment must record:

- Numeric data types and precision.
- Exact-to-floating-point conversion points.
- Rounding and tolerance rules.
- Distance metric and tie-breaking rules.
- Missing-data behavior.
- Random-number generator, seed, and stream behavior.
- Software and dependency versions.

The term exact is reserved for exact arithmetic or a mathematically exact statement. A high-precision numerical approximation is not exact.

## 8. Claim and evidence language

Use precise language:

- **Definition:** introduces an object or term.
- **Assumption/postulate:** adopted without derivation.
- **Proposition/theorem:** a mathematical claim with a proof.
- **Conjecture/hypothesis:** an unproved claim under investigation.
- **Model:** a specified representation or dynamical construction.
- **Prediction:** an outcome implied by a specified model before examination.
- **Observation:** a reported measurement with its provenance and uncertainty.
- **Empirical result:** an analysis result with its sample, method, controls, and uncertainty stated.

Describe verification scope explicitly. For example, “the identity passed the listed symbolic checks” is preferable to “the theory is mathematically validated.”


## 9. Markdown mathematics

For mathematical expressions in repository Markdown, use the GitHub-compatible delimiters consistently:

- Use `$...$` for inline mathematics.
- Use `$$...$$` on separate lines for display mathematics.
- Do not wrap LaTeX in Markdown code backticks inside dollar delimiters.
- Do not use `\(...\)` or `\[...\]` as math delimiters in GitHub Markdown documents.
- Do not place an equality operator on a line by itself inside a display-math block. Markdown may parse that line as a heading before the math renderer processes it. Keep the equality with its left-hand side, or use an `aligned` environment with `&=` and explicit row separators.
- Keep each display-math block balanced and check that every `\begin{...}` has a matching `\end{...}`.

These are rendering conventions; they do not relax the mathematical requirements for definitions, assumptions, domains, hypotheses, or proofs.
