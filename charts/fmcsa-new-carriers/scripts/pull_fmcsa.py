#!/usr/bin/env python3
"""Pull monthly new-carrier counts from the FMCSA Company Census File (az4n-8mr2).

Usage:  python3 scripts/pull_fmcsa.py [start_year]
Writes: data/fmcsa_new_interstate_carriers_by_month_<rows-updated-date>.csv
Prints: a ROWS block for index.html (closed months only).

Definitions match README.md:
  entrants = add_date in month AND carrier_operation='A' AND carship like '%C%'
  food     = entrants AND crgo_coldfood='X'
  active   = entrants AND status_code='A' (as of the pull)
No API key needed for this volume of queries.
"""
import csv, datetime, json, sys, urllib.parse, urllib.request
from pathlib import Path

BASE = "https://data.transportation.gov/resource/az4n-8mr2.json"
META = "https://data.transportation.gov/api/views/az4n-8mr2.json"


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def count(where):
    q = urllib.parse.urlencode({"$select": "count(*)", "$where": where})
    return int(get(f"{BASE}?{q}")[0]["count"])


def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 2023
    updated = datetime.datetime.utcfromtimestamp(get(META)["rowsUpdatedAt"]).date()
    max_add = get(f"{BASE}?$select=max(add_date)")[0]["max_add_date"]
    last = datetime.date(int(max_add[:4]), int(max_add[4:6]), 1)

    rows = []
    y, m = start, 1
    while (y, m) <= (last.year, last.month):
        ym = f"{y}{m:02d}"
        base = (f"add_date between '{ym}01' and '{ym}31' "
                f"AND carrier_operation='A' AND carship like '%C%'")
        t = count(base)
        f = count(base + " AND crgo_coldfood='X'")
        a = count(base + " AND status_code='A'")
        partial = (y, m) == (last.year, last.month)
        rows.append([f"{y}-{m:02d}", t, f, a,
                     f"partial month (through {max_add[:4]}-{max_add[4:6]}-{max_add[6:]})" if partial else ""])
        print(f"{y}-{m:02d}  {t:>6}  {f:>5}  {a:>6}{'  (partial)' if partial else ''}", file=sys.stderr)
        m += 1
        if m > 12:
            y, m = y + 1, 1

    out = Path(__file__).resolve().parent.parent / "data" / f"fmcsa_new_interstate_carriers_by_month_{updated}.csv"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["month", "new_interstate_for_hire_carriers", "new_cold_food_carriers",
                    f"still_active_{updated}", "note"])
        w.writerows(rows)
    print(f"\nwrote {out}", file=sys.stderr)

    closed = [r for r in rows if not r[4]]
    print(f"\nconst PULL_DATE = '{updated}';")
    print("const ROWS = [")
    for i in range(0, len(closed), 6):
        print("  " + ",".join(f"['{r[0]}',{r[1]},{r[2]}]" for r in closed[i:i + 6]) + ",")
    print("];")


if __name__ == "__main__":
    main()
