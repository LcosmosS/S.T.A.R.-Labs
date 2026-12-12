# ACSC-TAMAGAWA-001: Independent Python/Hecke Implementation Protocol v0.1.1

**Status:** Full-cohort Python/Hecke software comparison passed; independent wild-conductor verification remains pending.
**Parent protocol:** `ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.2.md`.
**Scope:** fixed-cohort software validation only. This protocol does not authorize an ACSC signature change.

## 1. Objective and evidence layers

PR #14's two algorithms both ran inside SageMath. PR #15 adds a separately authored standard-library Python Tate engine and a Hecke.jl implementation from a pinned source revision. Agreement between these implementations is a software cross-check, not a proof of the algorithm or independent source-data validation.

The conductor exponent is decomposed as

\[ f_p = \epsilon_p + \delta_p, \]

where \(\epsilon_p=0,1,2\) for good, multiplicative, and additive reduction respectively, and \(\delta_p\) is the Swan (wild) term. For elliptic curves over \(\mathbb Q_p\), \(\delta_p=0\) for \(p\geq5\); the wild cases requiring an independent check are additive reduction at \(p=2,3\).

Three evidence layers must not be conflated:

1. Ogg's formula is an internal structural identity involving outputs of the same local reduction computation.
2. For \(p\geq5\), the conductor exponent is independently recomputed from the invariant valuations of a separately obtained \(p\)-minimal model.
3. For \(p=2,3\), the value \(f_p-\epsilon_p\) returned by either Tate engine is only a wild-exponent candidate until checked against independently sourced modular-form data or a ramification-filtration computation.

## 2. Ogg's identity: internal consistency only

\[ f_p = v_p(\Delta_{\min}) + 1 - m_p, \]

where \(m_p\) is the number of geometric components of the Kodaira fibre. This is a valid structural identity, but \(v_p(\Delta_{\min})\), the Kodaira symbol, and hence \(m_p\) are outputs of the same local calculation. A consistent error in that calculation can satisfy Ogg's identity. Therefore Ogg is not counted as an independent derivation or validation of \(f_p\). The Python and Hecke implementations may retain it as a diagnostic assertion, clearly labelled `internal_consistency_only`.

## 3. Independent tame check for p >= 5

Given a \(p\)-minimal integral model, the conductor exponent is obtained from the invariant signature:

- \(v_p(\Delta_{\min})=0\): good reduction and \(f_p=0\);
- \(v_p(c_4)=0\): multiplicative reduction and \(f_p=1\);
- otherwise: additive reduction and \(f_p=2\).

The independent implementation must first verify \(p\)-minimality without relying on the returned Kodaira symbol. For \(p>3\), the invariant-valuation criterion detects non-minimality when all three bounds hold: \(v_p(c_4)\geq4\), \(v_p(c_6)\geq6\), and \(v_p(\Delta)\geq12\). The model is \(p\)-minimal when these three conditions do not all hold. The implementation must reject an output model that fails this check.

Both Python and Hecke outputs record the Tate branch exponent, \(\epsilon_p\), the candidate \(\delta_p=f_p-\epsilon_p\), and—only for \(p\geq5\)—the separately computed invariant-valuation exponent. The latter must agree with the local algorithm. This is the principal independent local conductor check in the present scope.

## 4. External global conductor anchor

For each curve the builder carries the frozen curve-label conductor \(N_{\mathrm{label}}\). For each of the 666 represented models, the runner independently multiplies the computed local factors

\[ N_{\mathrm{local}}=\prod_{p\mid N_{\mathrm{label}}}p^{f_p}, \]

and compares the product with \(N_{\mathrm{label}}\). It likewise checks the product of local minimal-discriminant valuations against the frozen absolute minimal discriminant.

This is external to either PR #15 Tate implementation, but the current builder reuses the PR #14/LMFDB cohort and does not yet pin a per-curve newform-level record. The label conductor must therefore be described as a frozen external reference, not as a demonstrated independent newform derivation. Product agreement constrains only the total conductor: it does not identify an individual bad prime if multiple local exponents are in doubt.

## 5. Functional-equation check for p=2,3 wild cases

A separate numerical test is specified in `tools/check_acsc_modular_functional_equation.py`. It requires a future 222-row `newform_reference.csv` containing, for each curve, the associated normalized newform label, independently sourced level \(N\), global root number \(w_E\in\{-1,+1\}\), source URL, and source-file SHA-256. The reference must be downloaded, versioned, and independently reviewed before use. The harness must not silently substitute the curve-label conductor for the newform level or infer the root number from a Tate calculation.

For each curve, compute \(a_p=p+1-\#E(\mathbb F_p)\) at good primes by exact point counting. At bad primes use \(a_p=+1\) for split multiplicative reduction, \(-1\) for nonsplit multiplicative reduction, and \(0\) for additive reduction. Construct the prime-power coefficients by the elliptic-curve Euler-factor recurrences and then use multiplicativity for coprime indices.

With \(c=2\pi/\sqrt N\), evaluate at the centre

\[ \Lambda(1,t)=\sum_{n\leq M}\frac{a_n}{cn}\left(e^{-cnt}+w_Ee^{-cn/t}\right), \]

using \(\Gamma(1,x)=e^{-x}\), and compare at \(t=1\) and \(t\approx1.2\). The test is numerical evidence for the independently supplied level and root number, not a proof of modularity or a local Swan computation.

To make truncation explicit, use Deligne's bound \(|a_n|\leq d(n)\sqrt n\) and \(d(n)\leq2\sqrt n\). At the central point this gives the conservative two-tail bound

\[ T(M,t)=\frac{2}{c}\left(\frac{e^{-ct(M+1)}}{1-e^{-ct}}+\frac{e^{-c(M+1)/t}}{1-e^{-c/t}}\right). \]

The invariance check must report both truncated values, both tail bounds, the precision-stability estimate, and the total admissible discrepancy. Recompute at higher mpmath precision to estimate numerical rounding sensitivity; that sensitivity estimate is not a rigorous interval-arithmetic certificate. The harness must fail closed if the reference registry is incomplete, source hashes/URLs are absent, the independently sourced level disagrees with the local conductor product, or the two parameter evaluations differ beyond their declared numerical error budget.

The functional equation tests the global level and root number. It cannot by itself distinguish which local exponent is wrong when several prime exponents could explain a product mismatch. A one-prime-at-a-time diagnostic may be reported as a search heuristic, not an independent local Swan derivation.

## 6. Ramification-filtration fallback

For \(\ell\geq3\), \(\ell\ne p\), the wild term can be obtained from the Swan conductor of \(E[\ell]\), using the ramification filtration of the local field generated by its torsion. This is the definition-level local route and is reserved for any curve where the newform-level/functional-equation test leaves an unresolved discrepancy at \(p=2\) or \(p=3\). It requires local-field software and is not part of the standard-library CI job. If used, the field, Galois/ramification-group data, residue conventions, and Swan calculation must be archived for independent reproduction.

## 7. Frozen cohort and implementation comparison

The input builder pins `target_scope.json` and `representative_cohort.json` independently with SHA-256 file hashes and repository SHA-256 Git blob object IDs. It verifies the exact labels, collision pairs, rational-affine transformations, 222 classes, 111 pairs, 666 models, and 1,560 model/prime rows. The generated matrix is derived from the frozen PR #14 cohort; it is not an independent source dataset.

The Hecke adapter is pinned to version 0.41.4, source commit `6db2ba3dcee80d76f98e945f6dc6a44394c5cc47`. The application Project.toml and complete Manifest.toml are committed under julia/acsc-tamagawa; CI validates the pinned Hecke version and repository revision before calling Pkg.instantiate() without dependency re-resolution.

The comparator requires exact `(model_index,p)` coverage, unique keys, nonempty required local invariants, matching curve and representative identities, agreement of Kodaira symbol, reduction type, \(f_p\), \(v_p(\Delta_{\min})\), Tamagawa number, \(\epsilon_p\), and the candidate \(\delta_p\). It checks \(f_p=\epsilon_p+\delta_p\), requires \(\delta_p=0\) for \(p\geq5\), and checks the independent tame exponent wherever available. Raw minimal-model coefficients are diagnostics only and are not compared literally.

## 8. Cohort facts and acceptance

On the 222 frozen minimal base models, exact invariant valuations give additive reduction at \(p=2\) for 222/222 classes and at \(p=3\) for 16/222 classes; all 16 at \(p=3\) are also in the additive-at-2 set. These counts identify the wild-prime review population; they do not determine any \(\delta_p\).

Full Python/Hecke acceptance requires 1,560/1,560 rows from each implementation, no errors or missing/extra/duplicate keys, exact agreement on the required local fields, agreement with frozen conductor/discriminant references, and three-representative invariance. The functional-equation test remains pending until the independently sourced newform reference registry is complete. A passing unit suite is necessary but not sufficient for either full-cohort or wild-exponent verification.

## 9. Non-claims

- The frozen cohort is not independent source data.
- Ogg's identity is not an independent conductor derivation.
- The PR #15 Tate-derived \(\delta_2,\delta_3\) values are candidates until the functional-equation or ramification-filtration check passes.
- The functional-equation check is numerical evidence, not a proof or a prime-by-prime Swan derivation.
- The LMFDB/newform reference registry and eclib third path are not yet complete.
- No ACSC signature update, injectivity theorem, physical correspondence, or empirical ACSC support is claimed.
