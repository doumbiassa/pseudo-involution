# Phase 1 auto-generated theorems: parametric pseudo-involution families

Each entry below is a candidate theorem of the form *for every value of the indeterminate `a`, the Riordan array `(g(a, z), f(a, z))` defined by the truncated power series below is a pseudo-involution* mod z^{order}.

**Construction.** Fix four of the five parameters (b_2, b_4, c_1, c_3, c_5). Replace the fifth with a fresh indeterminate `a`. Run the Theorem 4.1 recursion to obtain Phi(z) = -z + b_2 z^2 + ..., then f(z) = Phi(-z), then g(z) by the c-parameterisation of the multi-parameter family (Proposition 4.3). The resulting f(a, z) and g(a, z) are polynomials in `a` with coefficients in Q[z].

**Verification.** Each candidate is checked by (i) substituting the integer `a`-values of the original cluster witnesses into g(a, z) and confirming the column matches the recorded leftmost column coefficient-by-coefficient; (ii) symbolically evaluating the two defining identities Phi(Phi(z)) - z and g(z) g(-f(z)) - 1 with `a` left free, requiring each coefficient up to z^{order} to simplify to identically zero in Q[a].

These are **truncated** identities: the certificate covers coefficients of z up to the chosen order. Lifting to all orders is the job of the Phase 3 prover.

## Summary

- Clusters detected: 25
- Families verified at order 10: 25
- Wall-clock: 488.48s

**By varying axis:** b_2: 12, b_4: 8, c_1: 1, c_3: 4

**OEIS sequences rediscovered across families:** [A028928](https://oeis.org/A028928), [A182122](https://oeis.org/A182122), [A354661](https://oeis.org/A354661)

## Verified parametric families

### PF000_b_2__b_4=2_c_1=0_c_3=2_c_5=0

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 2`, `c_1 = 0`, `c_3 = 2`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**OEIS sequences appearing in this family:** [A354661](https://oeis.org/A354661)

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 + 2*z^4 + (-2*a**4 + 6*a)*z^5 + (13*a**6 - 36*a**3 + 8)*z^7 + (-145*a**8 + 442*a**5 - 200*a**2)*z^9
```

```
g(a, z) = 1 + 2*z^3 + 3*a*z^4 + (8 - 8*a**3)*z^6 + (117*a**5/2 - 195*a**2/2)*z^8 + (-696*a**7 + 1521*a**4 - 330*a)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF001_b_2__b_4=-1_c_1=0_c_3=2_c_5=2

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = -1`, `c_1 = 0`, `c_3 = 2`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 - z^4 + (-2*a**4 - 3*a)*z^5 + (13*a**6 + 18*a**3 + 2)*z^7 + (-145*a**8 - 221*a**5 - 50*a**2)*z^9
```

```
g(a, z) = 1 + 2*z^3 + 3*a*z^4 + 2*z^5 + (-8*a**3 + 5*a - 1)*z^6 + (117*a**5/2 - 45*a**3/2 + 24*a**2 - 1)*z^8 + (-696*a**7 + 221*a**5 - 468*a**4 + 43*a**2 - 33*a + 2)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF002_b_2__b_4=0_c_1=0_c_3=2_c_5=0

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 0`, `c_1 = 0`, `c_3 = 2`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 - 2*a**4*z^5 + 13*a**6*z^7 - 145*a**8*z^9
```

```
g(a, z) = 1 + 2*z^3 + 3*a*z^4 + (2 - 8*a**3)*z^6 + (117*a**5/2 - 33*a**2/2)*z^8 + (-696*a**7 + 195*a**4 - 12*a)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF003_b_2__b_4=1_c_1=0_c_3=2_c_5=2

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 1`, `c_1 = 0`, `c_3 = 2`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 + z^4 + (-2*a**4 + 3*a)*z^5 + (13*a**6 - 18*a**3 + 2)*z^7 + (-145*a**8 + 221*a**5 - 50*a**2)*z^9
```

```
g(a, z) = 1 + 2*z^3 + 3*a*z^4 + 2*z^5 + (-8*a**3 + 5*a + 5)*z^6 + (117*a**5/2 - 45*a**3/2 - 57*a**2 + 9)*z^8 + (-696*a**7 + 221*a**5 + 858*a**4 - 157*a**2 - 111*a + 2)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF004_b_4__b_2=0_c_1=0_c_3=2_c_5=2

**Varying parameter:** `b_4 = a`

**Fixed parameters:** `b_2 = 0`, `c_1 = 0`, `c_3 = 2`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**OEIS sequences appearing in this family:** [A028928](https://oeis.org/A028928)

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^4 + 2*a**2*z^7
```

```
g(a, z) = 1 + 2*z^3 + 2*z^5 + (3*a + 2)*z^6 + (5*a + 4)*z^8 + 2*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF005_b_4__b_2=0_c_1=0_c_3=2_c_5=0

**Varying parameter:** `b_4 = a`

**Fixed parameters:** `b_2 = 0`, `c_1 = 0`, `c_3 = 2`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**OEIS sequences appearing in this family:** [A354661](https://oeis.org/A354661)

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^4 + 2*a**2*z^7
```

```
g(a, z) = 1 + 2*z^3 + (3*a + 2)*z^6
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF006_b_4__b_2=-1_c_1=2_c_3=0_c_5=2

**Varying parameter:** `b_4 = a`

**Fixed parameters:** `b_2 = -1`, `c_1 = 2`, `c_3 = 0`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z - z^2 + z^3 + a*z^4 + (-3*a - 2)*z^5 + (2*a**2 + 18*a + 13)*z^7 + (-50*a**2 - 221*a - 145)*z^9
```

```
g(a, z) = 1 + 2*z + z^2 + (a + 1)*z^4 + 2*z^5 + (-6*a - 6)*z^6 + (10*a**2 + 73*a + 54)*z^8 + (-7*a**3 - 319*a**2 - 1215*a - 777)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF007_b_4__b_2=0_c_1=0_c_3=0_c_5=2

**Varying parameter:** `b_4 = a`

**Fixed parameters:** `b_2 = 0`, `c_1 = 0`, `c_3 = 0`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^4 + 2*a**2*z^7
```

```
g(a, z) = 1 + 2*z^5 + 5*a*z^8 + 2*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF008_b_4__b_2=1_c_1=2_c_3=0_c_5=0

**Varying parameter:** `b_4 = a`

**Fixed parameters:** `b_2 = 1`, `c_1 = 2`, `c_3 = 0`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + z^2 + z^3 + a*z^4 + (3*a - 2)*z^5 + (2*a**2 - 18*a + 13)*z^7 + (-50*a**2 + 221*a - 145)*z^9
```

```
g(a, z) = 1 + 2*z + 3*z^2 + (a - 10)*z^4 + (91 - 20*a)*z^6 + (-19*a**2 + 438*a - 1305)*z^8 + (-7*a**3 + 1053*a**2 - 11279*a + 25608)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF009_b_4__b_2=2_c_1=0_c_3=0_c_5=2

**Varying parameter:** `b_4 = a`

**Fixed parameters:** `b_2 = 2`, `c_1 = 0`, `c_3 = 0`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + 2*z^2 + 4*z^3 + a*z^4 + (6*a - 32)*z^5 + (2*a**2 - 144*a + 832)*z^7 + (-200*a**2 + 7072*a - 37120)*z^9
```

```
g(a, z) = 1 + 2*z^5 + 10*z^6 + (5*a - 180)*z^8 + (7074 - 400*a)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF010_b_4__b_2=2_c_1=0_c_3=2_c_5=0

**Varying parameter:** `b_4 = a`

**Fixed parameters:** `b_2 = 2`, `c_1 = 0`, `c_3 = 2`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + 2*z^2 + 4*z^3 + a*z^4 + (6*a - 32)*z^5 + (2*a**2 - 144*a + 832)*z^7 + (-200*a**2 + 7072*a - 37120)*z^9
```

```
g(a, z) = 1 + 2*z^3 + 6*z^4 + (3*a - 62)*z^6 + (1806 - 162*a)*z^8 + (-120*a**2 + 10530*a - 85992)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF011_b_4__b_2=2_c_1=0_c_3=2_c_5=2

**Varying parameter:** `b_4 = a`

**Fixed parameters:** `b_2 = 2`, `c_1 = 0`, `c_3 = 2`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + 2*z^2 + 4*z^3 + a*z^4 + (6*a - 32)*z^5 + (2*a**2 - 144*a + 832)*z^7 + (-200*a**2 + 7072*a - 37120)*z^9
```

```
g(a, z) = 1 + 2*z^3 + 6*z^4 + 2*z^5 + (3*a - 52)*z^6 + (1630 - 157*a)*z^8 + (-120*a**2 + 10130*a - 79146)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF012_c_3__b_2=0_b_4=-1_c_1=0_c_5=2

**Varying parameter:** `c_3 = a`

**Fixed parameters:** `b_2 = 0`, `b_4 = -1`, `c_1 = 0`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z - z^4 + 2*z^7
```

```
g(a, z) = 1 + a*z^3 + 2*z^5 + (a**2/2 - 3*a/2)*z^6 + (2*a - 5)*z^8 + 2*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF013_c_3__b_2=0_b_4=1_c_1=0_c_5=2

**Varying parameter:** `c_3 = a`

**Fixed parameters:** `b_2 = 0`, `b_4 = 1`, `c_1 = 0`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + z^4 + 2*z^7
```

```
g(a, z) = 1 + a*z^3 + 2*z^5 + (a**2/2 + 3*a/2)*z^6 + (2*a + 5)*z^8 + 2*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF014_b_2__b_4=0_c_1=2_c_3=0_c_5=0

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 0`, `c_1 = 2`, `c_3 = 0`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** 0, 1, 2

**OEIS sequences appearing in this family:** [A182122](https://oeis.org/A182122)

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 - 2*a**4*z^5 + 13*a**6*z^7 - 145*a**8*z^9
```

```
g(a, z) = 1 + 2*z + (a + 2)*z^2 + (-3*a**3/2 - 5*a**2/2 - 4*a - 2)*z^4 + (9*a**5 + 14*a**4 + 23*a**3 + 25*a**2 + 16*a + 4)*z^6 + (-389*a**7/4 - 1161*a**6/8 - 471*a**5/2 - 2385*a**4/8 - 280*a**3 - 175*a**2 - 64*a - 10)*z^8 + (1540*a**9 + 2233*a**8 + 7107*a**7/2 + 19167*a**6/4 + 5233*a**5 + 17323*a**4/4 + 2592*a**3 + 1050*a**2 + 256*a + 28)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF015_b_2__b_4=0_c_1=2_c_3=0_c_5=2

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 0`, `c_1 = 2`, `c_3 = 0`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 - 2*a**4*z^5 + 13*a**6*z^7 - 145*a**8*z^9
```

```
g(a, z) = 1 + 2*z + (a + 2)*z^2 + (-3*a**3/2 - 5*a**2/2 - 4*a - 2)*z^4 + 2*z^5 + (9*a**5 + 14*a**4 + 23*a**3 + 25*a**2 + 21*a + 8)*z^6 + (-389*a**7/4 - 1161*a**6/8 - 471*a**5/2 - 2385*a**4/8 - 605*a**3/2 - 212*a**2 - 92*a - 18)*z^8 + (1540*a**9 + 2233*a**8 + 7107*a**7/2 + 19167*a**6/4 + 5454*a**5 + 19243*a**4/4 + 3141*a**3 + 1422*a**2 + 400*a + 54)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF016_b_2__b_4=0_c_1=2_c_3=2_c_5=2

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 0`, `c_1 = 2`, `c_3 = 2`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 - 2*a**4*z^5 + 13*a**6*z^7 - 145*a**8*z^9
```

```
g(a, z) = 1 + 2*z + (a + 2)*z^2 + 2*z^3 + (-3*a**3/2 - 5*a**2/2 - a + 2)*z^4 + 2*z^5 + (9*a**5 + 14*a**4 + 15*a**3 + 8*a**2 + a + 2)*z^6 + (-389*a**7/4 - 1161*a**6/8 - 177*a**5 - 1233*a**4/8 - 155*a**3/2 - 33*a**2/2 - 8*a - 2)*z^8 + (1540*a**9 + 2233*a**8 + 5715*a**7/2 + 11729*a**6/4 + 2135*a**5 + 3949*a**4/4 + 298*a**3 + 93*a**2 + 28*a + 2)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF017_b_2__b_4=2_c_1=2_c_3=0_c_5=2

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 2`, `c_1 = 2`, `c_3 = 0`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 + 2*z^4 + (-2*a**4 + 6*a)*z^5 + (13*a**6 - 36*a**3 + 8)*z^7 + (-145*a**8 + 442*a**5 - 200*a**2)*z^9
```

```
g(a, z) = 1 + 2*z + (a + 2)*z^2 + (-3*a**3/2 - 5*a**2/2 - 4*a)*z^4 + 2*z^5 + (9*a**5 + 14*a**4 + 23*a**3 + 7*a**2 + 7*a)*z^6 + (-389*a**7/4 - 1161*a**6/8 - 471*a**5/2 - 433*a**4/8 - 113*a**3/2 + 18*a**2 - 26*a + 6)*z^8 + (1540*a**9 + 2233*a**8 + 7107*a**7/2 + 1215*a**6/4 + 471*a**5 - 2437*a**4/4 + 906*a**3 + 126*a**2 + 84*a - 38)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF018_b_2__b_4=2_c_1=2_c_3=2_c_5=2

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 2`, `c_1 = 2`, `c_3 = 2`, `c_5 = 2`

**Independently-verified witnesses (integer `a`-values):** -1, 0, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 + 2*z^4 + (-2*a**4 + 6*a)*z^5 + (13*a**6 - 36*a**3 + 8)*z^7 + (-145*a**8 + 442*a**5 - 200*a**2)*z^9
```

```
g(a, z) = 1 + 2*z + (a + 2)*z^2 + 2*z^3 + (-3*a**3/2 - 5*a**2/2 - a + 4)*z^4 + 2*z^5 + (9*a**5 + 14*a**4 + 15*a**3 - 10*a**2 - 13*a)*z^6 + (-389*a**7/4 - 1161*a**6/8 - 177*a**5 + 719*a**4/8 + 337*a**3/2 + 265*a**2/2 - 26*a - 18)*z^8 + (1540*a**9 + 2233*a**8 + 5715*a**7/2 - 6223*a**6/4 - 2848*a**5 - 12427*a**4/4 + 119*a**3 + 743*a**2 + 386*a - 22)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF019_b_2__b_4=0_c_1=2_c_3=2_c_5=0

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 0`, `c_1 = 2`, `c_3 = 2`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 - 2*a**4*z^5 + 13*a**6*z^7 - 145*a**8*z^9
```

```
g(a, z) = 1 + 2*z + (a + 2)*z^2 + 2*z^3 + (-3*a**3/2 - 5*a**2/2 - a + 2)*z^4 + (9*a**5 + 14*a**4 + 15*a**3 + 8*a**2 - 4*a - 2)*z^6 + (-389*a**7/4 - 1161*a**6/8 - 177*a**5 - 1233*a**4/8 - 55*a**3 + 41*a**2/2 + 20*a + 2)*z^8 + (1540*a**9 + 2233*a**8 + 5715*a**7/2 + 11729*a**6/4 + 1914*a**5 + 2029*a**4/4 - 251*a**3 - 222*a**2 - 44*a)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF020_b_2__b_4=2_c_1=2_c_3=0_c_5=0

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 2`, `c_1 = 2`, `c_3 = 0`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 + 2*z^4 + (-2*a**4 + 6*a)*z^5 + (13*a**6 - 36*a**3 + 8)*z^7 + (-145*a**8 + 442*a**5 - 200*a**2)*z^9
```

```
g(a, z) = 1 + 2*z + (a + 2)*z^2 + (-3*a**3/2 - 5*a**2/2 - 4*a)*z^4 + (9*a**5 + 14*a**4 + 23*a**3 + 7*a**2 + 2*a - 4)*z^6 + (-389*a**7/4 - 1161*a**6/8 - 471*a**5/2 - 433*a**4/8 - 34*a**3 + 55*a**2 + 2*a + 4)*z^8 + (1540*a**9 + 2233*a**8 + 7107*a**7/2 + 1215*a**6/4 + 250*a**5 - 4357*a**4/4 + 357*a**3 - 46*a**2 + 112*a - 8)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF021_b_2__b_4=2_c_1=2_c_3=2_c_5=0

**Varying parameter:** `b_2 = a`

**Fixed parameters:** `b_4 = 2`, `c_1 = 2`, `c_3 = 2`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + a*z^2 + a**2*z^3 + 2*z^4 + (-2*a**4 + 6*a)*z^5 + (13*a**6 - 36*a**3 + 8)*z^7 + (-145*a**8 + 442*a**5 - 200*a**2)*z^9
```

```
g(a, z) = 1 + 2*z + (a + 2)*z^2 + 2*z^3 + (-3*a**3/2 - 5*a**2/2 - a + 4)*z^4 + (9*a**5 + 14*a**4 + 15*a**3 - 10*a**2 - 18*a - 4)*z^6 + (-389*a**7/4 - 1161*a**6/8 - 177*a**5 + 719*a**4/8 + 191*a**3 + 339*a**2/2 + 2*a - 24)*z^8 + (1540*a**9 + 2233*a**8 + 5715*a**7/2 - 6223*a**6/4 - 3069*a**5 - 14347*a**4/4 - 430*a**3 + 628*a**2 + 486*a + 32)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF022_c_1__b_2=1_b_4=2_c_3=2_c_5=0

**Varying parameter:** `c_1 = a`

**Fixed parameters:** `b_2 = 1`, `b_4 = 2`, `c_3 = 2`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** 0, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + z^2 + z^3 + 2*z^4 + 4*z^5 - 15*z^7 + 97*z^9
```

```
g(a, z) = 1 + a*z + (a**2/2 + a/2)*z^2 + 2*z^3 + (-a**4/8 - a**3/2 - 5*a**2/8 + 9*a/4 + 3)*z^4 + (a**6/16 + a**5/2 + 25*a**4/16 + 7*a**3/8 - 5*a**2 - 13*a)*z^6 + (-5*a**8/128 - a**7/2 - 175*a**6/64 - 7*a**5 - 497*a**4/128 + 413*a**3/16 + 2047*a**2/32 + 483*a/8 - 39)*z^8 + (7*a**10/256 + a**9/2 + 525*a**8/128 + 149*a**7/8 + 11739*a**6/256 + 1007*a**5/32 - 9661*a**4/64 - 3929*a**3/8 - 2265*a**2/4 - 821*a/4 + 495)*z^10
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF023_c_3__b_2=0_b_4=-1_c_1=0_c_5=0

**Varying parameter:** `c_3 = a`

**Fixed parameters:** `b_2 = 0`, `b_4 = -1`, `c_1 = 0`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** -1, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z - z^4 + 2*z^7
```

```
g(a, z) = 1 + a*z^3 + (a**2/2 - 3*a/2)*z^6
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

### PF024_c_3__b_2=0_b_4=1_c_1=0_c_5=0

**Varying parameter:** `c_3 = a`

**Fixed parameters:** `b_2 = 0`, `b_4 = 1`, `c_1 = 0`, `c_5 = 0`

**Independently-verified witnesses (integer `a`-values):** -1, 1, 2

**Symbolic family (mod z^{N+1} with N = 10):**

```
f(a, z) = z + z^4 + 2*z^7
```

```
g(a, z) = 1 + a*z^3 + (a**2/2 + 3*a/2)*z^6
```

**Verification status:** witness reproduction = True; Phi involutory = True; g(z) g(-f(z)) = 1 ... = True (mod z^11).

## Next phases

- **Phase 2** will attempt to recognise each leftmost-column polynomial coefficient as a rational, algebraic, or hypergeometric function of `a` (closed-form recognition).
- **Phase 3** will attempt to lift each truncated identity to an all-order theorem by combining the symbolic family with a generating-function characterisation of the recursion.
- **Phase 4** will compile verified theorems into proper LaTeX theorem environments for `manuscripts/auto_theorems.tex`.
