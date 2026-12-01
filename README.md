# Paths Forward Georgia

A parent-facing site that compares the paths after high school — four-year college, technical college and trades, apprenticeship, military, a company "work path," and entrepreneurship — using the same measures for each, with every number tagged by source and data quality.

**Status:** prototype, gathering feedback.

## What's here

- `index.html` — the whole site in one file (no build step). Views are hash routes:
  - `#home` — headline stats, earnings-by-education chart, path cards
  - `#compare` — all six paths side by side
  - `#college-stem`, `#college-liberal-arts`, `#technical`, `#apprenticeship`, `#military`, `#work`, `#entrepreneurship` — path pages (looks like at years 1/5/10, who it fits, grade-by-grade guide, numbers, risks, resources)
  - `#college` — STEM vs. liberal arts side by side, a scatter of all 73 majors (pay vs. underemployment), career-specific degrees, and a sortable table of every major
  - `#calculator` — what-if projection of up to three profiles' net worth over a working life; presets for each path and for specific majors
  - `#news` — "What's changing": headlines from approved labor-market sources, tagged by path
  - `#sources` — every source, year, and caveat

## Data

All content lives in one block at the top of the `<script>` in `index.html`:
`SOURCES`, `HEADLINES`, `EDPAYS`, `MAJORS`, `PATHS`, and `PRESETS` (calculator).

`MAJORS` is the NY Fed's outcomes-by-major table (73 majors; February 2026 release, 2024 data). Each row carries a field (Engineering, Social sciences, Health, ...), and each field maps to STEM, liberal arts, or career-specific in `GROUPS`; that grouping is ours. "Middle major" figures are medians across the majors in a group, not weighted by enrollment. When the NY Fed publishes its next annual table (usually February), update `MAJORS` and re-check the figures quoted in the two college paths' `numbers` and `looks`. Each number carries a `conf` value:

| conf | meaning |
|---|---|
| `strong` | official source, large sample |
| `limited` | partial, national-only, or via a secondary compilation |
| `self` | reported by the program or company itself |

Most figures are national. Georgia-specific data (GA DOL wages, TCSG in-field placement by program, HOPE-adjusted tuition) is the next priority. Figures marked `limited` should be checked against the original tables before any wider launch.

## News feed

`.github/workflows/news.yml` runs `news/fetch_news.py` daily (and on demand from the Actions tab). It reads the approved feeds in `news/sources.json` plus hand-picked "Key reads" in `news/pinned.json` (always shown, any age), keeps headline/link/date/source only, tags each item by path, and commits `news.json`. A failing feed is skipped and shown in "Source status"; if every feed fails, the previous `news.json` is kept.

Each path in `PATHS` also has an `outlook: {asOf, text}` field for a short, dated "What could change this path" note. It only appears once `text` is filled in.

## Calculator assumptions

Today's dollars, smooth average returns, no taxes, no employer matches or stock grants, no scholarships. Salary steps and promotion timing in the presets are assumptions, labeled as such on the page.

## Run locally

Open `index.html` in a browser. Hosted with GitHub Pages from the `main` branch root.

*Not career, legal, or financial advice.*
