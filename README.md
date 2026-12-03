# Q1 2027 Reefer & Perishable Forecast Charts

Fresh Freight's Q1 (January–March) freight-market chart suite. Each chart lives in its own subfolder under `charts/`, auto-refreshes from its public data source, and is published to a single GitHub Pages site — one URL per chart — for embedding in customer reports.

Seeded from **Q4-Reefer-Perishable-Forecast-Charts-2026**. The Q4 repo stays as it is: its charts remain live at their own URLs and the embeds already wired into Webflow are unaffected.

**Live site:** `https://fresh-freight.github.io/Q1-2027-Charts/`

## Charts

| Folder | Chart | Data source | Q1 2027 status |
|--------|-------|-------------|----------------|
| `charts/usda-commodity-heatmap` | Q1 reefer volume heat map by USDA region | USDA AMS (Socrata `rfpn-7etz`) | ✅ re-windowed to Q1; refreshes in CI |
| `charts/usda-truck-availability` | Q1 reefer truck availability by USDA region | USDA AMS (Socrata `acar-e3r8`) | ✅ re-windowed to Q1; refreshes in CI |
| `charts/diesel-price-outlook` | Diesel actuals vs. STEO forecast | EIA v2 API | ✅ fetches at page load; no change needed |
| `charts/climate-map` | NOAA CPC seasonal outlook | NOAA CPC | ✅ JFM 2027 contours pulled 2026-12-03 |
| `charts/reefer-rates` | Spot vs. contract reefer rates | DAT RateView (hand-entered) | ⚠️ **still Sep 2025 – Sep 2026 — re-pull from DAT** |
| `charts/reefer-load-to-truck-ratio` | Reefer load-to-truck ratio | DAT Trendlines (hand-entered) | ⚠️ **still 2024/2025/2026 — re-pull and roll to 2025/2026/2027** |

The Q4-only charts (`christmas-tree-map`, `turkey-map`) were not carried over. They remain in the Q4 2026 repo.

Charts fall into three shapes: **fetched at build time** (Python — commodity heatmap, truck availability), **static with committed data** (JS + GeoJSON — climate map), and **fully hand-entered** (a single `index.html` — reefer rates, load-to-truck). Diesel is its own shape: a static page that calls the EIA API in the browser, with the key injected into the staged copy at deploy time.

## Before the first publish

Four of the six charts are on real Q1 2027 data. **Two are not**, and they carry Q4 2026 figures until someone updates them by hand:

1. **`reefer-rates`** — roll `FIRST_MONTH` forward and paste a fresh 13-month spot/contract window from DAT RateView. Still shows Sep 2025 – Sep 2026.
2. **`reefer-load-to-truck-ratio`** — re-pull from DAT Trendlines. Still shows 2024/2025/2026. Decide whether to roll the plotted years to 2025/2026/2027; at the start of Q1 the 2027 line would be empty and fill in as months close.

Both are hand-transcribed from a paid DAT subscription, so neither can be automated. Each chart's README has the exact edit block. Both pages label their own months on screen, so a stale chart is visible rather than silently wrong — but it is still the wrong chart to publish.

The USDA charts refetch on every workflow run, so they stay current by themselves. The climate map is a committed data pull and needs a manual re-pull only if CPC issues a newer JFM 2027 outlook before publication.

## How it publishes

`.github/workflows/build.yml` runs on manual trigger (**Actions → Build Q1 Forecast Charts → Run workflow**). For each chart it:

1. Installs that chart's dependencies,
2. Fetches fresh data and renders the chart HTML,
3. Stages the result into `docs/<chart>/`,

then assembles the landing page (`site/index.html` → `docs/index.html`) and deploys the whole `docs/` tree to GitHub Pages. Refreshed source data is committed back to the repo so each run is diffable.

There is **one** workflow with `pages: write` and **one** deploy job, on purpose: a repo has a single Pages site and `deploy-pages` replaces the whole thing, so a second deploying workflow would silently wipe whatever the first published.

Per-chart URLs look like `…/Q1-2027-Charts/usda-commodity-heatmap/`.

## One-time setup

- **Settings → Pages → Source: GitHub Actions** (required before the first deploy can publish).
- Add an `EIA_API_KEY` repo secret for the diesel chart. Without it the page still renders, from its baked fallback dataset rather than live EIA data.
- *(Optional)* Add a `SOCRATA_APP_TOKEN` repo secret to raise the USDA rate limit — not required, the datasets are public, and its absence is not an error.

## Repo layout

```
charts/<chart>/          Each chart: scripts, template, data, requirements
site/index.html          Landing page (linked to each chart)
.github/workflows/build.yml   Orchestrates build + deploy for all charts
docs/                    Generated Pages output (built by CI, git-ignored)
```

## Adding a chart

1. Drop the chart project under `charts/<name>/` (its own scripts/template/requirements).
2. Add its build steps to `.github/workflows/build.yml`, staging output into `docs/<name>/`.
3. Add a card to `site/index.html`.

## Moving a chart from Q4 to Q1

The two USDA charts are the worked example. Both key their month buckets on three-letter names and filter the quarter in two places:

- **Python:** the quarter constant and month tuple (`QUARTER` / `QUARTER_MONTHS` in truck availability, `Q1_MONTHS` in the heatmap), the month-key map, and the "last complete quarter" rule — Q1 closes on 31 March, so a rebuild during Q1 still ends at the prior year.
- **The server-side `$where`:** both fetchers push a month filter to Socrata. Changing only the Python-side tuple leaves the API returning the old quarter's rows, which the aggregator then discards — an empty chart, not an error.
- **The template:** month pills, `MONTH_KEYS` / `MONTH_LABEL`, the `"all"` rollup label, and any `Q4`-in-prose.
