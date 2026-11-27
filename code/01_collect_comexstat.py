"""Download monthly fertilizer imports (NCM chapter 31) from the Comex Stat API (MDIC).
Two scopes: importers based in Rio Grande do Sul, and Brazil as a whole.
Output: data/raw/comexstat_fertilizantes_raw.csv (one row per year, month, scope and SH4 heading)."""
import json, time, urllib.request
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "raw"
OUT.mkdir(parents=True, exist_ok=True)
API = "https://api-comexstat.mdic.gov.br"
# the API limits the period per request, so we ask in 10-year blocks
PERIODS = [("1997-01", "2006-12"), ("2007-01", "2016-12"), ("2017-01", "2026-12")]


def call(path, body=None):
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                API + path,
                data=json.dumps(body).encode() if body else None,
                headers={"Content-Type": "application/json"},
                method="POST" if body else "GET",
            )
            return json.load(urllib.request.urlopen(req, timeout=120))
        except Exception as e:
            print("retry", path, e)
            time.sleep(3 * (attempt + 1))
    raise SystemExit(f"failed: {path}")


# Comex Stat uses its own state ids (not IBGE codes), so look RS up by name
states = call("/general/filters/state?language=pt")["data"][0]
rs_id = next(s["id"] for s in states if s["text"] == "Rio Grande do Sul")

rows = []
for scope, state in [("RS", rs_id), ("BR", None)]:
    for start, end in PERIODS:
        filters = [{"filter": "chapter", "values": ["31"]}]
        if state:
            filters.append({"filter": "state", "values": [state]})
        body = {"flow": "import", "monthDetail": True, "period": {"from": start, "to": end},
                "filters": filters, "details": ["heading"], "metrics": ["metricFOB", "metricKG"]}
        for x in call("/general?language=pt", body)["data"]["list"]:
            rows.append({"ano": int(x["year"]), "mes": int(x["monthNumber"]), "uf": scope,
                         "sh": int(x["headingCode"]), "volume_t": float(x["metricKG"]) / 1000,
                         "valor_fob_usd": float(x["metricFOB"])})
        print(scope, start, end, flush=True)

df = pd.DataFrame(rows).sort_values(["uf", "sh", "ano", "mes"])
df["volume_t"] = df.volume_t.round(0).astype(int)
df["valor_fob_usd"] = df.valor_fob_usd.round(0).astype(int)
df.to_csv(OUT / "comexstat_fertilizantes_raw.csv", index=False)
print("rows", len(df))
