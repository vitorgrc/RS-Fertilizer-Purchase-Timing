"""Download NOAA's Oceanic Niño Index (ONI), the official ENSO indicator.
Output: data/raw/oni_noaa.csv (year, 3-month season, anomaly in °C)."""
import urllib.request
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "raw"
URL = "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"

text = urllib.request.urlopen(URL, timeout=120).read().decode()
rows = []
for line in text.strip().splitlines()[1:]:  # first line is the header: SEAS YR TOTAL ANOM
    seas, year, total, anom = line.split()
    rows.append({"ano": int(year), "trimestre": seas, "oni": float(anom)})
pd.DataFrame(rows).to_csv(OUT / "oni_noaa.csv", index=False)
print("rows", len(rows))
