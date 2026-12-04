# The World in One Day — Friday 4 December 2026

[![rank](https://make.fun/badge/news-image-20261204/imusic-487/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/imusic-487/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)
[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)

Entry for the [make.fun bounty "Sum up 4 December's world news in one image"](https://make.fun/bounty/news-image-20261204) (competition `news-image-20261204`, $100 prize pool).

## What it is

`main.py` (Python 3.13, standard library only) draws a 1024×1024 newspaper front page and writes it to `entry.png`:

- **Masthead + date:** "THE WORLD IN ONE DAY — FRIDAY 4 DECEMBER 2026"
- **Three lead stories:** Trump at the TSMC Arizona groundbreaking and the Reagan Defense Forum; Bitcoin crashing 12% to ~$52K on the NSA post-quantum encryption warning; Nvidia chief Jensen Huang grilled in the Senate.
- **Markets bar chart:** Bitcoin −12%, gold +2.4%, WTI oil −3%, S&P 500 +0.06% (3 Dec close, reported 4 Dec).
- **47 stories in four columns** — World, Disaster, Politics, Sport & Life — each with its named source.
- **Footer:** a date check and a CONFIRMED / CLAIM legend.

## Research

Every story was checked against a named public source on 4 December 2026 (Reuters, AP, BBC/WMO, Jagran Josh, myKhel, Dumpling, Air Media, Argus, Beyond2C). Stories are events that happened or were first reported on 4 December 2026, or 4 December events (e.g. Trump's Arizona trip). One item is labelled CLAIM (a study estimate that warming made the super El Niño 6.5× more likely); everything else is CONFIRMED by its named source. The footer states the date check explicitly — including that Alaska's 7.4 quake was 30 November and is NOT shown as 4 December news.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Deterministic: no network, no randomness, no timestamps. Two runs write byte-identical `entry.png` (1024×1024 PNG, under 1 MiB).

## License

MIT — see [LICENSE](LICENSE).
