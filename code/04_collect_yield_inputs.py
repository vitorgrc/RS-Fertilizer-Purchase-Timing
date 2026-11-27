"""Bring the soybean inputs from the companion project RS-Crop-Yield-Risk:
- yield, Theil-Sen trend and deviation by mesoregion (2000-2025);
- RS soybean output and production value (IBGE PAM), used for the price received per bag.
Outputs: data/raw/soja_rendimento_regiao.csv and data/raw/soja_rs_producao_valor.csv."""
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "raw"
BASE = "https://raw.githubusercontent.com/vitorgrc/RS-Crop-Yield-Risk/main/data/powerbi/"

serie = pd.read_csv(BASE + "serie_rendimento_regiao.csv")
serie[serie.cultura == "Soja"].to_csv(OUT / "soja_rendimento_regiao.csv", index=False)

pam = pd.read_csv(BASE + "fato_pam.csv")
(pam[pam.cultura == "Soja"].groupby("ano", as_index=False)[["producao_t", "valor_mil_reais"]].sum()
    .to_csv(OUT / "soja_rs_producao_valor.csv", index=False))
print("ok")
