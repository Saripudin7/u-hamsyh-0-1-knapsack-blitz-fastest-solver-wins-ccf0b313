# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Saripudin7/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Saripudin7/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in Python 3.13 (standard library only, no
network). It reads a batch of cases from `/input/<id>.in` and writes one
answer line per case to `/output/<id>.out` (or the directories named by
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`).

## Method

For every case the solver picks, case by case, the exact method that is
cheapest under the bound that case meets:

- every usable item fits: the answer is the sum of the values;
- `n * W` small: DP over capacities;
- `n * total value` small: DP over values (least weight per value);
- `n <= 30`: meet in the middle;
- anything else: a Pareto-frontier DP (always exact).

Both DP tables are updated with list comprehensions so the per-cell work
runs at C speed. Tested against brute force on 300 random small cases
(300/300) and against independent textbook implementations on large
cases, and verified byte-identical across two runs.

## License

MIT — see [LICENSE](LICENSE).
