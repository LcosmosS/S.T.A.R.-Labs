# ACSC-TAMAGAWA-001 — Independent Wild-Conductor Evidence Protocol v0.1

**Protocol ID:** ACSC-TAMAGAWA-WILD-001  
**Version:** 0.2  
**Status:** Prospective evidence-resolution protocol and Route C/Route D separation standard; no direct p=2 or p=3 Route D Swan term is certified by this document  
**Supersedes:** `ACSC_TAMAGAWA_WILD_CONDUCTOR_EVIDENCE_PROTOCOL_v0.1.md` prospectively; v0.1 is retained as the historical version  
**Parent:** `ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.2.md` and `ACSC_TAMAGAWA_INDEPENDENT_IMPLEMENTATION_PROTOCOL_v0.1.md`  
**Target:** The exact 222 rational-isomorphism classes in the frozen 111-pair ACSC-TAMAGAWA-001 cohort

## 1. Objective and present evidence boundary

For an elliptic curve $E/\mathbb Q$ and a rational prime $p$, write
$$
f_p(E)=\epsilon_p(E)+\delta_p(E),
$$
where $f_p(E)=v_p(N_E)$ is the conductor exponent, $\epsilon_p$ is the tame contribution, and $\delta_p$ is the Swan (wild) conductor.

For an elliptic curve's two-dimensional $\ell$-adic representation $V_\ell(E)$, with $\ell\ne p$, the representation-theoretic definitions are
$$
\epsilon_p(E)=\operatorname{codim}V_\ell(E)^{I_p},
\qquad
\delta_p(E)=\operatorname{Swan}_p(V_\ell(E)),
$$
and
$$
f_p(E)=\operatorname{codim}V_\ell(E)^{I_p}
       +\operatorname{Swan}_p(V_\ell(E)).
$$
Here $I_p$ is inertia in $G_{\mathbb Q_p}$. For elliptic curves over $\mathbb Q_p$, the wild term vanishes for $p\ge5$; the unresolved cases in this cohort are additive reduction at $p=2,3$.

The frozen cohort contains 222 additive classes at $p=2$ and 16 at $p=3$, with the latter a subset of the former. PR #15's 1,560-row Python/Hecke agreement includes a field called `wild_swan_exponent_candidate`; the comparator explicitly reports that independent wild-exponent verification at 2 and 3 is false. That field is a candidate output, not an independent certification.

This protocol resolves the evidence question, not the values themselves. It introduces no invented newform labels, root numbers, levels, or Swan exponents.
### 1.1 Interpreting the completed PR #20 result

For the completed PR #20 local-certification result, the reported quantity at \(p=2,3\) is a **Route C residual**, denoted
\[
\delta_p^{C,\mathrm{res}}(E):=f_p^{\mathrm{form}}(E)-\epsilon_p^{\mathrm{Sage,generic}}(E)=v_p(N_f)-\epsilon_p^{\mathrm{Sage,generic}}(E).
\]
Here \(N_f\) is the level of the matched LMFDB newform, so \(v_p(N_f)\) supplies the source-channel total-conductor exponent. The tame term is obtained from the generic-Sage local reduction classification (0 for good, 1 for multiplicative, and 2 for additive reduction).

This is a residual obtained by subtracting the generic-Sage tame classification from the matched newform-level total exponent. It is **not** a direct inertia-filtration calculation, does not exhibit the action of inertia or wild inertia on \(V_\ell(E)\), and is **not** a separately evaluated Swan integral. Python/Hecke agreement with this tuple does not convert the residual into Route D evidence. The PR #20 results and their historical artifacts remain unchanged; this subsection clarifies their interpretation and does not retroactively change the computation.

Use distinct notation and provenance fields for the two objects:
- Route C residual: \(\delta_p^{C,\mathrm{res}}\), derived from \(v_p(N_f)-\epsilon_p^{\mathrm{Sage,generic}}\).
- Route D Swan value: \(\delta_p^{D,\mathrm{Swan}}=\operatorname{Swan}_p(V_\ell(E))\), obtained from a certified local representation and ramification filtration.

Do not label the Route C residual as a directly computed Swan integral or as a completed Route D calculation.

## 2. Evidence layers that must not be conflated

The final report must distinguish the following:

| Layer | Evidence | What it can establish | What it cannot establish |
|---|---|---|---|
| A | Python/Hecke field agreement | Separate implementations returned the same prescribed fields on the frozen input | Correctness of both implementations, independent input truth, or independent Swan conductor |
| B | Ogg identity | Internal structural consistency among local outputs | Independent derivation of the conductor exponent |
| C | Independent newform level and exact coefficient match, plus independently certified local reduction class | The exact factorization supplies each local conductor exponent; together with $\epsilon_p=0,1,2$ for good, multiplicative, additive reduction, it gives $\delta_p=v_p(N_f)-\epsilon_p$ | By itself, it does not compute the local inertia filtration; independence is lost if the level was copied from the curve-conductor/local-Tate record or reduction class was not independently checked |
| D | Direct local ramification filtration | The Artin conductor and Swan term from the local Galois representation, if the representation and filtration are certified | Anything not covered by the exact local-field and representation certificate |
| E | Independent agreement of C and D with Tate outputs | Strong local conductor corroboration with separately sourced global and local arithmetic | A proof of every program or a physical ACSC correspondence |

No row may be promoted from one layer to another by wording alone.

## 3. Frozen cohort and row contract

The target remains exactly the curve labels and three representatives pinned by:
- `data/ACSC-TAMAGAWA-001/target_scope.json`;
- `data/ACSC-TORSION-001/representative_cohort.json`;
- the referenced source, fiber, and torsion hashes.

No live query may expand or replace the target during validation. The expected registry has one row per unique curve label (222 rows). A newform label may legitimately recur for multiple curves in the same rational isogeny class; uniqueness is required for `curve_label`, not for `newform_label`.

The local result table must have one row for every target curve at each of $p=2$ and $p=3$, including rows where the curve has good reduction at one of those primes. Each row records at minimum:
- curve label and rational-isomorphism class key;
- prime $p$, reduction class and Kodaira symbol;
- Tate/Python/Hecke values $f_p,\epsilon_p,\delta_p^{\rm candidate}$, separately named by implementation;
- independent level-derived exponent $v_p(N_f)$, when the newform record is valid;
- independent inertia invariant dimension and $\epsilon_p^{\rm local}$, when certified;
- direct ramification-filtration Swan value $\delta_p^{\rm ram}$, when certified;
- evidence source IDs, exact hashes, software versions, and status.

Use `VERIFIED_NEWFORM_LEVEL`, `VERIFIED_RAMIFICATION`, `VERIFIED_CROSSCHECK`, `CONTRADICTION`, or `UNRESOLVED` for the final per-curve/per-prime evidence status. Missing data, ambiguous form matches, incomplete extensions, or an uncertified stabilization step are `UNRESOLVED`, not zero.

## 4. Route C — newform-level anchor

### 4.1 Registry construction

Create `data/ACSC-TAMAGAWA-001/newform_reference.csv` from a source distinct from the local Tate outputs. The required header is supplied in `newform_reference.template.csv`; its current header-only state is intentional.

For each of the 222 curve labels, the registry must contain:

- exact `curve_label` and `isogeny_class_label`;
- the source's normalized `newform_label`;
- `weight=2` and trivial nebentypus (or an explicit reason why the candidate is not the expected elliptic-curve form);
- exact positive integer `level`;
- exact root number, which must be either -1 or +1;
- the fixed set of good primes used for the preliminary coefficient fingerprint and the corresponding exact coefficients;
- the Sturm bound, full q-expansion comparison range, and SHA-256 of the canonical exact coefficient sequence;
- source name, stable record URL, exact query/API request, data release or commit, retrieval timestamp in UTC;
- an HTTPS source URL and SHA-256 of the exact raw source response for that curve/newform record, stored in the row's `source_url` and `source_sha256` fields. The SHA-256 of the complete normalized registry file is stored in the source manifest, not in the registry itself, so the registry hash is not self-referential;
- a statement of how the curve/isogeny-class to newform link was established.

The preferred primary source is the normalized weight-two newform record (for example, the `mf_newforms` source table described in the [Cremona modular-forms schema](https://github.com/JohnCremona/CMFs/blob/master/PostgresSchema.md)); an independent maintained database or archived source should be used as a second source where available. The [LMFDB elliptic-curve table](https://www.lmfdb.org/api/ec_curvedata/) and [local-data table](https://www.lmfdb.org/api/ec_localdata/) are useful for provenance-controlled reference comparisons, but an `ec_localdata` row is not an independently executed Tate algorithm. Record that distinction explicitly.

Do not infer a newform label from a curve label string alone. Use an initial good-prime fingerprint only as a deterministic lookup prefilter: by default, record the exact coefficients $a_q(E)=q+1-\#E(\mathbb F_q)$ for all rational primes $q\le31$ not dividing the candidate level. A match on this short fingerprint is **not** a proof that the modular forms are equal.

The final curve/newform association must be certified by exact equality of normalized q-expansions through the Sturm bound. For weight $k=2$, level $N$, and trivial character, set
$$
B(N,2)=\left\lfloor\frac{2}{12}[\mathrm{SL}_2(\mathbb Z):\Gamma_0(N)]\right\rfloor
=\left\lfloor\frac{N}{6}\prod_{q\mid N}\left(1+\frac1q\right)\right\rfloor.
$$
Compare every exact coefficient $a_n(E)$ and $a_n(f_E)$ for $1\le n\le B(N,2)$. Derive the curve coefficients from exact good-prime point counts and independently certified local Euler factors at primes dividing $N$, then apply the standard multiplicative and prime-power recurrences. The form source must provide exact coefficients or an exact representation from which they can be recovered. Record the computed Sturm bound, coefficient range, canonical serialization, and SHA-256 of the complete coefficient sequence. Equality through this bound certifies equality of the two modular forms under the stated weight, level, and character assumptions. A failed comparison is a contradiction; an unavailable or ambiguous coefficient sequence is unresolved.

### 4.2 Level-derived exponents

For a matched normalized newform $f_E$ of level $N_f$, define
$$
f_p^{\rm form}(E)=v_p(N_f).
$$
The exact factorization of $N_f$ supplies each local exponent, not merely the product of an unspecified collection of local factors. Require $N_f=N_E$ and compare $f_p^{\rm form}$ with the Tate/Python/Hecke $f_p$ for every bad prime, including 2 and 3.

This is a global modular-form anchor whose prime factorization yields local exponents. It is independent only to the extent that the newform level and curve/newform linkage come from a separately versioned source and are not copied from the same LMFDB curve or local-data record. If provenance demonstrates that the level was simply copied from the original curve conductor field, downgrade the comparison to a database consistency check.

### 4.3 Root number and functional-equation check

The root number must come from the newform source record or a separate documented calculation. The PR #15 numerical functional-equation harness may be run after the full registry is frozen and hashed. Its numerical precision, truncation, tail bounds, precision stability, and decision tolerance must be included in the output.

A passing functional-equation check supports the consistency of the registry's global level/root number and coefficient data. It is not, by itself, a local Swan calculation or a proof of the modularity correspondence. It must not infer a root number from a Tate output or silently replace a missing newform level with the curve-label conductor.

### 4.4 What Route C can say about the wild term

If the newform match is certified through the Sturm bound and its level is independently sourced, $f_p^{\rm form}=v_p(N_f)$ is an external anchor for the local conductor exponent. Independently produce and certify a $p$-minimal integral Weierstrass model. For this certified model, classify the reduction using exact invariant valuations, without reading the Tate candidate's Kodaira or Swan fields:
$$
\begin{array}{ll}
v_p(\Delta_{\min})=0 &: \text{good reduction},\\
v_p(\Delta_{\min})>0,\quad v_p(c_4)=0 &: \text{multiplicative reduction},\\
v_p(\Delta_{\min})>0,\quad v_p(c_4)>0 &: \text{additive reduction}.
\end{array}
$$
Here $v_p(c_4)=+\infty$ when $c_4=0$. The p-minimality certificate must state the exact model, its $c_4,c_6,\Delta$, the valuations, and the independent minimization check used; a model supplied only as an unverified output of the same Tate routine is insufficient. Set $\epsilon_p=0$, $1$, or $2$ for good, multiplicative, or additive reduction respectively. Then
$$
\delta_p^{C,\mathrm{res}}=v_p(N_f)-\epsilon_p.
$$
For the 222 additive rows at $p=2$, and the 16 additive rows at $p=3$, this specializes to $\delta_p^{C,\mathrm{res}}=v_p(N_f)-2$. For good or multiplicative rows at these primes, the wild term must be zero. A negative result, or a nonzero wild term on a non-additive row, is a contradiction requiring investigation. This gives a Route C conductor residual when the newform-level provenance and local reduction classification both pass. It does not, by itself, provide a direct inertia-filtration calculation or a separately evaluated Swan integral. The p-minimality and reduction-class certificates must be generated independently of the candidate Swan field and the Tate routine's reported Kodaira/Swan output. If the newform level was copied from the same curve-conductor field, or if the reduction class is not independently certified, Route C is only a reference comparison and the row remains unresolved for independent wild validation.

## 5. Route D — direct local ramification filtration

### 5.1 Representation and local field

For each target curve and $p\in\{2,3\}$, choose and record a prime $\ell\ne p$, and set
$$
V_\ell(E)=T_\ell(E)\otimes_{\mathbb Z_\ell}\mathbb Q_\ell.
$$
Specify the local Weierstrass model, the exact embedding/local field conventions, the chosen $\ell$, and the construction used to determine the inertia action.
The Route D certificate must make the local-field and residue conventions explicit rather than leaving them implicit in software defaults. At minimum, record:

1. The base field \(K=\mathbb Q_p\), the selected finite extension \(L/K\) used for the calculation (or the explicit Galois closure if the initially selected extension is not Galois), its defining polynomial, coefficient field, chosen root, and the embedding into the fixed algebraic closure.
2. The ring of integers \(\mathcal O_L\), a specified uniformizer \(\pi_L\), the ramification index \(e(L/K)\), and residue degree \(f(L/K)\). State the valuation normalization, including \(v_K(p)=1\), \(v_L(\pi_L)=1\), and the restriction relation \(v_L|_K=e(L/K)v_K\).
3. The exact residue field \(k_L=\mathcal O_L/(\pi_L)\), its finite-field model and prime-subfield embedding, and the residue/reduction map used for coefficients and group or representation data.
4. The arithmetic-versus-geometric Frobenius convention and the chosen decomposition/inertia subgroup conventions. State how unramified and residue-field actions are separated from inertia and wild inertia.

A certificate with an unspecified residue field, valuation normalization, embedding, or Frobenius convention is incomplete and remains `UNRESOLVED`; different conventions must not be silently mixed across rows.

The computation must determine:
1. $\dim V_\ell(E)^{I_p}$, hence the tame term $\epsilon_p^{\rm local}=2-\dim V_\ell(E)^{I_p}$;
2. the finite wild-inertia image and its ramification filtration in a stated numbering convention;
3. $\dim V_\ell(E)^{P^u}$ or equivalent invariant dimensions for every nontrivial wild ramification subgroup;
4. the exact Swan sum and resulting $f_p^{\rm ram}$.

For a finite quotient with lower ramification groups $G_i$, the Artin-conductor formula is
$$
a(V)=\sum_{i\ge0}\frac{|G_i|}{|G_0|}
                  \operatorname{codim}V^{G_i}.
$$
The $i=0$ contribution is the tame term; the $i\ge1$ contribution is the Swan term. Equivalently, in upper numbering for wild inertia,
$$
\operatorname{Swan}_p(V)
=\int_{0}^{\infty}\operatorname{codim}V^{P^u}\,du.
$$
The protocol output must identify the exact convention and provide the ramification breaks, subgroup orders, invariant dimensions, and rational contributions. Do not mix lower and upper numbering without the Herbrand conversion.

### 5.2 Finite-quotient and stabilization requirement

A finite torsion calculation at a single $\ell^n$ is not automatically the full $\ell$-adic representation. The implementation must either:
- provide a proof that the selected finite quotient captures the entire wild inertia image and that the invariant dimensions used in the Swan sum are the $\ell$-adic invariant dimensions; or
- demonstrate stabilization over a predeclared sequence of $\ell^n$ levels and provide an independent mathematical bound proving that no further wild image or invariant-dimension change can occur.

Empirical stabilization alone is not a certificate. If no such proof/bound is available, the row remains `UNRESOLVED`.

The potentially good and potentially multiplicative cases must be handled separately. In a potentially good case, the extension and finite inertia action used to obtain good reduction must be specified and verified. In a potentially multiplicative case, the tame unipotent part and any quadratic twisting character must be treated explicitly; do not assume that a finite extension makes the entire Tate-module inertia image finite. The wild-inertia calculation must isolate the pro-$p$ contribution with exact upper/lower numbering conventions.

### 5.3 Independent implementation and certificates

The ramification calculation must not call the Python or Hecke Tate output to obtain its group filtration, invariant dimensions, or Swan sum. It may consume the frozen curve coefficients as input. Record:
- base field, chosen extension/Galois closure, defining polynomial, exact embedding, coefficient field, ring of integers, uniformizer, ramification index, residue degree, and normalized valuations;
- exact residue-field model, prime-subfield embedding, residue map, and arithmetic/geometric Frobenius convention;
- exact local field polynomial and coefficient precision/exact representation;
- local field extension and Galois group presentation;
- inertia subgroup and ramification groups/breaks;
- representation matrices or a mathematically sufficient exact description;
- invariant dimensions for all filtration steps;
- exact Swan contributions and sum;
- source derivation, software/version, code hash, and test vectors;
- an independent implementation or a line-by-line mathematical certificate.

If a full $\ell$-adic calculation cannot be certified, report the partial finite-level data as diagnostic only and keep the verdict unresolved.

## 6. Required comparison and decision rule

For each curve and each $p=2,3$, compare:
- Python and Hecke local algorithm outputs;
- $f_p^{\rm form}=v_p(N_f)$, where Route C has passed;
- $\epsilon_p^{\rm local}$ and $\delta_p^{\rm ram}$, where Route D has passed;
- $f_p^{\rm ram}=\epsilon_p^{\rm local}+\delta_p^{\rm ram}$.

Assign:

- **VERIFIED_NEWFORM_LEVEL:** the exact q-expansion matches through the Sturm bound; the newform level comes from a source independent of the curve-conductor/local-Tate record; the local reduction class and tame term $\epsilon_p$ are independently confirmed; and the independently derived tuple $(\epsilon_p,\delta_p^{C,\mathrm{res}},f_p^{\rm form})$, with $f_p^{\rm form}=v_p(N_f)$ and $\delta_p^{C,\mathrm{res}}=v_p(N_f)-\epsilon_p$, agrees componentwise with the corresponding Python and Hecke outputs. For additive rows this is $v_p(N_f)-2$; good or multiplicative rows must have zero wild term.
- **VERIFIED_RAMIFICATION:** the direct local representation/ramification certificate determines $\epsilon_p$, $\delta_p$, and $f_p$ with a certified wild-inertia filtration; the exact tuple $(\epsilon_p,\delta_p,f_p)$ agrees componentwise with the corresponding Python and Hecke outputs. Agreement of the Swan term alone is insufficient when the tame term or total exponent disagrees. A disagreement on any component between provenance-complete derivations is `CONTRADICTION`, not `VERIFIED_RAMIFICATION`.
- **VERIFIED_CROSSCHECK:** both Route C and Route D pass and their exact $f_p$, $\epsilon_p$, and $\delta_p$ values agree with each other and with the local algorithm outputs.
- **CONTRADICTION:** at least two valid, provenance-complete derivations disagree on any component of the conductor tuple $(\epsilon_p,\delta_p,f_p)$. In particular, agreement of the wild term does not override disagreement in the tame term or total exponent. Preserve all outputs; do not majority-vote or rewrite a result to force agreement.
- **UNRESOLVED:** any required source, form match, local reduction-classification proof, local-field extension, filtration, representation, stabilization proof, or independent implementation is missing or ambiguous.

A newform-level match without the independent additive-classification and source-provenance gates may be reported as FORM_LEVEL_MATCH_ONLY; it is not independent Swan certification. A local ramification result without a validated newform association may be reported as LOCAL_RAMIFICATION_CERTIFIED_ONLY, with its exact scope. Either complete Route C or complete Route D can independently resolve a row; completing both yields the stronger cross-check status.
## 7. Ogg identity and LMFDB local data

Ogg's formula
$$
f_p=v_p(\Delta_{\min})+1-m_p
$$
is retained as an internal structural check only when the terms are produced by the same Tate calculation. It does not independently validate a conductor exponent.

The [LMFDB `ec_localdata` schema](https://www.lmfdb.org/api/ec_localdata/) exposes conductor and discriminant valuations, Kodaira symbols, reduction type, root numbers, and Tamagawa numbers. A frozen copy is useful as a comparison corpus if query, timestamp, raw response, schema, and hashes are recorded. It remains reference data, not an independent Tate computation or direct ramification-filtration calculation.

The LMFDB's reviewed [conductor definition](https://www.lmfdb.org/knowledge/show/ec.conductor) distinguishes good, multiplicative, and additive exponents and notes the special wild contribution at primes above 2 and 3. The decomposition of the tame baseline as 0, 1, or 2 for good, multiplicative, or additive reduction is also summarized in [MathWorld's elliptic-curve conductor reference](https://mathworld.wolfram.com/EllipticCurveConductor.html). For the additive rows in this cohort at p=2 and p=3, an independently certified additive classification fixes the tame baseline at 2; the good and multiplicative rows have tame baseline 0 or 1 and no wild term.

## 8. Machine-readable deliverables

The required files are conditional on the evidence route actually selected; a route that is not selected does not create a missing-deliverable failure.

1. **Route C — newform-level evidence only:** `data/ACSC-TAMAGAWA-001/newform_reference.csv`, with exactly 222 unique curve-label rows. Each row contains its HTTPS `source_url` and SHA-256 of that raw source response (`source_sha256`). The complete normalized registry-file SHA-256 is recorded in `data/ACSC-TAMAGAWA-001/newform_source_manifest.json`, not in the registry itself.
2. **Route C — source manifest:** `data/ACSC-TAMAGAWA-001/newform_source_manifest.json`, containing source/release/query/retrieval metadata, raw-response hashes, the normalized registry-file hash, and the registry schema/version.
3. **Route D — local ramification evidence only:** `data/ACSC-TAMAGAWA-001/wild_ramification_certificates/`, containing exact per-curve/per-prime JSON certificates for every row claimed under Route D.
Each Route D JSON certificate must carry the residue conventions and representation/filtration data listed in Sections 5.1 and 5.3 as explicit fields, not prose-only assumptions. It must include the local-field and residue-field identifiers, valuation normalization, uniformizer, decomposition and inertia conventions, Frobenius convention, representation coefficient field/basis or exact equivalent action, filtration numbering and Herbrand conversion, subgroup orders/breaks, invariant dimensions, and exact rational Swan contributions. A certificate that gives only a final integer Swan value without these reconstructible inputs is insufficient.
4. **Required regardless of route:** `reports/ACSC-TAMAGAWA-001/wild-conductor-evidence.json`, a deterministic aggregate report containing every frozen curve and each $p\in\{2,3\}$ row exactly once, the selected route(s), all available evidence fields, and reconciled status counts. A route-specific value may be reported as verified only when that route's complete requirements pass.
5. A separately pinned implementation, dependency lock, tests, and workflow for each executed route. The workflow must fail closed on missing or duplicate rows required by the selected route, malformed hashes, nonunique newform matches or source-level mismatch when Route C is selected, missing ramification certificates when Route D is selected, missing aggregate report rows, or unresolved certification gates for any row claimed as verified.

No placeholder record may be interpreted as a measured value. The supplied newform registry template is intentionally header-only until genuine Route C source records are obtained; Route D may proceed without populating that registry.

## 9. Activation boundary and non-claims

This protocol is prospective. It does not claim:
- that a 222-row newform registry has been collected;
- that the modular form for each curve has already been independently identified;
- that a numerical functional-equation smoke test proves modularity;
- that any $p=2$ or $p=3$ Swan exponent has been independently certified;
- that Ogg's formula or an LMFDB local-data row is an independent local derivation;
- that Python/Hecke agreement proves the Tate algorithm;
- that the finite cohort is complete beyond its pinned scope;
- that an ACSC signature change, injectivity theorem, or physical correspondence follows.

The next action is source acquisition and validation, not another arithmetic-coordinate search.

## 10. Version 0.2 change record

Version 0.2 preserves the v0.1 evidence architecture and adds an explicit interpretation boundary for the completed PR #20 Route C residual. It distinguishes \(\delta_p^{C,\mathrm{res}}\) from the Route D Swan value, makes the local-field, valuation, residue-field, and Frobenius conventions mandatory Route D certificate inputs, and states that no Route D calculation is executed or certified by PR #20. No historical computation, cohort, source pin, or certification count is changed.