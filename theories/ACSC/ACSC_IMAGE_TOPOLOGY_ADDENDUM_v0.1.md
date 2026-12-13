# ACSC Image Topology Addendum v0.1

**Research track:** Arithmetic–Cosmic Structure Conjecture (ACSC)  
**Parent:** ACSC_GEOMETRY_SPECIFICATION_v0.1.md  
**Status:** Derived topological consequence of the fixed v0.1 feature map  
**Scope:** The full set of rational-isomorphism classes over $\mathbb Q$, not only the frozen 5,113-class pilot

## 1. Result

Let

$$
X=\mathscr E_{\mathbb Q}^{\mathrm{iso}},
\qquad
\mathcal A_0([E])=
\left(\log N_E,\log|\Delta_E^{\min}|,\arctan(j_E),r_E\right),
$$

and let $S=\mathcal A_0(X)\subseteq\mathbb R^4$ have the Euclidean subspace topology.

**Theorem 1.** The feature image $S$ is locally finite in $\mathbb R^4$. Consequently, $S$ is closed and discrete. In particular, its induced topology is a countable, zero-dimensional topological manifold.

This is a statement about the feature image and its inherited Euclidean subspace topology. It does not give a topology on the original rational-isomorphism domain that distinguishes elements in the same $\mathcal A_0$-fiber.

## 2. Proof

Let $K\subseteq\mathbb R^4$ be compact. The first coordinate is $\log N_E$, so there is a real number $M$ such that

$$
\log N_E\le M
$$

for every $\mathcal A_0([E])\in K$. Hence

$$
N_E\le e^M.
$$

Choose an integer $C\ge1$ with $C\ge e^M$.

Let $T_C$ be the finite set of places of $\mathbb Q$ consisting of the real place and the finite primes not exceeding $C$. If $N_E\le C$, every prime of bad reduction divides $N_E$, so $E$ has good reduction at every finite prime outside $T_C$.

Shafarevich's finiteness theorem for elliptic curves over number fields states that, for a fixed finite set of places $T$, there are only finitely many isomorphism classes over the number field having good reduction outside $T$. Apply it with $K=\mathbb Q$ and $T=T_C$. There are only finitely many rational-isomorphism classes with conductor at most $C$.

Therefore $S\cap K$ is finite. Since this holds for every compact $K\subseteq\mathbb R^4$, $S$ is locally finite.

A locally finite subset of a Hausdorff space is closed and discrete. For completeness, every point has a compact neighbourhood meeting $S$ in finitely many points; a sufficiently small ball excludes all of those other points. The same finite-intersection property shows that every point outside $S$ has a neighbourhood disjoint from $S$. Thus $S$ is discrete and closed.

The domain $X$ is countable because every rational Weierstrass model is specified by a finite tuple of rational numbers. Hence $S$ is countable. A countable discrete space is second-countable and each singleton is a chart modeled on $\mathbb R^0$, so $S$ is a zero-dimensional topological manifold. $\square$

## 3. Consequences and limits

1. The earlier countability argument in the parent geometry specification can be strengthened: the full feature image has no accumulation point in $\mathbb R^4$.
2. Every bounded-conductor subfamily is finite. This follows from the same Shafarevich finiteness argument with the finite set of possible bad primes.
3. A finite-cohort persistent-homology analysis remains a description of a declared finite point cloud and metric. It does not establish positive-dimensional topology of the full arithmetic image.
4. For each fixed positive diagonal weight vector $\boldsymbol\lambda$, the quotient $Q=X/{\sim_{\mathcal A_0}}$ is isometric to the weighted image
   $
   S_{\boldsymbol\lambda}=D_{\boldsymbol\lambda}S,
   $
   not necessarily to the unweighted image $S$ with its original Euclidean metric. The map $D_{\boldsymbol\lambda}$ is a homeomorphism, so the weighted image remains closed, locally finite, and discrete; the induced metric topology on $Q$ is discrete.
5. Non-injectivity remains unchanged. Distinct rational-isomorphism classes in the same signature fiber still have zero distance under the pullback pseudometric on $X$.
6. For any integer $C\ge 1$, the full arithmetic subfamily
   $
   X_{\le C}=\{[E]\in X:N_E\le C\}
   $
   is finite. Consequently, for any sequence of pairwise distinct rational-isomorphism classes $[E_n]$, one has $N_{E_n}\to\infty$ and the first feature coordinate $\log N_{E_n}\to\infty$. No sequence of distinct points of $S$ can therefore accumulate at a finite point of $\mathbb R^4.

The pullback pseudometric topology on $X$ is still non-$T_0$ whenever a nontrivial signature fiber exists: points in the same fiber have identical pseudometric balls and cannot be topologically separated. Discreteness belongs to $S$ and $Q$, not to the original domain under that pseudometric.

The result does **not** establish a natural topology on $X$, a positive-dimensional manifold, an intrinsic metric on elliptic curves, a canonical completion, or any physical/cosmological correspondence.

## 4. Reference

J. H. Silverman, *The Arithmetic of Elliptic Curves*, 2nd ed., Graduate Texts in Mathematics 106, Springer, Chapter IX, §6, Theorem 6.1 (Shafarevich's theorem). See also https://www.math.ens.psl.eu/~obenoist/refs/Silverman.pdf#page=307.
