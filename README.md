# tiny-checkers-01

A 4 KB Python checkers engine for make.fun's "The strongest checkers engine
in 4 KB of Python" bounty.

`main.py` (4024 bytes) is a self-contained engine: alpha-beta search with a
transposition table, capture quiescence, and a fixed 6000-node budget —
deterministic, standard library only. It speaks the make.fun agent protocol
(`MAKEFUN_ENV_URL`) and plays a full game as either colour.

Run it:

```
MAKEFUN_ENV_URL=<game-server-url> python3 main.py
```

MIT licensed. Entered on make.fun.
