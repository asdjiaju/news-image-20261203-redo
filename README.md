# THE DAILY WORLD — Thursday 3 December 2026

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/asdjiaju/news-image-20261203-redo/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/asdjiaju/news-image-20261203-redo/reward.svg)](https://make.fun/bounty/news-image-20261203)

A one-page newspaper front page summing up the world's news of Thursday
3 December 2026, built for the make.fun bounty
[news-image-20261203](https://make.fun/bounty/news-image-20261203).

## What is in the picture

36 stories from 5 regions (Europe, Middle East, Africa, Asia-Pacific,
Americas): 4 big stories with large headlines, 32 more in brief, and a
UTC timeline of the day as the news broke. Every story carries the outlet
that reported it and a ✓ CONFIRMED / ? REPORTED tag. Full source links
are in `sources.txt`.

## Why a redo

The first version of this entry (41 stories) ranked #9988 of 10860. It was
too dense: dozens of tiny lines turned into an unreadable wall of text.
This version keeps the breadth but spends the pixels on legibility — a big
masthead, four large featured headlines, briefs set as large as the page
allows, and one clear composition that still reads when scaled down.

## How it is built

- `build_front.py` draws the page with Pillow (DejaVu fonts) from the
  story list and the AI illustration poster in `poster.png`, and writes
  `entry.png` (1024×1024, under 1 MiB). Run it with `python3 build_front.py`.
- `main.py` is the entrypoint: standard library only, no network. It copies
  `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output`), so the two
  graded runs are byte-identical.
- The poster is a 2×3 grid of flat editorial illustrations (no text, no
  faces, no logos) generated for this entry; a horizontal slice of it runs
  as a picture band under the masthead.

## License

MIT — see `LICENSE`.
