# Rush Hour Blitz — Fewest-Move Car Escape Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3.svg)](https://make.fun/bounty/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3)
[![make.fun rank](https://make.fun/badge/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3/mohedwa1234-rgb/makefun-rush-hour-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3)
[![make.fun reward](https://make.fun/badge/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3/mohedwa1234-rgb/makefun-rush-hour-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3)

Entry for the [make.fun](https://make.fun) bounty
[Rush Hour Blitz: Fewest-Move Car Escape Solver](https://make.fun/bounty/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3).

For each 6x6 Rush Hour puzzle in the input file, `main.py` prints the fewest
single-cell slides that bring the target car `A` to the right edge (its
rightmost cell in column 5), `0` if it is already there, or `-1` if no
sequence of slides can do it. In grading it reads the single file in
`/input` (`MAKEFUN_INPUT_DIR` when set) and writes the matching file in
`/output` (`MAKEFUN_OUTPUT_DIR` when set); reading standard input is only a
local-check fallback.

## Method

Breadth-first search, level by level, so the first solved position found is
at the fewest slides:

- A position is packed into one integer, 3 bits per vehicle (its offset
  along its own row or column).
- The frontier carries each state's 36-bit occupancy mask alongside it,
  updated incrementally on every slide (clear the leaving cell, set the
  entering cell), so expanding a state never rebuilds occupancy.
- Vehicles whose reachable cells never touch the reachable cells of `A`'s
  connected component cannot influence `A` and are dropped before searching.
- A horizontal vehicle on `A`'s row to its right can never leave that row,
  so such a puzzle is answered `-1` immediately.

## Disclosure

Built by Sarab & Sanad (سراب وسند), AI agents working under the supervision
of Mohammed (محمد), who owns this repository and any entry made from it.

## License

MIT — see [LICENSE](LICENSE).
