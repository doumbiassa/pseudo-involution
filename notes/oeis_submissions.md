# OEIS submission drafts — six candidate sequences from the family $\{g_S\}$

These are the six family members in Table 4.2 of
`manuscripts/appell_family_paper.tex` that do not yet have an OEIS
A-number. Each is the leftmost column of a Riordan pseudo-involution
$(g_S, z)$ in the Appell subgroup.

**Note on $g_{\{3,5\}}$.** An earlier draft mis-identified $g_{\{3,5\}}$
with OEIS A028928 (theta series of Gram matrix $[3,1;1,5]$). The two
sequences agree through $n = 7$ but diverge at $n = 8$ — A028928 is a
theta series (non-negative throughout), while $g_{\{3,5\}}$ has
negative coefficients starting at $n = 12$. They are different
sequences; $g_{\{3,5\}}$ is therefore a genuine novel candidate.

**Honesty notes before submitting.** $g_{\{3\}}$ and $g_{\{5\}}$ are
the substitutions $g_{\{1\}}(z^3)$ and $g_{\{1\}}(z^5)$ of A182122.
OEIS may classify them as related-by-dilation rather than independent
entries. Submit anyway; let the editor decide. The genuinely
mixed-subset sequences are $\{1,3\}$, $\{1,5\}$, $\{3,5\}$, and
$\{1,3,5\}$.

Submit at <https://oeis.org/Submit.html> while logged in.

---

## Sequence 1 — $g_{\{3\}}(z) = 2z^3 + \sqrt{1 + 4z^6}$

**Name.** Expansion of g.f. $g(z) = 2z^3 + \sqrt{1 + 4z^6}$;
leftmost column of an integer-coefficient Riordan pseudo-involution
$(g, z)$ in the Appell subgroup.

**Data.** `1, 0, 0, 2, 0, 0, 2, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0, -10, 0, 0, 0, 0, 0, 28`

**Offset.** 0

**Comments.**
- Member $S = \{3\}$ of the infinite family
  $g_S = 2\sum_{k\in S} z^k + \sqrt{1 + 4(\sum_{k\in S} z^k)^2}$
  for finite $S \subset \{1,3,5,\dots\}$.
- $a(6n) = (-1)^{n-1} 2 C_{n-1}$ for $n \geq 1$, where $C_m$ is the
  $m$th Catalan number (A000108). All other terms vanish except
  $a(0) = 1$ and $a(3) = 2$.
- Substitution variant: $g_{\{3\}}(z) = g_{\{1\}}(z^3)$, where
  $g_{\{1\}}$ is A182122.

**Formula.**
- G.f.: $g(z) = 2z^3 + \sqrt{1+4z^6}$.
- $a(3) = 2$; $a(6n) = (-1)^{n-1} \cdot 2 \binom{2n-2}{n-1}/n$ for
  $n \geq 1$; $a(n) = 0$ otherwise.

**Crossrefs.** A000108 (Catalan), A182122 ($g_{\{1\}}$), A028928
($g_{\{3,5\}}$).

---

## Sequence 2 — $g_{\{5\}}(z) = 2z^5 + \sqrt{1 + 4z^{10}}$

**Name.** Expansion of g.f. $g(z) = 2z^5 + \sqrt{1 + 4z^{10}}$;
leftmost column of an integer-coefficient Riordan pseudo-involution
in the Appell subgroup.

**Data.** `1, 0, 0, 0, 0, 2, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4`

**Offset.** 0

**Comments.**
- Member $S = \{5\}$ of the family
  $g_S = 2\sum z^k + \sqrt{1 + 4(\sum z^k)^2}$.
- $a(10n) = (-1)^{n-1} 2 C_{n-1}$ for $n \geq 1$; $a(5) = 2$;
  all other terms zero except $a(0) = 1$.
- $g_{\{5\}}(z) = g_{\{1\}}(z^5)$ (A182122).

**Formula.** $g(z) = 2z^5 + \sqrt{1+4z^{10}}$.

**Crossrefs.** A000108, A182122, A028928.

---

## Sequence 3 — $g_{\{1,3\}}(z) = 2z + 2z^3 + \sqrt{1 + 4(z + z^3)^2}$

**Name.** Expansion of g.f. $g(z) = 2(z + z^3) + \sqrt{1 + 4(z+z^3)^2}$;
leftmost column of an integer-coefficient Riordan pseudo-involution
in the Appell subgroup.

**Data.** `1, 2, 2, 2, 2, 0, -2, 0, 2, 0, 0, 0, -6, 0, 16, 0, -22, 0, 0, 0, 88, 0, -252, 0, 354, 0, 68, 0, -1784, 0, 4996`

**Offset.** 0

**Comments.**
- Member $S = \{1,3\}$ of the family $g_S = P_S + \sqrt{1+P_S^2}$
  with $P_S = 2\sum_{k\in S} z^k$.
- Pseudo-involution: $g(z)\,g(-z) = 1$ as formal power series.
- The odd part of $a$ recovers $P_S = 2z + 2z^3$:
  $a(1) = a(3) = 2$, $a(2k+1) = 0$ for $k \geq 2$.

**Formula.** $g(z) = 2(z+z^3) + \sqrt{1 + 4(z+z^3)^2}$.

**Crossrefs.** A000108, A182122, A028928.

---

## Sequence 4 — $g_{\{1,5\}}(z) = 2z + 2z^5 + \sqrt{1 + 4(z + z^5)^2}$

**Name.** Expansion of g.f. $g(z) = 2(z + z^5) + \sqrt{1 + 4(z+z^5)^2}$;
leftmost column of an integer-coefficient Riordan pseudo-involution
in the Appell subgroup.

**Data.** `1, 2, 2, 0, -2, 2, 8, 0, -18, 0, 54, 0, -176, 0, 604, 0, -2154, 0, 7896, 0, -29558, 0, 112516, 0, -434192, 0, 1694628, 0, -6677708, 0, 26530340`

**Offset.** 0

**Comments.**
- Member $S = \{1,5\}$ of the family $g_S = P_S + \sqrt{1+P_S^2}$
  with $P_S = 2\sum_{k\in S} z^k$.
- The cross terms between $z$ and $z^5$ inside the square root
  generate the rapidly growing magnitudes for $n \geq 8$ — the
  "interaction" terms are visible from $a(8) = -18$ onward.

**Formula.** $g(z) = 2(z+z^5) + \sqrt{1+4(z+z^5)^2}$.

**Crossrefs.** A000108, A182122.

---

## Sequence 5 — $g_{\{3,5\}}(z) = 2z^3 + 2z^5 + \sqrt{1 + 4(z^3 + z^5)^2}$

**Name.** Expansion of g.f. $g(z) = 2(z^3 + z^5) +
\sqrt{1 + 4(z^3 + z^5)^2}$; leftmost column of an
integer-coefficient Riordan pseudo-involution in the Appell subgroup.

**Data.** `1, 0, 0, 2, 0, 2, 2, 0, 4, 0, 2, 0, -2, 0, -8, 0, -12, 0, -4, 0, 22, 0, 60, 0, 70, 0, -20, 0, -256, 0, -528`

**Offset.** 0

**Comments.**
- Member $S = \{3,5\}$ of the family $g_S = P_S + \sqrt{1+P_S^2}$
  with $P_S = 2\sum_{k\in S} z^k$.
- Agrees through $n = 7$ with the theta series A028928 (Gram matrix
  $[3,1;1,5]$) but is a different sequence: the two diverge at
  $n = 8$ (A028928 has $0$, this sequence has $4$), and this
  sequence has negative coefficients starting at $n = 12$, whereas
  theta series are non-negative throughout.
- All terms at even positions vanish; at $n = 6m+3$, $6m+5$, etc.,
  the coefficient structure is governed by the Catalan-coefficient
  expansion of $\sqrt{1 + 4(z^3 + z^5)^2}$.

**Formula.** $g(z) = 2(z^3 + z^5) + \sqrt{1 + 4(z^3 + z^5)^2}$.

**Crossrefs.** A000108, A028928 (theta series; coincides with this
sequence through $n=7$ only), A182122.

---

## Sequence 6 — $g_{\{1,3,5\}}(z) = 2(z + z^3 + z^5) + \sqrt{1 + 4(z + z^3 + z^5)^2}$

**Name.** Expansion of g.f. $g(z) = 2(z + z^3 + z^5) +
\sqrt{1 + 4(z + z^3 + z^5)^2}$; leftmost column of an
integer-coefficient Riordan pseudo-involution in the Appell subgroup.

**Data.** `1, 2, 2, 2, 2, 2, 2, 0, -2, 0, 2, 0, -2, 0, 4, 0, -10, 0, 20, 0, -34, 0, 60, 0, -122, 0, 260, 0, -532, 0, 1056`

**Offset.** 0

**Comments.**
- Member $S = \{1,3,5\}$ of the family — the full three-element
  subset that contains all of $\{1\}, \{3\}, \{5\}$ as singletons
  inside its parameter set.
- Pseudo-involution: $g(z) g(-z) = 1$.

**Formula.** $g(z) = 2(z+z^3+z^5) + \sqrt{1+4(z+z^3+z^5)^2}$.

**Crossrefs.** A000108, A182122, A028928.

---

## Extending the data

To compute more terms of any sequence, use the supplementary code
at <https://github.com/drdixon24/pseudo-involution-discovery>:

```python
import sympy as sp
z = sp.symbols('z')
N = 50  # truncation order
P = 2*z + 2*z**3   # example: S = {1, 3}
g = sp.series(P + sp.sqrt(1 + P**2), z, 0, N).removeO()
coeffs = [g.coeff(z, n) for n in range(N)]
print(coeffs)
```
