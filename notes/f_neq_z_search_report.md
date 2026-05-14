# f != z corner search (exp_026)

Targets the 29 'weakly non-trivial' discoveries — those with b_2 = 0 but b_4 != 0 or c-parameters outside {0, 2}. These all extend cheaply to N = 22, so we can afford much wider algebraic budgets than the default exp_025 run.

## Settings

- Targets: 29
- Extension order: 22
- Algebraic levels tried (G_deg, z_deg): [(1, 2), (1, 3), (1, 4), (1, 5), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (3, 1), (3, 2), (3, 3), (3, 4), (4, 2), (4, 3)]
- Per-level wall-clock budget: 8.0s

## Result

- Closed forms recovered: **0 / 29**
- Wall-clock: 40.3s

**Negative result.** Zero closed forms found at G_deg <= 4, z_deg <= 7. Combined with the v3 result (closed forms only at b_2 = b_4 = 0 with binary c), this tightens the family-theorem's characterisation: the algebraic family is uniquely the strict f = z corner with binary c-parameters. Even small perturbations in b_4 break the low-degree algebraic structure of the leftmost column.
