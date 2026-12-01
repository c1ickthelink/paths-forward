#!/usr/bin/env python3
"""Pull May OEWS wage estimates from the BLS Public Data API and save them to data/bls_oews.json.

Run by .github/workflows/bls-data.yml (manual "Run workflow"). Standard library only.
Series IDs follow the OEWS format:
  OE + U + area type (N national, S state) + area code (7) + industry (000000 = all) + SOC (6) + data type (2)
Data types used: 11 annual 10th pct, 12 annual 25th pct, 13 annual median, 14 annual 75th pct.
National medians are pulled too, so the data-type mapping can be checked against BLS's projections table.
"""
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

YEAR = "2025"   # OEWS reference year (May). Bump when BLS publishes the next May estimates.
OUT = Path(__file__).resolve().parent.parent / "data" / "bls_oews.json"
API = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

OCCUPATIONS = {
    "472111": "Electricians", "472152": "Plumbers, pipefitters, and steamfitters",
    "499021": "HVACR mechanics and installers", "472031": "Carpenters",
    "499051": "Electrical power-line installers and repairers", "474021": "Elevator and escalator installers and repairers",
    "472231": "Solar photovoltaic installers", "499081": "Wind turbine service technicians",
    "472073": "Operating engineers and other construction equipment operators", "472061": "Construction laborers",
    "472181": "Roofers", "493023": "Automotive service technicians and mechanics",
    "493031": "Bus and truck mechanics and diesel engine specialists", "493011": "Aircraft mechanics and service technicians",
    "533032": "Heavy and tractor-trailer truck drivers", "514121": "Welders, cutters, solderers, and brazers",
    "514041": "Machinists", "499041": "Industrial machinery mechanics", "499071": "Maintenance and repair workers, general",
    "291292": "Dental hygienists", "291126": "Respiratory therapists", "292034": "Radiologic technologists and technicians",
    "292032": "Diagnostic medical sonographers", "292061": "Licensed practical and licensed vocational nurses",
    "319092": "Medical assistants",
}
PRESET_SOCS = ["472111", "499051", "499021", "514121", "291292"]   # calculator presets need percentiles
AREAS = {"US": ("N", "0000000"), "GA": ("S", "1300000")}

def sid(area, soc, dtype):
    at, code = AREAS[area]
    return f"OEU{at}{code}000000{soc}{dtype}"

def wanted():
    s = {}
    for soc in OCCUPATIONS:
        s[sid("US", soc, "13")] = ("US", soc, "median")
        s[sid("GA", soc, "13")] = ("GA", soc, "median")
    for soc in PRESET_SOCS:
        for dt, k in (("11", "p10"), ("12", "p25"), ("14", "p75")):
            s[sid("US", soc, dt)] = ("US", soc, k)
    return s

def post(series):
    body = json.dumps({"seriesid": series, "startyear": YEAR, "endyear": YEAR}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json", "User-Agent": "PathsForwardGeorgia/1.0 (data refresh)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def main():
    want = wanted(); ids = list(want)
    out = {"year": YEAR, "fetched": datetime.now(timezone.utc).isoformat(timespec="minutes"), "source": "BLS Public Data API, OEWS", "messages": [], "occupations": {}}
    for soc, name in OCCUPATIONS.items():
        out["occupations"][soc] = {"name": name, "US": {}, "GA": {}}
    for i in range(0, len(ids), 25):          # unregistered API: max 25 series per request
        batch = ids[i:i+25]
        try:
            resp = post(batch)
        except Exception as e:
            out["messages"].append(f"batch {i//25}: {type(e).__name__}: {e}")
            continue
        out["messages"].append(f"batch {i//25}: {resp.get('status')} {' | '.join(resp.get('message', []))}")
        for s in resp.get("Results", {}).get("series", []):
            area, soc, key = want.get(s["seriesID"], (None, None, None))
            if not area: continue
            pts = [d for d in s.get("data", []) if d.get("year") == YEAR]
            val = pts[0]["value"] if pts else None
            try: val = int(float(val.replace(",", ""))) if val not in (None, "-", "") else None
            except ValueError: val = None
            out["occupations"][soc][area][key] = val
        time.sleep(1)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    filled = sum(1 for o in out["occupations"].values() for a in ("US", "GA") for v in o[a].values() if v)
    print(f"Wrote {OUT.name}: {filled} values. Messages: {out['messages']}")

if __name__ == "__main__":
    main()
