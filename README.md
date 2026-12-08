# 0/1 Knapsack Blitz — solver v2

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/jibulbulish/knapsack-blitz-v2/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/jibulbulish/knapsack-blitz-v2/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver, Python 3.13 standard library only, built for the
[make.fun competition "0/1 Knapsack Blitz: Fastest Solver Wins"](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).
Reads a batch from `/input/<id>.in`, writes one answer line per case to
`/output/<id>.out`. Every answer is the exact optimal total value.

## What changed vs v1

- **Faster I/O:** per-case weight/value slices with C-speed `sum`/`max`
  (no per-item Python loops for the all-fit path); items are built with
  `zip` instead of index arithmetic; the weight-grouping reduction runs
  before filtering when it also drops unusable items.
- **Leaner SWAR packed DP:** per-lane max/min in fewer big-int ops per
  item (10 instead of 12 for capacity DP, 12 instead of 14 for value DP),
  cached per-value multiples, and a tighter lane width from a
  density-based upper bound on the optimum (exact bound, float only for
  the estimate plus a safety margin).
- **Leaner LP pegging:** items sorted directly by density, prefix sums via
  `itertools.accumulate`, at most 2 rounds, and no separate greedy-by-value
  pass (the density-greedy bound plus the best single item are enough for
  the gap; fewer fixed items are traded for much less pegging overhead).
- **Smaller source:** less interpreter compile time per run (compile cost
  does not net out against the null-entry control).

## Methods (chosen per case by estimated cost)

- all-fit shortcut, SWAR packed DP over capacity, SWAR packed DP over
  values, meet in the middle (n ≤ 34), Pareto-frontier fallback.
- Grouping reductions (equal weight / equal value) and LP pegging with
  exact integer arithmetic, as in v1.

## License

MIT — see `LICENSE`.
