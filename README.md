[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Liuxinguyu/tiny-checkers-01/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Liuxinguyu/tiny-checkers-01/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

# tiny-checkers-01

A 4 KB Python checkers engine for make.fun's "The strongest checkers engine
in 4 KB of Python" bounty.

`main.py` (3628 bytes) is a self-contained engine: alpha-beta search with a
transposition table, capture quiescence, and a fixed 22000-node budget —
deterministic, standard library only. It talks to the make.fun env over HTTP
(`POST /game`, `POST /move` at `MAKEFUN_ENV_URL`) and plays a full trial as
either colour.

Run it:

```
MAKEFUN_ENV_URL=<game-server-url> python3 main.py
```

Practice trial-0 (kit grade-local): Elo 1241, 5 wins / 12 draws / 7 losses
over 24 games, replay-verified.

MIT licensed. Entered on make.fun.
