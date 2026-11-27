# Data dictionary

Column names are in Portuguese because they match the Power BI model. *Soja* = soybean; *adubo / fertilizante* = fertilizer; *safra* = crop season; *mesorregião* = IBGE mesoregion.
**Origin:** *Extracted* = as published by the source. *Calculated* = built in this project.

## `data/raw/`

| File | Content | Origin |
|---|---|---|
| `comexstat_fertilizantes_raw.csv` | `ano`, `mes`, `uf` (RS or BR), `sh` (SH4 heading), `volume_t`, `valor_fob_usd`; only months with imports | Extracted, Comex Stat API |
| `oni_noaa.csv` | `ano`, `trimestre` (3-month season, e.g. JAS), `oni` (°C anomaly) | Extracted, NOAA CPC |
| `cambio_bcb_3698.csv` | `ano`, `mes`, `cambio_venda` (BRL per USD, monthly average) | Extracted, BCB SGS 3698 |
| `soja_rendimento_regiao.csv` | Soybean yield, trend and deviation by mesoregion, 2000–2025 | From RS-Crop-Yield-Risk |
| `soja_rs_producao_valor.csv` | RS soybean output (t) and production value (thousand BRL) by year | From RS-Crop-Yield-Risk (IBGE PAM) |

## `data/powerbi/` — tables loaded by the dashboard

### `dim_fertilizante.csv` (4 rows)
| Column | Type | Description |
|---|---|---|
| `sh` | integer | SH4 heading: 3102 N, 3103 P, 3104 K, 3105 compounds |
| `grupo` | text | Fertilizer group name |
| `grupo_ordem` | integer | Sort order for `grupo` |

### `fato_insumo_grupo_ano.csv` (one row per arrival year and group, 2000–2025)
| Column | Type | Description | Origin |
|---|---|---|---|
| `ano_chegada` | integer | Year of arrival (registration) | Extracted |
| `sh` | integer | SH4 heading | Extracted |
| `volume_t` | number | Tonnes imported by RS importers, Jul–Nov | Calculated (sum) |
| `valor_fob_usd` | number | FOB value, US$, Jul–Nov | Calculated (sum) |
| `valor_fob_brl` | number | Σ monthly FOB × monthly USD/BRL rate | Calculated |

### `calendario_grupo.csv` (48 rows)
| Column | Type | Description |
|---|---|---|
| `sh`, `mes` | integer | SH4 heading and month |
| `volume_t` | number | Tonnes imported by RS in that month, summed over 2010–2025 |

### `calendario_compra_x_safra.csv` (12 rows, month dimension)
| Column | Type | Description |
|---|---|---|
| `mes` | integer | Month 1–12 |
| `pct_volume_importado` | number | Share of the month in RS imports, all groups, 2010–2025 (%) |
| `indice_preco_mes` | number | Median of (monthly price ÷ mean price of the year × 100), all groups |
| `fase_soja_rs` | text | Approximate soybean phase in RS |
| `quebra_ja_visivel` | boolean | True for Jan–Apr, when summer-crop losses are already visible |

Calculated in Power BI: `Mes Nome`, `Fase Soja`, `Fase Ordem` (see `power_bi_measures.md`).

### `custo_insumo_x_quebra.csv` (one row per arrival year, year dimension)
| Column | Type | Description |
|---|---|---|
| `ano_chegada` | integer | Arrival year *t* |
| `ano_safra_abastecida` | integer | Harvest year of the crop it supplies (*t* + 1) |
| `volume_t`, `valor_fob_usd` | number | Jul–Nov totals, all four groups |
| `preco_medio_usd_t` | number | `valor_fob_usd ÷ volume_t` |
| `cambio_jul_nov` | number | Mean USD/BRL rate, Jul–Nov |
| `preco_soja_rs_saca` | number | Soybean price received in RS, BRL per 60 kg bag (production value ÷ output × 0.06) |
| `desvio_soja_rs_pct` | number | Deviation of the supplied crop from trend, RS (%) |

Calculated in Power BI: `Rotulo Eixo` (e.g. "21/22").

### `fato_quebra_soja_enso.csv` (one row per mesoregion and season, 2000–2025)
| Column | Type | Description |
|---|---|---|
| `cultura` | text | Always "Soja" |
| `mesorregiao` | text | 7 mesoregions plus "Rio Grande do Sul (total)" |
| `ano_safra` | integer | Harvest year |
| `rendimento_kg_ha`, `tendencia_kg_ha` | number | Observed yield and Theil–Sen trend |
| `desvio_pct` | number | Yield ÷ trend − 1, in % |
| `oni_jas_ano_anterior` | number | ONI in Jul–Sep of the previous year (purchase time) |
| `fase_enso_na_compra` | text | La Niña / Neutro / El Niño |
| `faixa_quebra` | text | Deviation band |

### `resumo_risco_mesorregiao.csv` (8 rows)
| Column | Description |
|---|---|
| `prob_quebra_10`, `_20`, `_30` | % of the 26 seasons with deviation below −10%, −20%, −30% |
| `prob_quebra_20_la_nina`, `prob_quebra_20_outros` | Same for seasons with and without La Niña at purchase time |
| `anos_la_nina` | Number of La Niña seasons (5) |
| `pior_desvio_pct`, `pior_ano` | Worst deviation and its season |

### `sazonalidade_preco_grupo.csv` (48 rows)
| Column | Description |
|---|---|
| `grupo`, `grupo_ordem`, `mes`, `mes_nome` | Group and month |
| `indice_preco_mediano` | Median across 2010–2025 of (monthly price ÷ median price of that year × 100) |
| `pct_anos_abaixo_media` | % of years in which the month was below the year's median |
| `n_anos` | Years with at least 5,000 t in that month |

## `data/analysis/` — supporting tables (not loaded by the dashboard)

| File | Content |
|---|---|
| `comexstat_fertilizantes_mensal.csv` | Complete monthly grid 1997–2026 for RS and Brazil, SH4 headings plus chapter total, with `preco_usd_t` and `obs_preco` (price flags) |
| `enso_x_preco_insumo.csv` | Jul–Nov price by arrival year, change vs previous year, ONI JAS and ENSO phase |
