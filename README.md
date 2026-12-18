# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/prisma-ui/futoshiki-dec18/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/prisma-ui/futoshiki-dec18/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Batch Futoshiki solver. Each cell's candidates are a bitmask;
queue-driven propagation removes singletons from their row and column
and pushes inequality bounds, chain lengths bound values outright, and
search branches on the cell with the fewest candidates left.

## Run

Reads the single file in `/input`, writes solved grids to
`/output/<id>.out`.

```sh
python3 -P -s main.py
```

Python 3.13, standard library only, no dependencies.
