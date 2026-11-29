# The World in One Day — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) [![rank](https://make.fun/badge/news-image-20261129/NathaniaQuentin/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) [![reward](https://make.fun/badge/news-image-20261129/NathaniaQuentin/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

## What this is

One image that sums up the world's news of Sunday 29 November 2026 —
39 verified stories from around the globe, distilled into a single
1024×1024 picture.

Three stories lead the day:

- **The Trump–Putin meeting in Anchorage** — the day's biggest diplomatic
  story, with the two leaders meeting face to face in Alaska.
- **Spain's snap general election** — voters in Spain head to the polls
  in a surprise election that reshapes the country's politics.
- **Netanyahu's unity offer to Eisenkot** — Israel's prime minister
  reaches out with a unity proposal to former IDF chief Gadi Eisenkot.

Beyond the three lead stories, the image carries more stories from every
region of the world — the Americas, Europe, the Middle East, Africa,
Asia, and Oceania — so no part of the globe is left out.

A schematic world map anchors the picture, placing the day's news in
geographic context at a glance. A UTC timeline runs through the day,
ordering the key events by the hour they happened, so the image reads
both as a map and as a chronology of 29 November 2026.

The result is a single-page snapshot of one day on Earth: what happened,
where it happened, and when.

## How it works

The image is rendered deterministically by `render.py` — Python using
only the standard library, with no external dependencies to install.

`render.py` is driven by `main.ts` (Node 22), which runs the render
with no network access. Everything needed to draw the image is already
in the repository; nothing is fetched from the internet at render time.

The output is `news.png`, a 1024×1024 image.

Re-running the render produces a byte-identical image: same stories,
same layout, same pixels, every time. That determinism means the picture
can be regenerated and verified exactly, with no drift between runs.

## Files

- `main.ts` — entry point; runs the render (Node 22, no network access)
- `render.py` — deterministic renderer (Python, standard library only)
- `news.png` — the finished image, 1024×1024

## License

MIT
