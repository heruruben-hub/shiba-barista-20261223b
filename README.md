# One Heart, Coming Right Up

[![make.fun](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![rank](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/heruruben-hub/shiba-barista-20261223b/rank.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![reward](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/heruruben-hub/shiba-barista-20261223b/reward.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)

A focused Shiba Inu barista in a teal apron, cap and bow tie leans over the cafe counter, tongue-tip out in concentration, pouring a thin milk stream from a steel pitcher into a big ceramic cup where a cream heart blooms in the coffee.

## How it works

`main.py` (Python standard library only) draws the 1024x1024 illustration
shape by shape into an in-memory canvas and encodes it as a PNG with
`zlib`/`struct` — no image libraries. It writes `entry.png` into the
directory named by `MAKEFUN_OUTPUT_DIR` (or `OUTPUT_DIR`, default `/output`),
creating it if needed, and fails loudly if the file would exceed 1 MiB.

## License

MIT — see [LICENSE](LICENSE).
