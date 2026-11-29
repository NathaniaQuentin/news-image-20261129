# The World in One Day — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) [![rank](https://make.fun/badge/news-image-20261129/NathaniaQuentin/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) [![reward](https://make.fun/badge/news-image-20261129/NathaniaQuentin/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

One image that sums up the world's news of **Sunday 29 November 2026**:
39 verified stories from around the globe, laid out on a single page.

Three stories lead the page:

- **Trump–Putin meeting in Anchorage** — the day's biggest diplomatic
  moment, with the two leaders sitting down together in Alaska.
- **Spain's snap general election** — voters heading to the polls after
  the government called an early vote.
- **Netanyahu's unity offer to Eisenkot** — an invitation to join a
  unity government, the latest turn in Israel's politics.

Around the leads, the page carries a schematic world map marking where
each story happened, 36 more stories from every region — the Americas,
Europe, Africa, the Middle East, Asia, and Oceania — and a UTC timeline
running through the day's events in order. Nothing on the page is
invented: every story was checked against a real report from the day,
and events still in progress are marked as such instead of given an
outcome they do not yet have.

## How it works

The image is rendered deterministically by `render.py` (Python, standard
library only), driven by `main.ts` (Node 22, no network access). The
render draws the masthead, the date strip, the three lead stories, the
world map with its pins, the story grid, and the UTC timeline, and writes
the result to `news.png` — a single 1024×1024 image.

Re-running the render produces a byte-identical image: same stories, same
layout, same pixels, every time. There is no randomness, no clock, and no
network call anywhere in the pipeline.

## Files

- `main.ts` — entry point; runs the render and writes the image.
- `render.py` — draws the whole page, deterministically.
- `news.png` — the finished image, 1024×1024.
- `prompt.txt` — the brief this entry was built from.
- `LICENSE` — MIT.

## License

MIT. See `LICENSE` for the full text.
