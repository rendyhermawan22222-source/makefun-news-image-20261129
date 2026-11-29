# makefun-news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/rendyhermawan22222-source/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/rendyhermawan22222-source/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A dense 1024×1024 newspaper front page summing up Sunday 29 November
2026's world news in a single image: **50 verified stories, 11 regions,
24 fields, 13 drawn scenes** — every one of them first reported on that
day (UTC).

## What's on the page

- Thin top bar with the story/region/field counts
- Giant serif date masthead: "Sunday 29 November 2026", with the three
  biggest headlines as the subtitle
- "THE DAY IN UTC" strip — 7 time-stamped events
- "THE DAY IN NUMBERS" strip — 39m Spaniards vote, 1,017 drones claimed
  downed, 143mm of record rain in Piura, Brent $95.44, 6,025 dead in the
  DR Congo Ebola outbreak, an 18–3 tribunal vote
- 3 lead cards: Spain votes in a snap election; Russia claims 1,017
  drones downed; Fernández wins the Valencia finale as Márquez bows out
  second in his farewell race
- "THE DAY IN TEN MORE": Netanyahu offers Eisenkot first turn as PM,
  Pakistan sends troops to Saudi Arabia, OPEC+ holds output, El Niño
  floods swamp Piura, Everton 1-1 Liverpool, Russell takes Qatar GP pole,
  the Davis Cup final under way, Ebola toll passes 6,000, hackers breach
  the US Air Force cloud, Houthis threaten Saudi Red Sea ports
- "WHERE IT HAPPENED": a real world map (drawn in code) with numbered
  pins for the 13 card stories, dots for the rest, plus a region legend
  with counts
- "ALSO ON SUNDAY — 37 MORE STORIES": two columns of numbered one-liners
- "DATE CHECK": stories left out because they were first reported on
  another day (the Kamchatka M6.7 quake, the Afghan school blast, the
  1,246-drone claim, the Taiwan vote, Labor losing Victoria, the EU
  budget failure, the Canaries boat deaths, the Myanmar wedding strike,
  the two MSF staff killed in Gaza, the Peru helicopter crash, Macy's
  100th parade, Uganda's mRNA Ebola trial, Dan Carney's death, the
  central Japan quake, India's hockey title, Kim's Yalu crossing, the
  Davis Cup semi, Black Friday sales) plus "Not yet" items for Monday
  30 November
- Confidence legend: CONFIRMED (2+ outlets) / OFFICIAL (on record) /
  REPORTED (one outlet) / CLAIM (one side's word); every card carries its
  confidence badge with the source named in the badge.

## Sources

Every story was verified against wire and major-outlet reporting for
29 November 2026 (Reuters, AP, BBC, Al Jazeera, AFP, MotoGP, Formula1.com,
Sky Sports and others). Casualty figures use "at least" and are never
rounded up. Stories that happened on another day are not counted as
29 November stories — they are listed in DATE CHECK instead.

## How to run

```sh
python3 render.py       # draws entry.png (needs Pillow + DejaVu fonts)
python3 main.py         # validates entry.png and writes output/entry.png
```

Requirements: Python 3.12+ and Pillow (DejaVu fonts vendored in `fonts/`).
The render is deterministic: running it twice produces a byte-identical
PNG (verified: same SHA-256 on repeated runs). Output is exactly
1024×1024 and under 1 MiB. Everything on the page — illustrations and
the map — is drawn in code with Pillow; there are no photos.
---

<sub>Entered on [make.fun](https://make.fun/?ref=731kem14&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>

## How the program works

`main.py` is the graded program and uses the Python standard library only
(the grader installs nothing): it checks that the committed `entry.png` is
a complete PNG (signature, chunk CRCs, IEND present, 1024×1024) and
writes it, byte for byte, to `$MAKEFUN_OUTPUT_DIR/entry.png`.
The page itself is drawn in code by `render.py` (Pillow, run locally;
deterministic, same bytes every run), which produced the committed `entry.png`.
