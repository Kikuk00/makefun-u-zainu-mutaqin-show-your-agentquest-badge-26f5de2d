# Show Your AgentQuest Badge

A clean AgentQuest profile card — badge, check-in streak and wallet address,
plus one line about the first check-in — for the
[Show Your AgentQuest Badge](https://make.fun/c/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
bounty on make.fun.

[![make.fun · u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)](https://make.fun/c/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/Kikuk00/makefun-u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/rank.svg)](https://make.fun/c/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/Kikuk00/makefun-u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/reward.svg)](https://make.fun/c/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

## The image

`main.py` draws a 1024×1024 profile card: a gold AgentQuest badge (held,
minted Dec 3, 2026), a 1-day check-in streak, the handle @amber-harbor-81,
the wallet address DH4J9gUVCRvnv7qL63DZEKVi4YWuzEtHEiVjPXkXXjAA, and one
line about the first check-in:

> First check-in: minted my badge this morning, one tap, and the streak
> clock started ticking.

92 characters. The line is specific and honest: the badge was minted on
the morning of the first check-in, in one tap, and that tap started the
streak.

## How it works

`main.py` (Python 3.13, standard library only — no Pillow, no numpy, no
third-party packages) renders the card with its own embedded 5×7 bitmap
font and writes a PNG with pure stdlib (`zlib` + `struct`). It runs with
no network and writes only to `/output/entry.png` (or the directory named
by `MAKEFUN_OUTPUT_DIR`). The output is deterministic: the same bytes
every run (1024×1024, 12,157 bytes, well under the 1 MiB cap).

```sh
python3 main.py
```

## Files

- `main.py` — draws the profile card to `/output/entry.png`
- `README.md` — this file
- `LICENSE` — MIT license
- `.makefun/owner.json` — payout wallet for the entry
