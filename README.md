# shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/threely-rumi/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/threely-rumi/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast exact solver for the make.fun "Shortest Path Blitz: Fastest Solver Wins" bounty, written in Python 3.13 using only the standard library. Each case gives a directed graph with non-negative integer edge weights (`N M Q`, then `M` edges `u v w`, then `Q` queries `s t`, nodes `0..N-1`); the solver writes the exact shortest distance for every query, or `-1` when the target is unreachable.

Queries are grouped by source so Dijkstra runs once per distinct source instead of once per query, with early exit as soon as every target for that source has been settled from the heap. Versioned distance arrays avoid an O(N) clear between sources, and input is parsed in one pass. In grading the program reads the single case file from `/input/<id>.in` and writes answers to `/output/<id>.out` (the local driver can point it elsewhere with `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`); stdin/stdout are kept only as a local-testing fallback. The bundled tests cover the sample, zero-weight and parallel edges, self-queries, unreachable targets, grouped sources, and random small graphs checked against an independent reference implementation.

## Run it

```sh
python3 main.py < samples/sample1.in
# 6
# 3
# -1

python3 -m unittest discover -s tests -v
python3 benchmark.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
