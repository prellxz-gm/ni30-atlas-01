[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/prellxz-gm/ni30-atlas-01/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/prellxz-gm/ni30-atlas-01/reward.svg)](https://make.fun/bounty/news-image-20261203)

# Global Intelligence Atlas — the world at a glance, 3 December 2026

Entry for the make.fun bounty
[“Sum up 3 December's world news in one image”](https://make.fun/bounty/news-image-20261203):
one 1024×1024 image that sums up Thursday 3 December 2026.

![entry.png](entry.png)

## The idea

A **world map as the hero, not a footer**: every story is pinned where it
happened, and each pin number matches a panel below. The map is drawn
programmatically from real country outlines (equirectangular projection),
and every pin is a real city latitude/longitude projected with the same
mapping — no AI-drawn map, no hand-placed pins, no doubled or drifting
pins. The Europa Clipper flyby is a gold star in the Atlantic west of
Africa, because a flyby point is not a place.

Eight stories, each dated and sourced:

1. **Riyadh** — Houthi missile debris hits an office tower; 4 hurt
2. **Kyiv + Kharkiv** — 24 killed across Ukraine in a day of strikes
3. **Beijing** — Kim heads home by armoured train; first state visit in 44 years
4. **Moscow** — five hours with Putin, no breakthrough
5. **Washington** — Epstein files bill passes the Senate, goes to Trump
6. **Gaza** — winter storm floods 20,000+ tents
7. **Berlin** — Germany plans a €6.7bn space defence package
8. **Space, tonight** — Europa Clipper flies by Earth at 20:14 UTC

The footer adds five more dated items, a date check (what is *not*
3 December news: Buffett and Caine died 1 Dec, the Mauritania boat
disaster was 1 Dec), and a HOW SURE legend.

## Accuracy notes

- **Ukraine toll is 24 across Ukraine** (Interior Ministry update:
  Kyiv 10, Kharkiv 6, Zaporizhzhia 4) — never "24 dead in Kyiv".
- **Clipper is scheduled**: the image says "tonight" and badges it
  DUE — SCHEDULED; nothing claims the flyby already succeeded.
- **Abu Dhabi**: no prisoner-swap claim (that was the November round)
  and no "day 2" claim — the footer only says the talks ended with no
  breakthrough.
- All figures were checked against two or more sources; see
  [SOURCES.md](SOURCES.md) for every source URL and the pin coordinates.

## How it is built

- `scripts/render_map.py` — draws the base world map from public
  countries GeoJSON (downloaded at build time, not shipped).
- `scripts/render_entry.py` — composites the map, the generated
  editorial illustrations in `assets/` (no text inside them) and renders
  **all** text, numbers, labels and pins programmatically with Pillow,
  so the typography is exact.
- `main.py` — the entry program. Standard library only: it copies
  `entry.png` to `/output/entry.png` and verifies the PNG signature,
  the 1024×1024 dimensions, the 1 MiB size cap and a sha256 hash match
  after copying. Two runs produce byte-identical output.
- `entry.png` — the final image: 1024×1024 PNG.

## License

MIT — see [LICENSE](LICENSE).
