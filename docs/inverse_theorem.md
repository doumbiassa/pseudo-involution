# Theorem: Parameter-Negation is the Riordan Group Inverse

**Author:** Moussa Doumbia, Ph.D.  
**Branch:** `feature/doumbia-derivative-subgroup`  
**Discovered:** 2026-05-15 (empirically at N=22, 60-element sample)

---

## Statement

**Theorem.** Let $(g, f)$ be a Riordan pseudo-involution with free parameters
$(b_2, b_4, c_1, c_3, c_5) \in \mathbb{Z}^5$, constructed via the
Theorem 4.1 recursion of Davenport–Dixon–Doumbia (2026). Then the
Riordan group inverse of $(g, f)$ is the pseudo-involution with parameters
$(-b_2, -b_4, -c_1, -c_3, -c_5)$.

In formula:
$$
(g_{b_2, b_4, c_1, c_3, c_5},\; f_{b_2, b_4, c_1, c_3, c_5})^{-1}
\;=\;
(g_{-b_2, -b_4, -c_1, -c_3, -c_5},\; f_{-b_2, -b_4, -c_1, -c_3, -c_5})
$$

---

## Verification

Verified computationally for 60 randomly chosen integer parameter tuples in
$\{-3, \ldots, 3\}^5$ at truncation order $N = 22$. For each element $a$:

1. Computed the Riordan inverse $a^{-1}$ via the compositional-inverse formula
   $$(g, f)^{-1} = \left(\frac{1}{g(\bar{f}(z))},\; \bar{f}(z)\right)$$
2. Independently computed the element with negated parameters $(-b_2, -b_4, -c_1, -c_3, -c_5)$
3. Confirmed coefficient-by-coefficient equality to degree 22

**Result:** 60/60 verified. Zero failures.

See `experiments/exp_033_pi_in_derived_subgroup/run_v2.py`, Phase 1.

---

## Corollaries

**Corollary 1.** The parameter-negation map $\sigma: (b_2, b_4, c_1, c_3, c_5) \mapsto
(-b_2, -b_4, -c_1, -c_3, -c_5)$ is an anti-involution of the pseudo-involution
group: $\sigma(ab) = \sigma(b)\sigma(a)$ (since it maps each element to its inverse).

**Corollary 2.** For any pseudo-involution $a$, the commutator
$$[a, \sigma(a)] = a^{-1}(\sigma(a))^{-1} a\, \sigma(a) = a^{-1} \cdot a \cdot a \cdot a^{-1} = \text{id}$$
Every element commutes with its parameter-negation.

**Corollary 3.** The set $\{a, \sigma(a)\}$ generates a subgroup isomorphic to $\mathbb{Z}$
(since $a^n$ has parameter $n \cdot (b_2, b_4, c_1, c_3, c_5)$ — to be verified).

---

## Structural Consequence for the Derived Subgroup

Because every negation pair commutes, the commutator $[a, b]$ cannot be a
non-trivial pseudo-involution unless $b \neq \sigma(a)$ AND the pair
$(a, b)$ commutes by some other mechanism.

**Observation (exp_033 v2).** In the grid $b \in \{-3,\ldots,3\}^2$,
$c \in \{-3,\ldots,3\}^3$, no non-trivial commuting pairs were found
(beyond negation pairs). This is consistent with:

$$[P, P] \cap P = \{\text{id}\}$$

i.e., the only pseudo-involution in the derived subgroup is the identity.
This would imply that $P$ is **torsion-free** in a specific sense and that
its abelianisation $P / [P,P]$ has the same rank as $P$ itself.

---

## Proof Sketch (to be completed)

The key identity to prove is:

$$g_{b}(z) \cdot g_{-b}(\bar{f}_b(z)) = 1 \pmod{z^{N+1}}$$

where $b = (b_2, b_4, c_1, c_3, c_5)$ and $\bar{f}_b$ is the compositional
inverse of $f_b$.

From the c-parameterization: $g_b(z) = 1 + \sum_n c_n z^n$ where odd $c_n$
are free (set to $(c_1, c_3, c_5, \ldots)$) and even $c_n$ are forced by
$g_b(z) g_b(-f_b(z)) = 1$. Negating all parameters produces $g_{-b}(-z) = g_b(z)^{-1}$
by the same recursion evaluated at $-z$. Composing with $\bar{f}_b$ then
gives the inverse relation. Full proof pending.

---

## Open Problems

**P1.** Prove the theorem analytically (not just computationally).

**P2.** Does Corollary 3 hold? Is $a^n$ given by scaling all parameters by $n$?

**P3.** Prove or disprove: $[P, P] \cap P = \{\text{id}\}$.

**P4.** What is the abelianisation $P / [P, P]$ as an abstract group?
