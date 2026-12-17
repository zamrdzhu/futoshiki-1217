# Futoshiki Blitz solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/zamrdzhu/futoshiki-1217/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/zamrdzhu/futoshiki-1217/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the [make.fun Futoshiki Blitz bounty](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).

Fast Python solver for batches of Futoshiki puzzles (N = 4..8): fill each
grid with 1..N so every row and column holds each number once, givens are
kept, and every inequality holds. Each puzzle has a unique solution.

## How it works

- Each cell's candidate values are a bitmask.
- Longest inequality chains give initial lower/upper value bounds per cell.
- Queue-driven propagation: a settled cell removes its value from its row
  and column peers, and each inequality pushes the other cell's bound
  (the larger cell must exceed the smaller cell's minimum, the smaller
  cell must stay below the larger cell's maximum), through empty cells.
- Hidden singles: a value that fits in only one cell of a row or column
  is forced there.
- Search branches on the undecided cell with the fewest candidates (MRV),
  ties broken toward the most inequality-constrained cell, copying the
  mask list per branch.
- Board geometry (peers, units, bound masks) is cached per grid size, so
  a batch of same-size puzzles builds it once. Output is deterministic.

## Run

In grading the program reads the batch from `/input/<id>.in` (or
`$MAKEFUN_INPUT_DIR`) and writes solved grids to `/output/<id>.out`
(or `$MAKEFUN_OUTPUT_DIR`). Run by hand with no input directory, it reads
standard input and writes standard output:

    python3 main.py < sample.txt
