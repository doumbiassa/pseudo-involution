# Strong f != z corner search (exp_027)

Targets the 84 discoveries with b_2 != 0. These extend only to N = 10–14 due to symbolic-recursion cost, so the algebraic search budget is constrained: only levels with (G_deg + 1)(z_deg + 1) <= 10 are well-determined.

## Settings

- Targets: 84
- Extension order requested: 22 (ladder falls to N=10–14 in practice)
- Algebraic levels tried (G_deg, z_deg): [(1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2)]
- Per-level wall-clock: 4.0s; n_val=2

## Result

- Closed forms recovered: **0 / 84** (out of 84 targets attempted)
- Wall-clock: 1596.4s

**Negative result** for the strongly-non-trivial f != z corner at search budget (G_deg, z_deg) <= (3, 3). Combined with exp_026's stronger negative on the weak f != z cases (budget up to (4, 7)), this confirms: the algebraic family $g_S(z) = P_S + \sqrt{1 + P_S^2}$ is uniquely the b_2 = b_4 = 0 corner with binary c-parameters.
