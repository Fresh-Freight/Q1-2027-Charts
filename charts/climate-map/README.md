# Dec 2026–Feb 2027 NOAA Climate Outlook Map

Single-page visualization of NOAA Climate Prediction Center's three-month
temperature and precipitation outlook for **December 2026–February 2027**
(the DJF seasonal outlook), rendered as smooth probability contours over the
U.S. with a Temperature/Precipitation toggle.

This chart is one subfolder of the **Q1-2027-Charts**
monorepo. It's a static site (no build step) — the repo workflow copies it into
`docs/climate-map/`, so it publishes at:

**Live URL:** `https://fresh-freight.github.io/Q1-2027-Charts/climate-map/`

## Data source

The overlay is driven by `data/outlook-temp.geojson` and
`data/outlook-precip.geojson` — the **DJF 2026-2027** contours pulled from NOAA's
NWS ArcGIS service and simplified for the web:

- Temp: `outlooks/cpc_sea_temp_outlk/MapServer/0`
- Precip: `outlooks/cpc_sea_precip_outlk/MapServer/0`
- Issued **2026-11-19**; pulled 2026-12-10. 14 temp polygons, 21 precip.

_Picking the right lead:_ CPC publishes a rolling set of three-month outlooks,
`MapServer/0` being Lead 1 (the nearest upcoming three months) and each higher
layer one month further out. Which layer carries a given season depends on
when you pull. **Read `valid_seas` off the layer — do not assume a lead
number.** Checked against the live service on 2026-12-10, the 2026-11-19
issuance had **Lead 1 = DJF 2026-2027** and Lead 2 = JFM 2027, so this chart
uses `MapServer/0`. A later issuance will shift it again: once CPC reissues
(about mid-December), DJF is no longer offered as a seasonal outlook and
`MapServer/0` becomes JFM 2027.

Check it in one call:

```bash
curl -s 'https://mapservices.weather.noaa.gov/vector/rest/services/outlooks/cpc_sea_temp_outlk/MapServer/0/query?where=1=1&outFields=valid_seas&resultRecordCount=1&returnGeometry=false&f=json'
```

Each polygon carries `Cat` (Above / Below / EC) and `Prob` — the lower bound
of NOAA's probability band. `app.js:colorFor()` bins those to the brand color
ramp.

Two things in the DJF 2026-2027 pull that the Q4 data did not contain:

- **`Prob` of 60 and 70** appear (60 in both layers, 70 in precip). They bin correctly into the
  `>= 50` band, which the legend labels "50%+", so nothing is lost.
- **`Cat` of `Normal`** appears on one temp polygon. `colorFor()` has no
  branch for it, so it falls through to the `EC` colour and reads as "Equal
  chances". Near-normal-favoured is not the same as equal-chances, so if
  `Normal` becomes common this needs its own bin and legend entry.

### Refreshing the outlook

To pull DJF 2026-2027 (or re-pull after a newer issuance), query the same ArcGIS
layers, rename `cat`/`prob` → `Cat`/`Prob`, keep only those two fields, and
simplify. Check `valid_seas` on the layer first and use whichever lead carries
the season you want — the commands below use `MapServer/0`, which was DJF
2026-2027 as of the 2026-11-19 issuance:

```bash
Q='where=1=1&outFields=cat,prob&returnGeometry=true&outSR=4326&f=geojson'
base='https://mapservices.weather.noaa.gov/vector/rest/services/outlooks'
curl -s "$base/cpc_sea_temp_outlk/MapServer/0/query?$Q"   -o raw_temp.geojson
curl -s "$base/cpc_sea_precip_outlk/MapServer/0/query?$Q" -o raw_precip.geojson
# 1) simplify + rename fields
npx mapshaper raw_temp.geojson   -simplify 12% keep-shapes -each 'Cat=cat, Prob=prob' -filter-fields Cat,Prob -o precision=0.01 base_temp.geojson
npx mapshaper raw_precip.geojson -simplify 12% keep-shapes -each 'Cat=cat, Prob=prob' -filter-fields Cat,Prob -o precision=0.01 base_precip.geojson
# 2) fix winding LAST — see WINDING note below
node scripts/rewind-cw.cjs base_temp.geojson   data/outlook-temp.geojson
node scripts/rewind-cw.cjs base_precip.geojson data/outlook-precip.geojson
```

Pick the layer whose `valid_seas` is the season you want (Lead 1 = nearest
upcoming three months). Then update `data/outlook-meta.json`.

### ⚠️ WINDING — the critical step

`app.js` renders with `d3.geoPath`, whose spherical fill rule needs
**clockwise exterior rings** (and counter-clockwise holes). ArcGIS/mapshaper
output does **not** guarantee this, and getting it wrong is silent-but-fatal:
with the wrong winding d3 fills each polygon's *complement*, or fails to
subtract the "equal chances" holes — so the whole map floods green and the
gray EC zones vanish. `scripts/rewind-cw.cjs` classifies exterior vs. hole
rings by geometry (via `@mapbox/geojson-rewind`) and forces CW exteriors.
Always run it **last**, after any mapshaper step (mapshaper can re-wind on
output). Sanity-check: compare the rendered map against CPC's own published
image for the same season before committing. On the Q4 temp map the
south-central US had to read gray, not green; for DJF 2026-2027 check whatever the
equivalent EC zone is on CPC's published figure.

## File layout

| File | What it is |
| --- | --- |
| `index.html` | Page skeleton — title, toggle, SVG container, attribution |
| `styles.css` | Brand colors, layout, legend, responsive rules |
| `data.js` | Color ramp + legend definitions |
| `app.js` | D3 renderer: Albers USA projection, base map, contour overlay, toggle, legend |
| `data/outlook-*.geojson` | NOAA CPC DJF 2026-2027 probability contours (issued 2026-11-19) |
| `data/outlook-meta.json` | Season label + issue date shown in the header |

## Local preview

No build step; serve over HTTP (D3 fetches state TopoJSON from a CDN):

```bash
npx serve .
```

## Attribution

Source: NOAA Climate Prediction Center (CPC) seasonal outlook.
