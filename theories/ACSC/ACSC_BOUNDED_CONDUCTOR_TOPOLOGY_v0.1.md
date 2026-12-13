# ACSC Bounded-Conductor Subfamilies and Discrete Image Topology

**Protocol:** ACSC-IMAGE-TOPOLOGY-BOUNDED-CONDUCTOR-001  
**Scope:** The numerical table concerns only the pinned 222-class cohort. Global finiteness is a theorem-level consequence of Shafarevich's theorem.

## 1. Global bounded-conductor statement

For each integer \(C\ge1\), set
\[
X_{\le C}=\{[E]\in\mathscr E_{\mathbb Q}^{\mathrm{iso}}:N_E\le C\}.
\]
Every prime of bad reduction divides \(N_E\), so every curve in \(X_{\le C}\) has good reduction outside the fixed finite set consisting of the real place and the primes \(p\le C\). Shafarevich's finiteness theorem therefore implies that \(X_{\le C}\) is finite.

It follows that for every sequence of pairwise distinct classes \([E_n]\), \(N_{E_n}\to\infty\). Since the first coordinate of \(\mathcal A_0\) is \(\log N_E\), the first image coordinate also tends to infinity. No sequence of distinct points of \(S=\mathcal A_0(X)\) can therefore accumulate at a finite point of \(\mathbb R^4\).

## 2. Frozen-cohort subfamily counts

The accompanying JSON report is generated from the Git-blob-pinned cohort file. The 222 rows are the distinct rational-isomorphism classes represented by the 111 frozen collision pairs; they are not every elliptic curve up to the stated conductor.

| Conductor bound | Rational-isomorphism classes in cohort | Isogeny classes in cohort | Distinct conductors represented |
|---:|---:|---:|---:|
| \(N\le128\) | 16 | 6 | 4 |
| \(N\le192\) | 28 | 8 | 5 |
| \(N\le256\) | 28 | 8 | 5 |
| \(N\le384\) | 44 | 17 | 9 |
| \(N\le512\) | 84 | 27 | 11 |
| \(N\le640\) | 112 | 40 | 15 |
| \(N\le768\) | 156 | 54 | 18 |
| \(N\le960\) | 222 | 73 | 24 |
| \(N\le1024\) | 222 | 73 | 24 |

The cohort has 24 distinct conductors, ranging from 32 to 960. The full conductor-frequency distribution is in the committed JSON report.

## 3. Topological consequences

1. \(S\subseteq\mathbb R^4\) is locally finite, closed, and discrete. Every fixed positive diagonal weighting \(D_{\boldsymbol\lambda}\) is a homeomorphism, so \(S_{\boldsymbol\lambda}=D_{\boldsymbol\lambda}S\) has the same properties.
2. For every positive weight vector, the signature quotient \(Q=X/{\sim_{\mathcal A_0}}\) is isometric to \(S_{\boldsymbol\lambda}\), and therefore is discrete.
3. The original domain \(X\), equipped only with the pullback pseudometric from \(\mathcal A_0\), is not \(T_0\) when a nontrivial signature fiber exists. Classes in a common fiber have identical pseudometric balls. Discreteness of \(S\) does not separate those classes.
4. A continuous map from a connected parameter space into a discrete image \(S_{\boldsymbol\lambda}\) must be constant. Thus a future nonconstant continuous physical parametrization cannot simply take values in this raw image with the inherited topology; it would require a separately defined completion, envelope, or different state space. This conditional consequence is not a physical no-go theorem.
5. Persistent homology of a finite sample remains a calculation on that finite point cloud. It cannot override the global theorem that the full raw feature image is discrete.

## 4. Non-claims

The table is not a global conductor census. The theorem does not assign an intrinsic topology to \(X\), establish a positive-dimensional manifold, prove a physical correspondence, or authorize changes to the ACSC signature.

## 5. Reference

J. H. Silverman, *The Arithmetic of Elliptic Curves*, 2nd ed., GTM 106, Springer, Chapter IX, §6, Theorem 6.1 (Shafarevich finiteness).
