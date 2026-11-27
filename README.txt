# Soybean Input Purchasing in Rio Grande do Sul: Strategies Based on Past Yield Losses.



A public-data study for **fertilizer buyers** in Rio Grande do Sul (Brazil). It crosses three things that are usually analysed separately: **when** fertilizer arrives in the state, **how much** it cost, and **how often** the soybean crop it supplies falls short of expectations. The result is a one-page Power BI dashboard with slicers by fertilizer type, crop season and region.

This project extends [RS-Crop-Yield-Risk](https://github.com/vitorgrc/RS-Crop-Yield-Risk), which built the yield-deviation series used here.

> **Main finding:** the purchase decision is made before the risk is visible. About **64% of the fertilizer arrives between June and November**, while soybean losses only show up in January–March, and **1 in 4 seasons loses more than 20%** of expected yield. Climate indices give little warning at purchase time, so the useful levers are *when* to buy each product and *how many bags of soybean* a tonne of fertilizer costs, not the price in dollars alone.

![Dashboard](images/dashboard.png)

## Key results

| Metric | Value |
|---|---|
| Share of RS fertilizer imports arriving Jun–Nov (2010–2025) | 64% (only 20% arrives Jan–Apr, when losses become visible) |
| Soybean seasons more than 20% below trend, RS (2000–2025) | 27% of years; Sudoeste 35%, Nordeste and Metropolitana 19% |
| Seasons more than 30% below trend | 4 of the last 6 (2020, 2022, 2023, 2025) |
| Correlation, ONI at purchase time (Jul–Sep) vs soybean deviation, RS | 0.12 (no useful linear signal) |
| Fertilizer price on arrival, Jul–Nov (FOB, all types) | US$ 231/t (2020) → 436 (2021, +89%) → 719 (2022) |
| Exchange ratio, bags of soybean per tonne of fertilizer | 14.7 in 2021/22 (below the 15.8 average) and 20.2 in 2022/23 |
| Cheapest months by fertilizer type (median, 2010–2025) | Compound NPK/MAP/DAP: Dec–Mar (−6% to −8%); nitrogen: July (below average in 88% of years); nitrogen peaks in November (+10%) |
| Price change on arrival in La Niña years (ONI Jul–Sep ≤ −0.5) | higher than the year before in 4 of 4 years (+7% to +65%) |

## Business question

*When soybean yields in Rio Grande do Sul fall short, how exposed is the fertilizer buyer, and what in the public data can guide when and how to buy?*

## Data

| Source | What | Notes |
|---|---|---|
| Comex Stat (MDIC), Comex Stat API | Monthly fertilizer imports, NCM chapter 31, by SH4 heading: volume (kg) and FOB value (US$) | Two scopes: importers based in RS, and Brazil. "State" is the importer's tax domicile, not where the fertilizer is used |
| NOAA Climate Prediction Center | Oceanic Niño Index (ONI), 3-month running mean | Official ENSO indicator |
| Central Bank of Brazil, SGS series 3698 | Monthly average USD/BRL selling rate | Converts FOB values to BRL month by month |
| [RS-Crop-Yield-Risk](https://github.com/vitorgrc/RS-Crop-Yield-Risk) (IBGE PAM) | Soybean yield, Theil–Sen trend and deviation by mesoregion; RS output and production value | Price received per bag = production value ÷ output, per 60 kg |

## Methodology

1. **Arrival window.** Fertilizer arriving **July to November** is treated as the input of the summer crop planted October–December (soybean, but also maize and rice). Imports before July mostly serve winter wheat. The conclusions hold with June–December or the full year (`docs/methodology.md`).
2. **Unit price.** FOB value ÷ volume, always as a ratio of sums (never an average of monthly prices). Months under 1,000 t are not priced, and five months with prices far from the 13-month rolling median are flagged as likely registration errors.
3. **Crop risk.** Soybean yield deviation from a robust Theil–Sen trend, from the companion project. Probability of a shortfall = share of seasons below −10%, −20% or −30%.
4. **ENSO at purchase time.** ONI for July–September of the arrival year; La Niña ≤ −0.5, El Niño ≥ +0.5.
5. **Price seasonality.** For each fertilizer group and year, the monthly price divided by that year's median; the dashboard shows the median across 2010–2025 and the share of years in which the month was below the annual median.
6. **Exchange ratio.** (FOB value in BRL ÷ volume) ÷ soybean price per bag in the arrival year = bags of soybean needed to pay for one tonne of fertilizer.

Details: [`docs/methodology.md`](docs/methodology.md).

## Dashboard

One page, in Portuguese (the audience is Brazilian buyers), dark-green theme with a soybean-field background.

| Element | Purpose |
|---|---|
| **Slicers** | Region, crop season and fertilizer type |
| **Cards** | Fertilizer cost (US$/t), exchange ratio (bags/t) and yield vs trend (bags/ha) for the selected season, each with its comparison |
| **Arrival calendar** | Share of imports per month against the soybean cycle; months in which losses are already visible in red |
| **Risk by region** | Probability of a shortfall above 20% for each region |
| **Price × next crop** | Two aligned charts: price on arrival (Jul–Nov) and the deviation of the crop that fertilizer supplied |
| **Price seasonality matrix** | When each fertilizer type usually arrives cheaper or more expensive |

DAX measures, relationships and slicer interactions: [`docs/power_bi_measures.md`](docs/power_bi_measures.md). Theme and background: [`dashboard/`](dashboard/).

## A reading example: the 2021/22 season

Fertilizer that arrived in July–November 2021 cost 89% more in dollars than a year earlier, and the 2022 soybean crop then came in 48% below trend (−23 bags/ha in the state, −29 in Noroeste). Seen in dollars, it looks like a double hit. Seen in bags of soybean, the input was **not** expensive: soybean prices had almost doubled, so a tonne cost 14.7 bags, below the 15.8 average. The worst moment to buy was the following year: in 2022 fertilizer peaked at US$ 719/t while soybean prices rose much less, pushing the ratio to 20.2 bags per tonne before another failed crop (−35%). The buyer's decision variable is the exchange ratio, not the dollar price.

## Limitations

- **FOB import price, not farm-gate price:** it excludes freight, port costs, taxes and dealer margin. It is useful to compare years and products, not as a counter price.
- **The month is the import registration date,** not the purchase date; contracts are closed earlier.
- **Comex Stat "state" is the importer's tax domicile;** part of what enters through Rio Grande may serve other states.
- **The Jul–Nov window** also includes maize and rice inputs; the link to soybean is a timing association.
- **Soybean price is the annual average received by producers** (IBGE PAM), nominal.
- **Only 4–5 La Niña years in the window:** conditional statistics are indicative, not robust estimates. Correlation is not causation.
- **The seasonality pattern can change** if the global fertilizer market changes.

## Repository structure

```
├── code/                  numbered scripts (see below)
├── data/
│   ├── raw/               Comex Stat, ONI, exchange rate and soybean inputs as collected
│   ├── powerbi/           tables loaded by the dashboard
│   └── analysis/          supporting tables (full monthly import series with price flags, ENSO x price)
├── dashboard/             Power BI file, theme and page background
├── docs/                  methodology, data dictionary, DAX measures
└── images/                dashboard screenshot
```

## How to reproduce

```bash
pip install -r requirements.txt
python code/01_collect_comexstat.py       # Comex Stat API -> data/raw/comexstat_fertilizantes_raw.csv
python code/02_collect_oni.py             # NOAA ONI -> data/raw/oni_noaa.csv
python code/03_collect_exchange_rate.py   # BCB SGS 3698 -> data/raw/cambio_bcb_3698.csv
python code/04_collect_yield_inputs.py    # soybean series from RS-Crop-Yield-Risk
python code/05_build_tables.py            # every table in data/powerbi and data/analysis
```

`05_build_tables.py` regenerates the published tables exactly from the files in `data/raw/`. Steps 01–04 download the latest release of each source, so recent months may change when the sources revise their data. Raw files were collected in November 2026. Column names are in Portuguese to match the Power BI model; the [data dictionary](docs/data_dictionary.md) explains each one.

## Tools

Python (pandas, NumPy), Power BI (DAX, dynamic cards, slicer interactions, conditional formatting, field-value colors), Comex Stat, BCB SGS and NOAA data, Git.

## Sources and attribution

- Ministério do Desenvolvimento, Indústria, Comércio e Serviços (MDIC), Comex Stat: https://comexstat.mdic.gov.br
- NOAA Climate Prediction Center, Oceanic Niño Index: https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt
- Banco Central do Brasil, SGS, série 3698: https://www3.bcb.gov.br/sgspub
- IBGE, Pesquisa Agrícola Municipal (PAM), tabela 5457, via [RS-Crop-Yield-Risk](https://github.com/vitorgrc/RS-Crop-Yield-Risk)

## Author

Vitor Garcia — [GitHub](https://github.com/vitorgrc) · [Medium](https://medium.com/@vitor.grc89)

Code is released under the MIT License. Data belong to their respective sources.

