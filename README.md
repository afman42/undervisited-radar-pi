# undervisited-radar-pi

Ranks likely Roblox breakouts from a JSON snapshot.

## Run it

Use Python 3.13; no dependencies or network access are needed.

File mode reads every `*.in` in the input directory and writes matching `<stem>.out` files:

```sh
MAKEFUN_INPUT_DIR=./input MAKEFUN_OUTPUT_DIR=./output python3.13 main.py
```

The default directories are `/input` and `/output`. When no input files exist, the program reads a snapshot from stdin and prints JSON:

```sh
mkdir -p ./empty-input
MAKEFUN_INPUT_DIR=./empty-input python3.13 main.py < snapshot.json
```

The prescribed logistic model ranks up to ten unique string IDs with fewer than 25,000 visits and probability at least 0.35. Ties use ascending ID order. Missing or invalid numeric measurements default to zero; invalid daily series default to an empty list. A case that cannot be evaluated produces `{"ranked":[]}`.

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/afman42/undervisited-radar-pi/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/afman42/undervisited-radar-pi/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
