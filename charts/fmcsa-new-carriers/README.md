# New Carriers Hauling Refrigerated Food vs. All Others — FMCSA

Two bar panels on one monthly timeline, January 2023 through the last closed month:

- **Top:** one stacked bar per month. The full bar is that month's **new interstate
  for-hire carrier entrants**; the orange base is the part that **lists refrigerated
  food as cargo**, and the gray remainder is everyone else.
- **Bottom:** that orange part as a **share of the month's entrants** (%), on its own
  scale, because at true size it is too thin to read month to month.

This chart is one subfolder of the **Q1-2027-Charts** monorepo. It's a static page
(no build step); the repo workflow copies it into `docs/fmcsa-new-carriers/`, so it
publishes at:

**Live URL:** `https://fresh-freight.github.io/Q1-2027-Charts/fmcsa-new-carriers/`

**Embed height:** 640

---

## Data source

**FMCSA Company Census File** — data.transportation.gov dataset `az4n-8mr2`
(Socrata). Current pull: rows updated **2026-12-09**, latest `add_date` 2026-12-08.
Raw monthly counts live in `data/fmcsa_new_interstate_carriers_by_month_2026-12-09.csv`.

Definitions (each month = `add_date` in that month):

| Series | Filter |
|---|---|
| New carrier entrants | `carrier_operation = 'A'` (interstate) AND `carship like '%C%'` (carrier) |
| Refrigerated food carriers | same, AND `crgo_coldfood = 'X'` |
| Share | refrigerated food ÷ new entrants |

Jan–Nov comparison at this pull:

| Jan–Nov | New entrants | Refrigerated food | Share |
|---|---|---|---|
| 2023 | 85,814 | 8,017 | 9.3% |
| 2024 | 81,292 | 7,420 | 9.1% |
| 2025 | 84,919 | 6,410 | 7.5% |
| 2026 | 96,730 | 4,560 | 4.7% |

**Backfill caveat:** late registrations post with their original `add_date`, so the
most recent 2–3 months rise slightly between pulls (Oct 2026 was 7,547 / 242 on
Nov 16 and 7,780 / 259 on Dec 9). Re-pull before each publish.

The partial current month (Dec 2026: 1,533 / 41 through Dec 8) is kept in the CSV but
**left off the chart**.

---

## Refreshing

1. Run `python3 scripts/pull_fmcsa.py` — writes a new dated CSV to `data/` and prints
   a ready-to-paste `ROWS` block (closed months only).
2. In `index.html`, replace the `ROWS` block and update `PULL_DATE`. Nothing else
   changes: both panels derive from `ROWS`. `PULL_DATE` is not shown on the page; it
   records which pull the rows came from.
3. Axes are fixed at 0–10,000 (top panel) and 0–12% (share panel). Widen one if a
   month exceeds it (the highest so far are 9,838 entrants, Mar 2023, and 9.8%,
   Jan 2023).

## Stack

Chart.js 4.4.7 (CDN), plain HTML/CSS. Fonts: Montserrat / Open Sans. Colors: refrigerated
food `#ec7700` (Fresh Freight orange), all other entrants `#cfd5da`.
