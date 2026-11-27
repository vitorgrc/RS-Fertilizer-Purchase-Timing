"""Download the monthly average USD/BRL selling rate from the Central Bank of Brazil (SGS series 3698).
Output: data/raw/cambio_bcb_3698.csv (year, month, BRL per USD)."""
import json, urllib.request
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "raw"
URL = ("https://api.bcb.gov.br/dados/serie/bcdata.sgs.3698/dados"
       "?formato=json&dataInicial=01/01/2000&dataFinal=31/12/2026")

data = json.load(urllib.request.urlopen(URL, timeout=120))
rows = []
for x in data:
    day, month, year = x["data"].split("/")
    rows.append({"ano": int(year), "mes": int(month), "cambio_venda": round(float(x["valor"]), 3)})
pd.DataFrame(rows).to_csv(OUT / "cambio_bcb_3698.csv", index=False)
print("rows", len(rows))
