# Paths Forward Georgia

A parent-facing site that compares the paths after high school — four-year college, technical college and trades, apprenticeship, military, a company "work path," and entrepreneurship — using the same measures for each, with every number tagged by source and data quality.

**Status:** prototype, gathering feedback.

## What's here

- `index.html` — the whole site in one file (no build step). Views are hash routes:
  - `#home` — headline stats, earnings-by-education chart, path cards
  - `#compare` — all six paths side by side
  - `#college-stem`, `#college-liberal-arts`, `#technical`, `#apprenticeship`, `#military`, `#work`, `#entrepreneurship` — path pages (looks like at years 1/5/10, who it fits, grade-by-grade guide, numbers, risks, resources)
  - `#college` — STEM vs. liberal arts side by side, a scatter of all 73 majors (pay vs. underemployment), career-specific degrees, and a sortable table of every major
  - `#trades` — 25 trades and technical jobs in four families (construction & energy, vehicles & transportation, manufacturing & industrial, health technical), the three usual ways in (apprenticeship, technical college, on the job), a pay chart with Georgia markers, and a sortable table whose rows open to training, licensing, and working conditions
  - `#calculator` — what-if projection of up to three profiles' net worth over a working life; presets for each path, five trades, and specific majors
  - `#news` — "What's changing": headlines from approved labor-market sources, tagged by path
  - `#sources` — every source, year, and caveat

## Data

All content lives in one block at the top of the `<script>` in `index.html`:
`SOURCES`, `HEADLINES`, `EDPAYS`, `MAJORS`, `TRADES`, `TRADE_NOTES`, `PATHS`, and `PRESETS` (calculator).

`MAJORS` is the NY Fed's outcomes-by-major table (73 majors; February 2026 release, 2024 data). Each row carries a field (Engineering, Social sciences, Health, ...), and each field maps to STEM, liberal arts, or career-specific in `GROUPS`; that grouping is ours. "Middle major" figures are medians across the majors in a group, not weighted by enrollment. When the NY Fed publishes its next annual table (usually February), update `MAJORS` and re-check the figures quoted in the two college paths' `numbers` and `looks`. Each number carries a `conf` value:

| conf | meaning |
|---|---|
| `strong` | official source, large sample |
| `limited` | partial, national-only, or via a secondary compilation |
| `self` | reported by the program or company itself |

Most figures are national. Georgia pay is in for the 25 trades; Georgia figures for college majors and the work path, TCSG in-field placement by program, and HOPE-adjusted college costs are still to add. Figures marked `limited` should be checked against the original tables before any wider launch.

## Trades data

The `TRADES` rows in `index.html` are generated; don't edit them by hand. They come from two files in `data/`:

- `data/bls_ep_trades.json` — growth, openings per year, percent self-employed, and the typical entry education and training for each job, copied from BLS Employment Projections [Table 1.2](https://www.bls.gov/emp/tables/emp-by-detailed-occupation.htm) (2025–35). The short names and the four families are ours.
- `data/bls_oews.json` — U.S. and Georgia median pay, plus U.S. percentiles for the calculator presets. Written by the **Refresh BLS wage data** Action (`.github/workflows/bls-data.yml`), which runs `scripts/fetch_bls_oews.py` against the BLS public data API.

The "usual way in" is computed from BLS's categories: apprenticeship if BLS lists apprenticeship as the training, technical college if the entry education is a certificate or associate degree, and on the job otherwise. `TRADE_NOTES` (training, license, working conditions, and the BLS profile link for each job) is written by hand from the BLS Occupational Outlook Handbook; Georgia licensing lines come from the State Construction Industry Licensing Board rules.

**Yearly update** (BLS posts new May wages each spring and new projections each fall):

1. Change `YEAR` in `scripts/fetch_bls_oews.py`, then run the Action from the Actions tab.
2. When new projections come out, update `data/bls_ep_trades.json` from Table 1.2.
3. Run `python3 scripts/make_trades_block.py --write`. It refuses to write if a U.S. median from the wage pull doesn't match the projections file, which usually means the two are from different years.
4. Re-check the trades figures quoted as text in `PATHS` (Technical college and Apprenticeship) and `HEADLINES`.

## News feed

`.github/workflows/news.yml` runs `news/fetch_news.py` daily (and on demand from the Actions tab). It reads the approved feeds in `news/sources.json` plus hand-picked "Key reads" in `news/pinned.json` (always shown, any age), keeps headline/link/date/source only, tags each item by path, and commits `news.json`. A failing feed is skipped and shown in "Source status"; if every feed fails, the previous `news.json` is kept.

Each path in `PATHS` also has an `outlook: {asOf, text}` field for a short, dated "What could change this path" note. It only appears once `text` is filled in.

## Calculator assumptions

Today's dollars, smooth average returns, no taxes, no employer matches or stock grants, no scholarships. Salary steps and promotion timing in the presets are assumptions, labeled as such on the page. The trade presets step through BLS pay percentiles for the whole occupation (10th, 25th, median, 75th); reaching the 75th assumes the person becomes a senior or lead worker.

## Run locally

Open `index.html` in a browser. Hosted with GitHub Pages from the `main` branch root.

*Not career, legal, or financial advice.*
