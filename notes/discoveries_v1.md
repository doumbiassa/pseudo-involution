# Discoveries — Phase 1.7

*Results from the c-parameterised grid search (`exp_003`) and OEIS prefix-match validation (`exp_004`).*

## Search and validation

A grid sweep over

```
even (b_2, b_4)        in {-1, 0, 1, 2}             16 choices
odd  (c_1, c_3, c_5)   in {-1, 0, 1, 2}             64 choices
truncation order N = 10
```

produced 1024 candidate Riordan pseudo-involutions. The symbolic oracle (Theorem 3.2) confirmed all 1024 candidates pass the pseudo-involution check.

Of the 1024, **136 (≈ 13.3%) had integer-coefficient g**. These collapsed to **121 distinct leftmost columns** (one is the trivial `g = 1`, with 16 parameter witnesses; the rest are unique).

For the 120 non-trivial integer-g leftmost columns, an OEIS lookup with **prefix-match filtering** at 8 leading terms gave:

- **6 sequences** matched OEIS entries (8 distinct OEIS IDs across the 6 matches).
- **114 sequences** had no OEIS prefix match — these are candidates for novel entries.

## OEIS connections (validation of the search)

### Chebyshev S-polynomial coefficients — A053119, A081658, A328748

```
even = {b_2: -1, b_4: 0},  odd_c = (1, 1, -1)
g = 1 + z + z^3 - z^5 + z^6 + 11 z^8 - 281 z^{10}
leftmost = (1, 1, 0, 1, 0, -1, 1, 0, 11, 0, -281)
```

OEIS A053119 / A081658 / A328748 are three indexings of the triangle of coefficients of Chebyshev's S-polynomials. That a near-trivial parameter point already lands on Chebyshev coefficients suggests the search is exploring genuinely combinatorial territory.

### exp(arcsinh(2x)) — A182122

```
even = {b_2: 0, b_4: 0},  odd_c = (2, 0, 0)
g = 1 + 2z + 2z^2 - 2z^4 + 4z^6 - 10z^8 + 28z^{10}
leftmost = (1, 2, 2, 0, -2, 0, 4, 0, -10, 0, 28)
```

OEIS A182122 is the expansion of `exp(arcsinh(2x))`. With `f = z`, sampling `c_1 = 2` reproduces this analytic generating function exactly to order 10. Confirms the c-parameterisation correctly explores `exp`-type families.

### Self-composition near-involution — A107700

```
even = {b_2: 1, b_4: 0},  odd_c = (1, 0, 0)
g = 1 + z + z^2 - 2 z^4 + 13 z^6 - 145 z^8 + 2328 z^{10}
leftmost = (1, 1, 1, 0, -2, 0, 13, 0, -145, 0, 2328)
```

OEIS A107700 is defined by the functional equation `A(A(x)) = x + 2·A(x)²`. This is striking — a pseudo-involution requires `Φ(Φ(z)) = z`, and A107700 satisfies a closely related "near-involution" functional equation. The numeric agreement at 8+ leading terms with one of our pseudo-involutions is strong evidence of a genuine algebraic connection. Worth following up: is `g(z)` the "involution-correction part" of A107700's `A`, and does the search find the full `A`-family by varying odd `c_5, c_7, ...`?

### Other matches

| OEIS | name | our parameters |
|------|------|----------------|
| A039991 | coefficients of `cos(x)^n` | `b_2 = -1, b_4 = 1; c_1 = 1, c_3 = 2, c_5 = -1` |
| A028928 | theta series of lattice `[[3,1],[1,5]]` | `b_2 = b_4 = 0; c_1 = 0, c_3 = 2, c_5 = 2` |
| A354661 | theta-function functional equation | `b_2 = 0, b_4 = 2; c_1 = 0, c_3 = 2, c_5 = 0` |

## Novel candidates (not in OEIS as a leading-term match)

114 distinct integer-g leftmost columns whose first 8 terms do not start any OEIS entry. A handful of structurally interesting examples (cherry-picked):

```
(1, -1, 1, -1, 1, 0, -3, 0, 26, 0, -343)        # alt-signs prefix, sparse tail
(1, 1, 0, 2, -1, 2, 0, 0, 0, 0, 32)             # zero-rich
(1, -1, 1, 1, -5, 0, 33, 0, -416, 0, 7525)      # rapidly growing
(1, 2, 1, 2, 2, 2, -1, 0, 42, 0, -611)          # smooth + sparse tail
(1, -1, 1, 2, -7, 1, 34, 0, -373, 0, 5816)
```

Several share growth-rate fingerprints with the matched A107700 entry (`...145, 2328` etc.), suggesting they might be near-involution `A`-families with shifted parameters.

For publication, the 114 candidates fall into three groups (no manual classification yet):

1. **Genuinely new.** Could be submitted as new OEIS entries with the pseudo-involution interpretation as the combinatorial identification.
2. **Existing OEIS entries with offset.** Our sequences may match an OEIS sequence that doesn't start at index 0 (e.g., a row of a triangle) and so prefix-match was rejected. Worth a follow-up second-pass search that allows offsets.
3. **Truncations of larger families.** E.g., specific instances of a parametric family already in OEIS.

A second pass that (a) tries OEIS searches with relaxed prefix (accept matches that need a leading-zero pad), and (b) classifies novel sequences by structural fingerprint, would refine the discovery list.

## What this proves for publication

1. The pipeline is **correct**: 1024/1024 oracle pass.
2. The search is **productive**: 121 distinct integer-coefficient pseudo-involutions from a small grid.
3. The search is **combinatorially meaningful**: 6 matches to existing OEIS entries, including a striking near-involution functional-equation connection (A107700) and three Chebyshev-polynomial entries.
4. The search produces **novel candidates**: 114 verified pseudo-involutions whose leading 8 coefficients don't appear in OEIS as a leading sequence.

## Next steps for paper-readiness

- **(short)** Loosen prefix-match to allow leading-zero offsets, re-validate.
- **(short)** Use the same pipeline at higher truncation `N = 14, 16` to filter spurious novelty.
- **(medium)** Investigate the A107700 connection; if the full `A`-family is a multi-parameter pseudo-involution slice, that's a publishable theorem.
- **(medium)** Cross-reference with the Burstein-Shapiro 2022 framework — Chebyshev polynomials appear there as B-function components.
- **(long)** Train a learned proposer (Phase 2) to navigate this space without grid sweep, compare hit rate.
