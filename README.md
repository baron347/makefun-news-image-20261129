# makefun-news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/baron347/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/baron347/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A deterministic program that draws the 36 verified stories of 29 November 2026 into a single 1024x1024 poster: the top 6 leads, a world map with pins, a UTC timeline of the day, the full numbered list of all 36 stories, and a date-check footer listing the stories deliberately left out because they happened on another day.

Every story is dated 29 November 2026 (UTC), verified against Reuters, AP, BBC, AFP and Al Jazeera. Stories are labelled CONFIRMED (verified by a primary source) or CLAIM (one party's claim, not independently verified).

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024 PNG, under 1 MiB). Python 3.13 standard library only — no network, no clock, no randomness. Run it twice and the bytes are identical.

---

<sub>Entered on [make.fun](https://make.fun/?ref=na41kg1z&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
