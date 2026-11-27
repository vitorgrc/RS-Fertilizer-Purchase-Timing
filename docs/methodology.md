# Methodology

## 1. Fertilizer imports
- **Source:** Comex Stat API (MDIC), imports, NCM chapter 31 ("Adubos (fertilizantes)"), monthly, by SH4 heading:
  3101 organic, 3102 nitrogen (N), 3103 phosphate (P), 3104 potash (K), 3105 compound and mixed (NPK, MAP, DAP).
- **Scopes:** importers whose tax domicile is Rio Grande do Sul (`uf = RS`) and Brazil (`uf = BR`). The state filter refers to the importer, not to where the fertilizer is applied.
- **Organic fertilizers (3101)** are kept in the monthly series but left out of the dashboard groups: they are 0.04% of RS volume.
- **Unit price** = FOB value ÷ volume (US$/t), always as a ratio of sums. Averaging monthly prices would give small months the same weight as large ones.
- **Price flags** (`data/analysis/comexstat_fertilizantes_mensal.csv`, column `obs_preco`):
  - no imports in the month → volume 0, no price;
  - volume below 1,000 t → price not shown (a single small shipment can distort it);
  - price below 40% or above 250% of the 13-month centred rolling median of the same series → flagged as a likely registration error (5 months, e.g. Brazil, nitrogen, Aug/2003 at US$ 14/t).

## 2. Arrival window and the crop it supplies
Fertilizer arriving **July–November of year *t*** is linked to the soybean crop **harvested in *t*+1** (planted Oct–Dec of *t*), labelled season "*t*/*t*+1" in the dashboard (e.g. 21/22).
- July is the start because imports before it mostly supply winter wheat (planted May–July).
- November is the end because planting runs October–December and the input must reach the farm before it.
- The window also contains maize and rice inputs, so the link to soybean is a timing association, not an allocation of costs.

Sensitivity (price, all types, RS):

| Window | 2020 | 2021 | 2022 | 2021 vs 2020 | 2022 vs 2020 |
|---|---|---|---|---|---|
| Jul–Nov | 231 | 436 | 719 | +89% | +211% |
| Jun–Dec | 233 | 437 | 736 | +88% | +216% |
| Full year | 234 | 403 | 716 | +72% | +206% |

## 3. Soybean yield risk
From [RS-Crop-Yield-Risk](https://github.com/vitorgrc/RS-Crop-Yield-Risk): area-weighted yield by mesoregion, a **Theil–Sen** trend fitted on 2000–2025 and `deviation (%) = (yield ÷ trend − 1) × 100`.
- **Probability of a shortfall** = share of the 26 seasons with deviation below −10%, −20% or −30%.
- **Yield vs trend in bags** = (yield − trend) ÷ 60, in 60 kg bags per hectare.

## 4. ENSO
- **ONI** (NOAA CPC): 3-month running mean of sea-surface temperature anomalies in the Niño 3.4 region.
- **Value at purchase time** = the JAS (July–September) season of the arrival year. La Niña if ONI ≤ −0.5, El Niño if ≥ +0.5, otherwise neutral.
- **Results:** the correlation between ONI at purchase time and the state's soybean deviation is 0.12. With La Niña at purchase time the share of seasons below −20% rises from 24% to 40% in the state (60% vs 29% in Sudoeste), but on only 5 seasons, and the worst season in the series (2005, −69%) had no La Niña. Treated as an alert, not a forecast.

## 5. Price seasonality by fertilizer type
For each group, months with at least 5,000 t in 2010–2025:
1. index = monthly price ÷ median monthly price of the same year × 100;
2. the dashboard shows the **median index** of each month across years, minus 100 (e.g. −6%);
3. `pct_anos_abaixo_media` = share of years in which that month was below the year's median.

Phosphates (3103) have few years with relevant volume in February–March, so their seasonality is less reliable.

## 6. Exchange ratio (bags of soybean per tonne of fertilizer)
- **Fertilizer in BRL** = Σ (monthly FOB value × that month's average USD/BRL selling rate, BCB SGS 3698), Jul–Nov.
- **Soybean price per bag** = RS production value ÷ output × 0.06, from IBGE PAM, for the arrival year (the price environment in which the purchase is made). Nominal.
- **Exchange ratio** = (fertilizer BRL ÷ volume) ÷ soybean price per bag.
- **Reference average** = mean of the yearly ratios, 2015–2024.

## 7. Checks
- `code/05_build_tables.py` regenerates every published table from `data/raw/`.
- RS and Brazil totals of chapter 31 equal the sum of their SH4 headings by construction; RS volumes were compared with an earlier extraction (differences ≤ 0.1 thousand t, i.e. rounding).

## 8. Limitations
- FOB import price excludes freight, port costs, taxes and dealer margin, so the level differs from the farm-gate price.
- The month is the import registration date; contracts are closed earlier.
- The importer's state is not the state of use.
- The Jul–Nov window includes other summer crops.
- Few La Niña / El Niño seasons; conditional statistics are indicative. Correlation is not causation.
- Soybean price is an annual average; within-year timing of sales is not captured.
