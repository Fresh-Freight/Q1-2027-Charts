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
| `charts/climate-map` | NOAA CPC seasonal outlook | NOAA CPC | ✅ DJF 2026–27 (Dec–Feb) contours pulled 2026-12-10 |
| `charts/reefer-rates` | Spot vs. contract reefer rates | DAT iQ (hand-entered) | ✅ Jan–Nov 2026, pulled 2026-12-03 |
| `charts/reefer-load-to-truck-ratio` | Reefer load-to-truck ratio | DAT Trendlines (hand-entered) | ✅ 2024/2025/2026 thru Nov, pulled 2026-12-03 |
| `charts/fmcsa-new-carriers` | New carrier entrants & share hauling refrigerated food | FMCSA Company Census File (Socrata `az4n-8mr2`) | ✅ Jan 2023–Nov 2026, pulled 2026-12-09 |

The Q4-only charts (`christmas-tree-map`, `turkey-map`) were not carried over. They remain in the Q4 2026 repo.

Charts fall into three shapes: **fetched at build time** (Python — commodity heatmap, truck availability), **static with committed data** (JS + GeoJSON — climate map), and **fully hand-entered** (a single `index.html` — reefer rates, load-to-truck). Diesel is its own shape: a static page that calls the EIA API in the browser, with the key injected into the staged copy at deploy time.

## Keeping the data current

The six original charts are on Q1 2027 data as of 2026-12-03, and `fmcsa-new-carriers` is on a 2026-12-09 pull. They do not all stay that way by themselves:

- **`usda-commodity-heatmap`, `usda-truck-availability`** — refetch from USDA on every workflow run. Nothing to do.
- **`diesel-price-outlook`** — calls EIA in the browser on page load, so it is current whenever someone opens it. Its baked fallback (used only when EIA is unreachable) was refreshed 2026-12-03 and will drift.
- **`climate-map`** — a committed data pull. It shows the Dec 2026–Feb 2027 outlook from the 2026-11-19 issuance, which is the last one CPC makes for that season; after the mid-December reissue the nearest season on offer is Jan–Mar.
- **`reefer-rates`, `reefer-load-to-truck-ratio`** — hand-transcribed from a paid DAT subscription with no public API, so they cannot be automated. **Re-pull both close to publication**: each currently ends at November 2026, and December closes soon.
- **`fmcsa-new-carriers`** — a static page with its monthly counts pasted in; the workflow does not refetch it. Run `scripts/pull_fmcsa.py` and paste the `ROWS` block it prints. **Re-pull before each publish**: late registrations post under their original month, so the latest two or three months keep rising between pulls.

Each chart's README has its exact source, the marked edit block, and the gotchas for reading values out of DAT.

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
