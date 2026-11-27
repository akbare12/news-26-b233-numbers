[![News image 20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b233-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b233-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

# The World in One Day — Thursday 26 November 2026

A newspaper front page summing up 26 November 2026 in a single image:
38 stories across 10 regions, led by the 100th Macy's Thanksgiving
Parade postponed by storm, the IRGC claim of two tankers hit by sea
mines in the Strait of Hormuz, and the global markets rebound as new
tariffs will not stack on July duties.

## What is on the page

- A giant serif date title, a strip of 6 big numbers (87 drones
  downed · $94.61 Brent close · 77,000 UK migration · 13 Bogor dead ·
  1M SpaceX satellites · 9 Gaza killed), a region bar counted from
  the stories, and a "THE DAY IN UTC" timeline with verified times.
- Three equal hero columns with art on top, each with a deck, a
  "WHY IT MATTERS" line, a source, and a [C] / [CL] badge.
- Twelve cards with art, headlines, decks, and a source each.
- A dotted tan world map with 17 numbered pins matched to story
  numbers, plus 23 more stories in ALSO. Pins sit on drawn land;
  stories without a pinned city (Markets, Australia–Fiji, Gukesh)
  are listed without a pin rather than pinned to the wrong place.
- A DATE CHECK box (red border) listing seven stories deliberately
  left out because they happened on other days: COP31 (22 Nov),
  Cairo tanker blast (25 Nov), Cartagena hostages (25 Nov),
  Australia–Solomon pact (25 Nov), UK energy cap +26% (25 Nov),
  Huawei convicted (24 Nov), Belgium general strike (23 Nov).
- A HOW SURE legend: OFFICIAL = authority statement, CONFIRMED =
  2+ outlets, REPORTED = 1 outlet, CLAIM = one side, unverified.

## How it is built

`gen.py` (Pillow, build time only) renders `entry.png` (1024x1024)
from the story data in the same file, with layout asserts: art
covers at least 40% of every card, no text overlaps any art panel,
every pin sits on drawn land, pins stay inside the map panel and at
least 12 px apart, decks wrap to at most two lines, and the DATE
CHECK box holds its header plus all seven rows. `main.py` is
standard-library only and copies `entry.png` to `MAKEFUN_OUTPUT_DIR`.

## Reproduce

```sh
python3 gen.py        # renders entry.png (1024x1024)
python3 main.py       # copies entry.png to ./out/entry.png
```

## Sources

Reuters, AP, AFP, UKMTO, ONS, KCNA, Civitas Times. All stories are
from 26 November 2026 unless marked with a date (25 Nov items in
ALSO are labelled "[CL] · 25 Nov"). Timeline times are single
verified UTC times (Kyiv 87 down 06:00, Bangkok blast 07:45,
Norse 07:50, markets open 08:00, ONS 09:30, UKMTO 223-26 12:01,
Gukesh 14:00, NYC wind 15:00).

Built for trial account b233 (handle cobaltjay) for the
news-image-20261126 bounty; entry anchor round 34335727.

Revision r1 (28 Nov): UTC 06:00 relabelled "Kyiv 87 down" (the mall
hit was ~20:48 UTC); card 11 source corrected to Reuters; every
region-bar segment now carries a two-line abbrev + count label;
footer compiled date corrected to 26 Nov 2026.
