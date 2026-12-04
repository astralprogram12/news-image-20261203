# 3 December 2026 — World News in One Image

[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/astralprogram12/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/astralprogram12/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

An editorial front page summing up Thursday 3 December 2026: the Kyiv
mall strike, Edmundo González's return to Venezuela after 27 months in
exile, Gaza's flooded tents, West Papua unrest, Canada's missed 2030
climate target, and Bitcoin's two-year low. One image, six stories, the
date in the masthead — legible at 300px.

`main.ts` (Node 22, standard library only) copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png`, validating the PNG first (magic, dimensions
≤ 1024×1024, every chunk CRC, IEND present, no trailing bytes) and
SHA-256-checking the copy. `scripts/compose.py` builds `entry.png` from six
text-free editorial illustrations plus a programmatic
masthead and caption bars — no text is ever rendered by the image generator.

The Venezuela panel is a generated illustration in the same style as the
other five panels — González with arms raised at an arrival gate, a joyful
crowd, Venezuelan tricolor flags — picturing his return to Venezuela on
3 December 2026 after 27 months in exile. (An earlier revision used a 2024
campaign photograph, Wikimedia Commons `File:Election_campaign_2024_Venezuela_16.jpg`,
CC BY 3.0, Confidencial; it was replaced in v11 so Row 1 is one
illustration system.)
