# Closed forms for discovered pseudo-involutions

This document combines closed-form generating functions extracted
from OEIS for the matched discoveries, and sympy-guessed rational
closed forms for the novel discoveries. The Riordan calculator at
[riordancalculator.com](https://riordancalculator.com) can be used
to verify any proposed (g, f) pair by computing the resulting
Riordan array's leftmost column.

## Coverage

- Total unique discoveries: 357
- With OEIS-blessed closed form: 9
- With sympy rational fit:        2
- Total with some closed form:    10

Novel discoveries without a rational fit may still have algebraic
or transcendental closed forms (e.g., involving $\sqrt{1-4z}$ or
$\exp$), which sympy's simple guess cannot recover. Manual
inspection or specialised software (gfun in Maple) may help.

## Group A — OEIS-blessed closed forms

### A028928: Theta series of quadratic form (or lattice) with Gram matrix [ 3, 1; 1, 5 ].

Witness parameters: `{'b_2': 0, 'b_4': 0, 'c_1': 0, 'c_3': 2, 'c_5': 2}`

Leading coefficients: `[1, 0, 0, 2, 0, 2, 2, 0, 4, 0, 2]`

**OEIS-listed generating functions:**

- `Expansion of phi(q^3) * phi(q^42) + 2*q^5 * chi(q) * psi(-q^3) * chi(q^14) * psi(-q^42) = phi(q^6) * phi(q^21) + 2*q^3 * chi(q^2) * psi(-q^6) * chi(q^7) * psi(-q^21) = phi(q^2) * phi(q^7) - 2*q^2 * phi(-q^4) * psi(q^7) * chi(-q) / chi(-q^28) in powers of q where phi(), psi(), chi() are Ramanujan theta functions`
- `Expansion of - phi(q) * phi(q^14) + 2 * chi(q) * f(-q^7) * f(-q^8) * chi(q^14) in powers of q where phi(), chi(), f() are Ramanujan theta functions`
- `G.f.: Sum_{n, m in Z} z^(3*n*n + 2*n*m + 5*m*m)`

### A039991: Triangle of coefficients of cos(x)^n in polynomial for cos(nx).

Witness parameters: `{'b_2': -1, 'b_4': 1, 'c_1': 1, 'c_3': 2, 'c_5': -1}`

Leading coefficients: `[1, 1, 0, 2, 0, -1, 4, 0, 15, 0, -594]`

**OEIS-listed generating functions:**

- `G.f. for m-th column: 0 if m odd, (1-z)/(1-2*z) if m=0, else ((-1)^(m/2))*(z^m)*(1-z)/(1-2*z)^(m/2+1). For g.f. for row polynomials and row sums, see A053120`
- `G.f. row polynomials: (1-z)/(1 - 2*z + (z*z)^2)`

### A053119: Triangle of coefficients of Chebyshev's S(n,x) polynomials (exponents in decreasing order).

Witness parameters: `{'b_2': -1, 'b_4': 0, 'c_1': 1, 'c_3': 1, 'c_5': -1}`

Leading coefficients: `[1, 1, 0, 1, 0, -1, 1, 0, 11, 0, -281]`

**OEIS-listed generating functions:**

- `G.f. for row polynomials S(n,z) (signed triangle): 1/(1-z*z+z^2)`
- `Unsigned triangle |a(n,m)| has Fibonacci polynomials F(n+1,z) as row polynomials with G.f. 1/(1-z*z-z^2)`
- `G.f. for m-th column (signed triangle): (-1)^(3*m/2)*z^m/(1-z)^(m/2+1) if m >= 0 is even else 0`

### A107700: G.f. A(x) satisfies: A(A(x)) = x + 2*A(x)^2.

Witness parameters: `{'b_2': 1, 'b_4': 0, 'c_1': 1, 'c_3': 0, 'c_5': 0}`

Leading coefficients: `[1, 1, 1, 0, -2, 0, 13, 0, -145, 0, 2328]`

**OEIS-listed generating functions:**

- `G.f. A(z) satisfies: A(A(z)) = z + 2*A(z)^2`
- `G.f. satisfies: A(-A(-z)) = z`
- `G.f. satisfies: A( A(z) - 2*z^2 ) = z`

### A182122: Expansion of exp( arcsinh( 2*x ) ).

Witness parameters: `{'b_2': 0, 'b_4': 0, 'c_1': 2, 'c_3': 0, 'c_5': 0}`

Leading coefficients: `[1, 2, 2, 0, -2, 0, 4, 0, -10, 0, 28]`

**OEIS-listed generating functions:**

- `Expansion of exp( arcsinh( 2*z ) )`
- `G.f.: 2*z + sqrt( 1 + 4*z^2 ) = 1 / (1 - 2*z / (1 + z / (1 - z / (1 + z / ... ))))`
- `The g.f. A(z) satisfies: A(z) = sqrt(1 + 4*z * A(z))`
- `G.f. A(z) satisfies A(z) = 1/A(-z)`

### A265832: Expansion of Product_{k>=1} 1/(1 - (5*k-2)*x^(5*k-2)).

Witness parameters: `None`

Leading coefficients: `[1, 0, 0, 3, 0, 0, 9, 0, 0]`

**OEIS-listed generating functions:**

- `Expansion of Product_{k>=1} 1/(1 - (5*k-2)*z^(5*k-2))`

### A354661: G.f. A(x) satisfies: 1 = Sum_{n=-oo..oo}  (-x)^(n*(n+1)/2) * A(x)^(n*(n-1)/2), with A(0) = 0.

Witness parameters: `{'b_2': 0, 'b_4': 2, 'c_1': 0, 'c_3': 2, 'c_5': 0}`

Leading coefficients: `[1, 0, 0, 2, 0, 0, 8, 0, 0, 0, 0]`

**OEIS-listed generating functions:**

- `G.f. A(z) satisfies: 1 = Sum_{n=-oo..oo}  (-z)^(n*(n+1)/2) * A(z)^(n*(n-1)/2), with A(0) = 0`
- `G.f. A(z) = Sum_{n>=1} a(n)*z^n satisfies:`

## Group B — sympy rational fits among novel discoveries

Sympy found rational generating functions for 1 of the novel discoveries:

| leading coeffs | parameters | rational g(z) |
|---|---|---|
| `[1, 0, 0, 0, 0, 0]...` | `?` | `1` |

## Group C — novel discoveries without sympy fit

347 novel discoveries did not yield a rational fit at
degree $\leq 3$. These are the candidates for combinatorial
identification --- their closed forms may be algebraic
(e.g.\ involving square roots, hypergeometric expressions) or
transcendental (involving $\exp$, $\log$). The full list is in
`data/discoveries/all_discoveries_with_gf.json`.

### How to verify a proposed closed form on the Riordan calculator

1. Open [riordancalculator.com](https://riordancalculator.com).
2. In the `g:` field, enter the proposed g(z) (e.g. `1/(1-z)`).
3. In the `f:` field, enter the corresponding f(z) (use the
   `params` recorded in the JSON to reconstruct).
4. Click *Compute*; compare the leftmost column with the
   `leftmost_g` recorded here.
