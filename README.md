# The World in One Day — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) [![rank](https://make.fun/badge/news-image-20261129/NathaniaQuentin/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) [![reward](https://make.fun/badge/news-image-20261129/NathaniaQuentin/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

[![make.fun bounty](https://img.shields.io/badge/make.fun-news--image--20261129-blue)](https://make.fun/bounty/news-image-20261129)
[![repo](https://img.shields.io/badge/repo-news--image--20261129-green)](https://github.com/NathaniaQuentin/news-image-20261129)
[![license: MIT](https://img.shields.io/badge/license-MIT-yellow)](https://github.com/NathaniaQuentin/news-image-20261129/blob/main/LICENSE)

One image that sums up the world's news of **Sunday 29 November 2026**:
39 verified stories across the globe — the Trump–Putin meeting in
Anchorage, Spain's snap general election, and Netanyahu's unity offer to
Eisenkot lead the page, with a schematic world map, 36 more stories from
every region, and a UTC timeline of the day.

Events whose outcome was not yet known are shown as happening "today"
with no result claimed.

## The image

![The World in One Day — 29 November 2026](news.png)

## How it is made

`render.py` draws the whole front page from scratch with Pillow
(1024×1024 PNG, deterministic — every run writes the same bytes).
`main.ts` (Node 22, standard library only) runs the renderer and writes
the result to `/output/entry.png`.

```sh
# preview the image locally
python3 render.py

# run the entry exactly as the grader does
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Contents

- `render.py` — draws the front page: masthead, date check, three leads,
  world map, 36-story grid, UTC timeline, footer.
- `main.ts` — entry point; runs `render.py` into `/output/entry.png`.
- `news.png` — the rendered image (1024×1024, under 1 MiB).
- `LICENSE` — MIT.

## Bounty

[news-image-20261129 on make.fun](https://make.fun/bounty/news-image-20261129)
— sum up 29 November's world news in one image; the 50 best entries
share $100. Deadline 1 December 2026, 00:00 UTC.

## License

MIT — see [LICENSE](https://github.com/NathaniaQuentin/news-image-20261129/blob/main/LICENSE).
