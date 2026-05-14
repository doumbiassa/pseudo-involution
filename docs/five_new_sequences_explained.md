# Five new number sequences from this project — explained from basic algebra

This is a plain-language walkthrough of the five new integer sequences
our pipeline discovered. If you can do high-school algebra (add,
multiply, take square roots, substitute numbers into formulas), you
have enough background to follow everything below. There are no
"power series" or "generating functions" prerequisites — those words
are explained as we go.

## 1. The basic idea: turning a formula into a list of numbers

Take a formula like

$$g(z) = \frac{1}{1 - z}.$$

If you do long division of $1$ by $1 - z$, you get an infinite list
of numbers running across the powers of $z$:

$$\frac{1}{1-z} = 1 + z + z^2 + z^3 + z^4 + \dotsb$$

The list of coefficients is $1, 1, 1, 1, 1, \ldots$ — every entry is
$1$. **That list of coefficients is what we mean by "the sequence
this formula represents."** Different formulas give different lists.

For example, $\sqrt{1 + z}$ expands as

$$\sqrt{1 + z} = 1 + \tfrac{1}{2}z - \tfrac{1}{8}z^2 + \tfrac{1}{16}z^3 - \dotsb$$

so its list is $1, \tfrac{1}{2}, -\tfrac{1}{8}, \tfrac{1}{16}, \ldots$
— still infinitely many entries, but not integers.

Our project hunts for formulas whose entry list is **all integers**.
That's the hard part: most "nice" formulas don't produce integer
lists.

## 2. The shape of every formula we found

Every one of our five new sequences comes from a formula of the same
shape:

$$g(z) = P(z) + \sqrt{1 + P(z)^2}$$

where $P(z)$ is a sum of odd-power terms with a factor of $2$ in
front. For example, in our shortest case, $P(z) = 2z$, and the
formula is

$$g(z) = 2z + \sqrt{1 + 4z^2}.$$

This particular formula is already in the OEIS database as sequence
A182122. The other four we'll see below are *new* — nobody has put
them in OEIS yet.

## 3. Why this formula always produces integers

Here is the calculation, done step by step.

We want to expand $g(z) = 2z + \sqrt{1 + 4z^2}$ as a list of
coefficients. The square root is the tricky part, so let's start
there. We need to expand $\sqrt{1 + 4z^2}$ using the **binomial
formula for half-power**:

$$\sqrt{1 + u} = 1 + \tfrac{1}{2}u - \tfrac{1}{8}u^2 + \tfrac{1}{16}u^3 - \tfrac{5}{128}u^4 + \dotsb$$

Substitute $u = 4z^2$:

$$\sqrt{1 + 4z^2} = 1 + \tfrac{1}{2}(4z^2) - \tfrac{1}{8}(4z^2)^2 + \tfrac{1}{16}(4z^2)^3 - \dotsb$$

The $\tfrac{1}{2}(4z^2)$ term is $2z^2$. The $-\tfrac{1}{8}(16z^4)$
term is $-2z^4$. The $\tfrac{1}{16}(64z^6)$ term is $4z^6$. The
next: $-\tfrac{5}{128}(256z^8) = -10z^8$. And so on.

Notice **every fraction cancels**. The $\tfrac{1}{2}$ kills the $4$
from $(4z^2)$. The $\tfrac{1}{8}$ kills the $16$ from $(4z^2)^2$. In
general, the binomial coefficient $\binom{1/2}{n}$ has $2^{2n-1}$ in
its denominator (after sign), and $(4z^2)^n$ has $4^n = 2^{2n}$ in
front. The result: an *integer* coefficient at every power of $z$.

So

$$\sqrt{1 + 4z^2} = 1 + 2z^2 - 2z^4 + 4z^6 - 10z^8 + 28z^{10} - \dotsb$$

Adding $2z$:

$$g(z) = 1 + 2z + 2z^2 + 0 \cdot z^3 - 2z^4 + 0 \cdot z^5 + 4z^6 + 0 \cdot z^7 - 10z^8 + \dotsb$$

So the list of coefficients starts

$$1, 2, 2, 0, -2, 0, 4, 0, -10, 0, 28, 0, -84, 0, \ldots$$

All integers. The pattern of zeros at odd indices comes from $4z^2$
inside the square root only producing even powers, plus the lone $2z$
contributing once at index 1.

**The exact same trick works whenever the polynomial $P(z)$ has only
odd-power terms with a factor of $2$**: the denominators in the
binomial expansion always cancel against the powers of $4$ that come
from squaring. That's why every formula in our family produces
integer coefficients.

## 4. Why it's called a "pseudo-involution"

A "Riordan pseudo-involution" is a pair of formulas $(g(z), f(z))$
that satisfies two equations:

**Equation 1.** $g(z) \cdot g(-f(z)) = 1$ — the product, when you
substitute $-f(z)$ for $z$ in one copy of $g$, equals $1$.

**Equation 2.** If you do the substitution $z \mapsto -z$ inside
$f$, you get a function called $\Phi(z) = f(-z)$. Applying $\Phi$
twice in a row gives back $z$ — that is, $\Phi(\Phi(z)) = z$.

For every sequence in our family, we pick $f(z) = z$ (the simplest
choice — literally just the variable). Then:

**Equation 2** becomes: $\Phi(z) = z(-z) = -z$, and applying it
twice gives $\Phi(\Phi(z)) = -(-z) = z$. ✓ Trivially true.

**Equation 1** becomes: $g(z) \cdot g(-z) = 1$. We need to check
this. Let's do it for $g(z) = 2z + \sqrt{1 + 4z^2}$:

- $g(z) = 2z + \sqrt{1 + 4z^2}$
- $g(-z) = -2z + \sqrt{1 + 4(-z)^2} = -2z + \sqrt{1 + 4z^2}$ (because squaring kills the sign)

Multiply them out using $(a + b)(-a + b) = b^2 - a^2$:

$$g(z) \cdot g(-z) = (\sqrt{1 + 4z^2})^2 - (2z)^2 = (1 + 4z^2) - 4z^2 = 1. ✓$$

That's the entire proof. **Two lines of high-school algebra**, and
we've established that every formula in our family is a Riordan
pseudo-involution.

## 5. The five new sequences

Each row below shows: the polynomial $P(z)$ we chose, the resulting
formula $g(z)$, the first fourteen terms of the integer list, and a
quick comment.

### Sequence 1 — $P(z) = 2z^3$

$$g(z) = 2z^3 + \sqrt{1 + 4z^6}$$

List: $1,\ 0,\ 0,\ 2,\ 0,\ 0,\ 2,\ 0,\ 0,\ 0,\ 0,\ 0,\ -2,\ 0$

Mostly zeros, with $2$'s at positions $3$ and $6$, then a $-2$ at
position $12$. Comes from squaring $4z^6$ inside the root.

### Sequence 2 — $P(z) = 2z^5$

$$g(z) = 2z^5 + \sqrt{1 + 4z^{10}}$$

List: $1,\ 0,\ 0,\ 0,\ 0,\ 2,\ 0,\ 0,\ 0,\ 0,\ 2,\ 0,\ 0,\ 0$

Like Sequence 1 but stretched: nonzero entries appear five positions
apart instead of three.

### Sequence 3 — $P(z) = 2z + 2z^3$

$$g(z) = 2z + 2z^3 + \sqrt{1 + 4(z + z^3)^2}$$

List: $1,\ 2,\ 2,\ 2,\ 2,\ 0,\ -2,\ 0,\ 2,\ 0,\ 0,\ 0,\ -6,\ 0$

The first time we get a sequence with negative entries in the middle.
You can check by hand: $\sqrt{1 + 4(z+z^3)^2} = \sqrt{1 + 4z^2 + 8z^4 + 4z^6}$,
and the binomial expansion of *that* produces those exact coefficients.

### Sequence 4 — $P(z) = 2z + 2z^5$

$$g(z) = 2z + 2z^5 + \sqrt{1 + 4(z + z^5)^2}$$

List: $1,\ 2,\ 2,\ 0,\ -2,\ 2,\ 8,\ 0,\ -18,\ 0,\ 54,\ 0,\ -176,\ 0$

Now the entries grow: $54$, $-176$, and so on. Computing the next few
entries by hand is tedious but straightforward arithmetic.

### Sequence 5 — $P(z) = 2z + 2z^3 + 2z^5$

$$g(z) = 2z + 2z^3 + 2z^5 + \sqrt{1 + 4(z + z^3 + z^5)^2}$$

List: $1,\ 2,\ 2,\ 2,\ 2,\ 2,\ 2,\ 0,\ -2,\ 0,\ 2,\ 0,\ -2,\ 0$

The "richest" choice: all three odd-power terms turned on. The first
seven entries are all $2$ (after the $1$), then it begins to
oscillate.

## 6. How we know these are new

For each of the five sequences above, we did three things:

1. **Computer-verified.** Used a symbolic-algebra engine (sympy) to
   confirm $g(z) \cdot g(-z) = 1$ holds exactly. (Not just for the
   first few terms — exactly as power series identities.)
2. **OEIS substring search.** Queried the Online Encyclopedia of
   Integer Sequences with each list of leading terms. Substring
   matches surface any existing sequence whose data contains our
   prefix.
3. **Strict prefix check.** For every loose substring match, we pulled
   the candidate sequence's actual entry list and compared term by
   term. Sequences 1, 3, 4, and 5 had zero loose matches at all.
   Sequence 2 (the sparsest) had three loose matches — but all three
   diverge from our sequence by position 15 (their sequences are
   non-negative; ours has negative entries).

**Conclusion: all five sequences are genuinely new to the
mathematical-sequences database.**

## 7. What it means

Each new sequence corresponds to a Riordan array — a specific
infinite triangular matrix of integers built out of $g(z)$. The five
arrays are five *new* members of the "pseudo-involution" family — a
class of arrays studied by combinatorics and algebra researchers.

A key consequence: the formula $g(z) = P(z) + \sqrt{1 + P(z)^2}$
works for **any** sum of odd-power terms with coefficient $2$, not
just the three (z, z³, z⁵) we sampled. Pick $P(z) = 2z^7$ and you get
another new integer sequence with a new Riordan pseudo-involution.
Pick $P(z) = 2z + 2z^7$ and you get yet another. There are infinitely
many such sequences, each one a candidate for OEIS submission. The
five above are just the first members our pipeline happened to find
because it only sampled odd indices up to $5$.

## 8. What you'd do next if you wanted to add one to OEIS

1. Pick a subset $S$ of positive odd integers (say $S = \{7\}$, or
   $S = \{1, 7\}$, or whatever you like).
2. Compute $g(z) = 2 \sum_{k \in S} z^k + \sqrt{1 + (2 \sum_{k \in S} z^k)^2}$
   and expand it to 20 or so terms (any computer-algebra system can do
   this, or you can do it by hand).
3. Look up the sequence in OEIS to make sure it isn't already there.
4. Submit the new entry at `https://oeis.org/submit.html`, including
   the closed-form formula and a one-line proof that
   $g(z) \cdot g(-z) = 1$.

Each submission is a small, self-contained contribution to the OEIS.
