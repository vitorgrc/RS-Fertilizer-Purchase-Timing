"""Build every table used by the Power BI dashboard (data/powerbi) and the supporting analysis tables (data/analysis)
from the raw files in data/raw."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, PBI, ANA = ROOT / "data" / "raw", ROOT / "data" / "powerbi", ROOT / "data" / "analysis"
PBI.mkdir(parents=True, exist_ok=True)
ANA.mkdir(parents=True, exist_ok=True)

GROUPS = {3102: "Nitrogenados (N)", 3103: "Fosfatados (P)", 3104: "Potássicos (K)",
          3105: "Compostos (NPK, MAP, DAP)"}
ALL_HEADINGS = {3101: "Orgânicos (origem animal/vegetal)", **{k: v for k, v in GROUPS.items()}}
MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
STATE = "Rio Grande do Sul (total)"
PURCHASE_WINDOW = (7, 11)     # Jul-Nov: arrival of the inputs for the summer crop (planting Oct-Dec)
BASE_YEARS = (2015, 2024)     # reference period for averages shown in the dashboard
SEASONALITY_YEARS = (2010, 2025)
MIN_VOLUME_PRICE = 1000       # t; below this a monthly unit price is not representative
MIN_VOLUME_SEASONALITY = 5000  # t; months used in the seasonality matrix


def enso_phase(oni):
    return np.select([oni <= -0.5, oni >= 0.5], ["La Niña", "El Niño"], "Neutro")


# ---------------------------------------------------------------- raw inputs
cx_raw = pd.read_csv(RAW / "comexstat_fertilizantes_raw.csv")
oni = pd.read_csv(RAW / "oni_noaa.csv")
fx = pd.read_csv(RAW / "cambio_bcb_3698.csv")
yld = pd.read_csv(RAW / "soja_rendimento_regiao.csv")
pam = pd.read_csv(RAW / "soja_rs_producao_valor.csv")
oni_jas = oni[oni.trimestre == "JAS"].set_index("ano").oni  # Jul-Sep: when the inputs arrive

# ---------------------------------------------------------------- 1. monthly imports, complete grid + price flags
last = cx_raw[["ano", "mes"]].drop_duplicates().sort_values(["ano", "mes"]).iloc[-1]
grid = pd.MultiIndex.from_product([range(1997, int(last.ano) + 1), range(1, 13), ["RS", "BR"], list(ALL_HEADINGS)],
                                  names=["ano", "mes", "uf", "sh"]).to_frame(index=False)
grid = grid[(grid.ano < last.ano) | (grid.mes <= last.mes)]
cx = grid.merge(cx_raw, how="left").fillna({"volume_t": 0, "valor_fob_usd": 0})
tot = cx.groupby(["ano", "mes", "uf"], as_index=False)[["volume_t", "valor_fob_usd"]].sum().assign(sh=31)
cx = pd.concat([cx, tot], ignore_index=True)
cx["nivel"] = np.where(cx.sh == 31, "Capítulo (total)", "Posição (SH4)")
cx["grupo"] = cx.sh.map({**ALL_HEADINGS, 31: "Total fertilizantes (cap. 31)"})
cx = cx.sort_values(["uf", "sh", "ano", "mes"]).reset_index(drop=True)
price = np.where(cx.volume_t > 0, cx.valor_fob_usd / cx.volume_t.where(cx.volume_t > 0), np.nan)
cx["preco_usd_t"] = price
median13 = cx.groupby(["uf", "sh"]).preco_usd_t.transform(lambda s: s.rolling(13, center=True, min_periods=5).median())
obs = np.full(len(cx), "", dtype=object)
obs[cx.volume_t == 0] = "sem importação no mês"
obs[(cx.volume_t > 0) & (cx.volume_t < MIN_VOLUME_PRICE)] = "volume < 1.000 t: preço pouco representativo"
outlier = (cx.volume_t >= MIN_VOLUME_PRICE) & ((price < 0.4 * median13) | (price > 2.5 * median13))
obs[outlier] = "preço fora do padrão: possível erro de registro"
cx["obs_preco"] = obs
cx.loc[cx.obs_preco != "", "preco_usd_t"] = np.nan
cx["preco_usd_t"] = cx.preco_usd_t.round(1)
cx["data"] = pd.to_datetime(dict(year=cx.ano, month=cx.mes, day=1)).dt.date
cx.rename(columns={"uf": "uf_importador"})[
    ["data", "ano", "mes", "uf_importador", "nivel", "sh", "grupo", "volume_t", "valor_fob_usd", "preco_usd_t", "obs_preco"]
].to_csv(ANA / "comexstat_fertilizantes_mensal.csv", index=False)

# RS, four fertilizer groups (organic 3101 excluded), with BRL value at the month's exchange rate
rs = cx_raw[(cx_raw.uf == "RS") & (cx_raw.sh.isin(GROUPS))].merge(fx, on=["ano", "mes"], how="left")
rs["valor_fob_brl"] = rs.valor_fob_usd * rs.cambio_venda

# ---------------------------------------------------------------- 2. fertilizer dimension and facts
pd.DataFrame({"sh": list(GROUPS), "grupo": list(GROUPS.values()), "grupo_ordem": range(1, 5)}) \
    .to_csv(PBI / "dim_fertilizante.csv", index=False)

win = rs[rs.mes.between(*PURCHASE_WINDOW) & rs.ano.between(2000, 2025)]
fato = (win.groupby(["ano", "sh"], as_index=False)[["volume_t", "valor_fob_usd", "valor_fob_brl"]].sum()
        .rename(columns={"ano": "ano_chegada"}).round(0))
fato.to_csv(PBI / "fato_insumo_grupo_ano.csv", index=False)

cal_years = rs[rs.ano.between(*SEASONALITY_YEARS)]
cal_years.groupby(["sh", "mes"], as_index=False).volume_t.sum().to_csv(PBI / "calendario_grupo.csv", index=False)

# ---------------------------------------------------------------- 3. soybean yield deviation x ENSO at purchase time
soja = yld[["mesorregiao", "ano", "rendimento_kg_ha", "tendencia_kg_ha", "desvio_pct"]].rename(columns={"ano": "ano_safra"})
soja.insert(0, "cultura", "Soja")
soja["oni_jas_ano_anterior"] = soja.ano_safra.map(lambda a: oni_jas.get(a - 1))
soja["fase_enso_na_compra"] = enso_phase(soja.oni_jas_ano_anterior)
soja["faixa_quebra"] = pd.cut(soja.desvio_pct, [-999, -30, -20, -10, 999],
                              labels=["Quebra > 30%", "Quebra 20–30%", "Quebra 10–20%", "Normal ou acima"])
soja.to_csv(PBI / "fato_quebra_soja_enso.csv", index=False)

rows = []
for meso, g in soja.groupby("mesorregiao"):
    ln, other = g[g.fase_enso_na_compra == "La Niña"], g[g.fase_enso_na_compra != "La Niña"]
    worst = g.loc[g.desvio_pct.idxmin()]
    rows.append({"mesorregiao": meso, "anos": len(g),
                 "prob_quebra_10": round((g.desvio_pct < -10).mean() * 100),
                 "prob_quebra_20": round((g.desvio_pct < -20).mean() * 100),
                 "prob_quebra_30": round((g.desvio_pct < -30).mean() * 100),
                 "prob_quebra_20_la_nina": round((ln.desvio_pct < -20).mean() * 100),
                 "prob_quebra_20_outros": round((other.desvio_pct < -20).mean() * 100),
                 "anos_la_nina": len(ln), "pior_desvio_pct": worst.desvio_pct, "pior_ano": int(worst.ano_safra)})
pd.DataFrame(rows).sort_values("prob_quebra_20", ascending=False) \
    .to_csv(PBI / "resumo_risco_mesorregiao.csv", index=False)

# ---------------------------------------------------------------- 4. year dimension: arrival year -> crop it supplies
state_dev = soja[soja.mesorregiao == STATE].set_index("ano_safra").desvio_pct
soy_price = (pam.set_index("ano").valor_mil_reais * 1000 / (pam.set_index("ano").producao_t / 0.06)).round(2)  # BRL per 60 kg bag
year = fato.groupby("ano_chegada", as_index=False)[["volume_t", "valor_fob_usd"]].sum()
year["ano_safra_abastecida"] = year.ano_chegada + 1
year["preco_medio_usd_t"] = (year.valor_fob_usd / year.volume_t).round(0)
fxw = fx[fx.mes.between(*PURCHASE_WINDOW)].groupby("ano").cambio_venda.mean().round(3)
year["cambio_jul_nov"] = year.ano_chegada.map(fxw)
year["preco_soja_rs_saca"] = year.ano_chegada.map(soy_price)
year["desvio_soja_rs_pct"] = year.ano_safra_abastecida.map(state_dev)
year[["ano_chegada", "ano_safra_abastecida", "volume_t", "valor_fob_usd", "preco_medio_usd_t",
      "cambio_jul_nov", "preco_soja_rs_saca", "desvio_soja_rs_pct"]].to_csv(PBI / "custo_insumo_x_quebra.csv", index=False)

# ---------------------------------------------------------------- 5. arrival calendar (all groups) x soybean cycle
c = cal_years.groupby("mes").volume_t.sum()
t = cal_years.groupby(["ano", "mes"])[["valor_fob_usd", "volume_t"]].sum().reset_index()
t["p"] = t.valor_fob_usd / t.volume_t
t["idx"] = t.p / t.groupby("ano").p.transform("mean") * 100
phase = {1: "Desenvolvimento / enchimento de grãos", 2: "Desenvolvimento / enchimento de grãos", 3: "Colheita",
         4: "Colheita", 5: "Colheita", 6: "Entressafra", 7: "Entressafra", 8: "Entressafra", 9: "Entressafra",
         10: "Plantio", 11: "Plantio", 12: "Plantio / desenvolvimento"}
cal = pd.DataFrame({"mes": range(1, 13),
                    "pct_volume_importado": (c / c.sum() * 100).round(1).values,
                    "indice_preco_mes": t.groupby("mes").idx.median().round(1).values})
cal["fase_soja_rs"] = cal.mes.map(phase)
cal["quebra_ja_visivel"] = cal.mes.isin([1, 2, 3, 4])
cal.to_csv(PBI / "calendario_compra_x_safra.csv", index=False)

# ---------------------------------------------------------------- 6. price seasonality by fertilizer group
rows = []
for sh, name in GROUPS.items():
    x = rs[(rs.sh == sh) & rs.ano.between(*SEASONALITY_YEARS) & (rs.volume_t >= MIN_VOLUME_SEASONALITY)].copy()
    x["p"] = x.valor_fob_usd / x.volume_t
    x["idx"] = x.p / x.groupby("ano").p.transform("median") * 100
    for m, g in x.groupby("mes"):
        rows.append({"grupo": name, "grupo_ordem": list(GROUPS).index(sh) + 1, "mes": m, "mes_nome": MONTHS[m - 1],
                     "indice_preco_mediano": round(g.idx.median(), 1),
                     "pct_anos_abaixo_media": round((g.idx < 100).mean() * 100), "n_anos": len(g)})
pd.DataFrame(rows).to_csv(PBI / "sazonalidade_preco_grupo.csv", index=False)

# ---------------------------------------------------------------- 7. ENSO at purchase time x input price (analysis only)
e = win.groupby("ano")[["valor_fob_usd", "volume_t"]].sum()
e["preco_medio_usd_t"] = (e.valor_fob_usd / e.volume_t).round(0)
e["var_preco_pct"] = (e.preco_medio_usd_t.pct_change() * 100).round(1)
e["oni_jas"] = oni_jas
e["fase_enso"] = enso_phase(e.oni_jas)
e.loc[2001:2025].reset_index().rename(columns={"ano": "ano_chegada"}) \
    .to_csv(ANA / "enso_x_preco_insumo.csv", index=False)

print("tables written to", PBI, "and", ANA)
