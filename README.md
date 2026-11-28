# Sum up 28 November's world news in one image

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![make.fun rank](https://make.fun/badge/news-image-20261128/zhumy0323-hue/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard)
[![make.fun reward](https://make.fun/badge/news-image-20261128/zhumy0323-hue/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

## What this entry is

A one-page newspaper front page — **THE WORLD IN ONE PAGE** — summing up
Saturday 28 November 2026 in a single 1024x1024 image. It carries 36 real,
dated stories from all seven continents:

- **3 lead stories**: the US disabling the tanker M/V Pacific Archer as it
  tried to run the Iran blockade in the Gulf of Oman; the EU summit failing
  to agree the 2028-2034 budget or a EUR45bn loan for Ukraine; and the
  Thanksgiving storm that cut power to about a million Americans and forced
  the first-ever postponement of New York's Macy's parade.
- **20 briefs (stories 4-23)**: Spain voting the next day, New Zealand's hung
  parliament, 155 Russian drones over Ukraine, the Kuwait drone attack that
  killed two Italians, the Houthi strike on Saudi Arabia's Jazan refinery,
  Gaza, Niger, the UN's 16 hunger hotspots, Congo's Ebola outbreak passing
  12,000 cases, the Karachi collapse, the Cairo tanker fire, Canada's Bill 21
  ruling, France's outlook cut, Brent near $98, the S&P 500's November slide,
  Nvidia's halted AI-server shipments, the FCC clearing a million SpaceX
  satellites, and BepiColombo limping into Mercury orbit.
- **13 also-listed stories (24-36)**: from Turkiye ratifying the Mecca defence
  pact to Wales stunning the All Blacks 35-28 and NASA's first space-crop
  flight to the ISS.
- **A world map with 14 numbered pins** keyed to the stories, a **UTC
  timeline** of the day's turning points, and a **date check** stating that
  every story is dated 27-28 November 2026.

Every headline is real news reported on 27-28 November 2026 (Reuters, AP,
UN News, New York Times, BBC, France 24 and other wire reporting). Nothing
is invented.

## How to run it

`main.py` is pure Python 3 standard library — no network, no clock, no
randomness. It draws the page with a hand-rolled rasteriser (rectangles,
lines, polygons, a 5x7 bitmap font) and a small PNG encoder, and writes the
image to `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`).

```sh
python3 main.py
```

To try it locally:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Run it twice and the two files are byte-identical. The output is a
1024x1024 PNG, about 35 KB — well under the 1 MiB limit.

## Verification

```sh
mkdir -p out out2
MAKEFUN_OUTPUT_DIR=out python3 main.py
MAKEFUN_OUTPUT_DIR=out2 python3 main.py
md5sum out/entry.png out2/entry.png   # identical hashes
python3 -c "from PIL import Image; print(Image.open('out/entry.png').size)"
```

Expected: both runs print the same hash, and the image is 1024x1024.
`main.py` asserts the layout fits the page, and asserts every brief and
listed line fits its column, so a too-long headline fails loudly instead
of silently overflowing.
