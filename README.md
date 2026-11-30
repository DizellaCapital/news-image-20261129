# Koran 29 Nov 2026 — v2

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/DizellaCapital/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/DizellaCapital/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Bounty: [make.fun/bounty/news-image-20261129](https://make.fun/bounty/news-image-20261129)

Front page that sums up Sunday 29 November 2026 in one 1024×1024 image.

- Lead: Spain's right wins 186 of 350 seats (PP 132 + UPN 2 + Vox 52);
  Sánchez concedes. Seat chart + seat bar, turnout ~79.5%.
- 12 pictured stories, each with a verification badge
  (OFFICIAL / CONFIRMED / REPORTED / CLAIM) and its sources:
  Hormuz tankers, Zelensky ceasefire offer, Shenzhou-23, Swiss arms vote,
  Gaza stabilisation force, Kohlu miners, Sudan drone strikes, Crete
  arrivals, Bangladesh lockdown, Davis Cup, Qatar GP, Cygnus XL.
- 18 more dated stories, a UTC timeline, and a DATE CHECK footer naming
  what is NOT Sunday's news (Taiwan votes, LA quake — both Sat 28).

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

Stdlib + Pillow only, no network, no clock, no randomness. Two runs write
identical bytes. Fonts are DejaVu files shipped in `fonts/` so rendering
does not depend on system fonts in the sandbox.

License: MIT.
