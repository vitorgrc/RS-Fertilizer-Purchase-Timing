# Power BI model: relationships, columns and DAX measures

All measures live in an empty table called `_Medidas`.

## Relationships (all 1:*, single direction)

| One side | Many side |
|---|---|
| `dim_fertilizante[sh]` | `fato_insumo_grupo_ano[sh]` |
| `dim_fertilizante[sh]` | `calendario_grupo[sh]` |
| `custo_insumo_x_quebra[ano_chegada]` | `fato_insumo_grupo_ano[ano_chegada]` |
| `custo_insumo_x_quebra[ano_safra_abastecida]` | `fato_quebra_soja_enso[ano_safra]` |
| `calendario_compra_x_safra[mes]` | `calendario_grupo[mes]` |

`resumo_risco_mesorregiao` and `sazonalidade_preco_grupo` stand alone: they are historical summaries and do not react to slicers.

Data types matter: year, month and `sh` columns must be **whole numbers** on both sides of each relationship (a text year breaks the relationships and the comparisons in the measures).

## Calculated columns

```dax
-- calendario_compra_x_safra (sort Mes Nome by mes)
Mes Nome =
SWITCH ( calendario_compra_x_safra[mes],
    1,"jan", 2,"fev", 3,"mar", 4,"abr", 5,"mai", 6,"jun",
    7,"jul", 8,"ago", 9,"set", 10,"out", 11,"nov", 12,"dez" )

-- calendario_compra_x_safra (sort Fase Soja by Fase Ordem)
Fase Soja =
SWITCH ( TRUE (),
    calendario_compra_x_safra[mes] <= 2, "Enchimento",
    calendario_compra_x_safra[mes] <= 5, "Colheita",
    calendario_compra_x_safra[mes] <= 9, "Entressafra",
    "Plantio" )

Fase Ordem =
SWITCH ( calendario_compra_x_safra[Fase Soja],
    "Enchimento", 1, "Colheita", 2, "Entressafra", 3, "Plantio", 4 )

-- custo_insumo_x_quebra (sort Rotulo Eixo by ano_chegada) -> "21/22"
Rotulo Eixo =
RIGHT ( FORMAT ( custo_insumo_x_quebra[ano_chegada], "0" ), 2 ) & "/"
    & RIGHT ( FORMAT ( custo_insumo_x_quebra[ano_safra_abastecida], "0" ), 2 )
```

## Selection helpers

```dax
Ano Chegada Sel = SELECTEDVALUE ( custo_insumo_x_quebra[ano_chegada], 2024 )

Rotulo Safra Sel =
VAR _a = [Ano Chegada Sel]
RETURN RIGHT ( FORMAT ( _a, "0" ), 2 ) & "/" & RIGHT ( FORMAT ( _a + 1, "0" ), 2 )

Fertilizante Sel = SELECTEDVALUE ( dim_fertilizante[grupo], "Todos os fertilizantes" )

Mesorregiao Selecionada =
SELECTEDVALUE ( fato_quebra_soja_enso[mesorregiao], "Rio Grande do Sul (total)" )
```

## Card 1: fertilizer cost (US$/t)

```dax
Preco Medio Jul Nov =
DIVIDE ( SUM ( fato_insumo_grupo_ano[valor_fob_usd] ), SUM ( fato_insumo_grupo_ano[volume_t] ) )

Preco Adubo Sel =
VAR _a = [Ano Chegada Sel]
RETURN CALCULATE ( [Preco Medio Jul Nov],
    REMOVEFILTERS ( custo_insumo_x_quebra ), custo_insumo_x_quebra[ano_chegada] = _a )

Preco Adubo Ano Ant =
VAR _a = [Ano Chegada Sel] - 1
RETURN CALCULATE ( [Preco Medio Jul Nov],
    REMOVEFILTERS ( custo_insumo_x_quebra ), custo_insumo_x_quebra[ano_chegada] = _a )

Cartao Preco Adubo = "US$ " & FORMAT ( [Preco Adubo Sel], "#,0" ) & "/t"

Subtitulo Preco Adubo =
[Fertilizante Sel] & " · safra " & [Rotulo Safra Sel] & " · "
    & FORMAT ( DIVIDE ( [Preco Adubo Sel], [Preco Adubo Ano Ant] ) - 1, "+0%;-0%" )
    & " vs. safra anterior"

Cor Preco Adubo =
VAR _media = CALCULATE ( [Preco Medio Jul Nov], REMOVEFILTERS ( custo_insumo_x_quebra ),
    custo_insumo_x_quebra[ano_chegada] >= 2015, custo_insumo_x_quebra[ano_chegada] <= 2024 )
RETURN IF ( [Preco Adubo Sel] > _media * 1.2, "#E8573D", "#F2F7EE" )
```

## Card 2: exchange ratio (bags of soybean per tonne)

```dax
Relacao Troca =
DIVIDE (
    DIVIDE ( SUM ( fato_insumo_grupo_ano[valor_fob_brl] ), SUM ( fato_insumo_grupo_ano[volume_t] ) ),
    MAX ( custo_insumo_x_quebra[preco_soja_rs_saca] ) )

Relacao Troca Sel =
VAR _a = [Ano Chegada Sel]
RETURN CALCULATE ( [Relacao Troca],
    REMOVEFILTERS ( custo_insumo_x_quebra ), custo_insumo_x_quebra[ano_chegada] = _a )

Relacao Troca Media =
CALCULATE (
    AVERAGEX ( VALUES ( custo_insumo_x_quebra[ano_chegada] ), [Relacao Troca] ),
    REMOVEFILTERS ( custo_insumo_x_quebra ),
    custo_insumo_x_quebra[ano_chegada] >= 2015, custo_insumo_x_quebra[ano_chegada] <= 2024 )

Cartao Relacao Troca = FORMAT ( [Relacao Troca Sel], "0.0" ) & " sacas por tonelada"

Subtitulo Relacao Troca =
[Fertilizante Sel] & " · safra " & [Rotulo Safra Sel]
    & " · média 15/16–24/25: " & FORMAT ( [Relacao Troca Media], "0.0" ) & " sc/t"

Cor Relacao Troca =
IF ( [Relacao Troca Sel] > [Relacao Troca Media] * 1.15, "#E8573D", "#F2F7EE" )
```

## Card 3: yield vs trend (bags/ha)

```dax
Dif Sacas Ha Sel =
VAR _s = [Ano Chegada Sel] + 1
VAR _meso = [Mesorregiao Selecionada]
RETURN CALCULATE (
    DIVIDE ( SUM ( fato_quebra_soja_enso[rendimento_kg_ha] ) - SUM ( fato_quebra_soja_enso[tendencia_kg_ha] ), 60 ),
    REMOVEFILTERS ( custo_insumo_x_quebra ),
    fato_quebra_soja_enso[ano_safra] = _s, fato_quebra_soja_enso[mesorregiao] = _meso )

Rendimento Sacas Sel =
VAR _s = [Ano Chegada Sel] + 1
VAR _meso = [Mesorregiao Selecionada]
RETURN CALCULATE ( DIVIDE ( SUM ( fato_quebra_soja_enso[rendimento_kg_ha] ), 60 ),
    REMOVEFILTERS ( custo_insumo_x_quebra ),
    fato_quebra_soja_enso[ano_safra] = _s, fato_quebra_soja_enso[mesorregiao] = _meso )

Cartao Sacas Ha = FORMAT ( [Dif Sacas Ha Sel], "+0.0;-0.0" ) & " sc/ha vs. tendência"

Subtitulo Sacas Ha =
[Mesorregiao Selecionada] & " · safra " & [Rotulo Safra Sel]
    & " · colhido: " & FORMAT ( [Rendimento Sacas Sel], "0" ) & " sc/ha"

Cor Sacas Ha = IF ( [Dif Sacas Ha Sel] < 0, "#E8573D", "#8FD16B" )
```

## Arrival calendar

```dax
Pct Volume Mes =
DIVIDE ( SUM ( calendario_grupo[volume_t] ),
    CALCULATE ( SUM ( calendario_grupo[volume_t] ), REMOVEFILTERS ( calendario_compra_x_safra ) ) )

Cor Mes Calendario =
IF ( SELECTEDVALUE ( calendario_compra_x_safra[quebra_ja_visivel] ) = TRUE (), "#E8573D", "#4E9A44" )
```
X axis: `Fase Soja` + `Mes Nome` (expanded one level, labels not concatenated).

## Risk by region

```dax
Prob Quebra 20 Resumo = DIVIDE ( AVERAGE ( resumo_risco_mesorregiao[prob_quebra_20] ), 100 )
Prob Quebra 20 La Nina = DIVIDE ( AVERAGE ( resumo_risco_mesorregiao[prob_quebra_20_la_nina] ), 100 )
Cor Risco = IF ( [Prob Quebra 20 Resumo] >= 0.30, "#E8573D", "#C98B5B" )
```
Visual filter: `mesorregiao` ≠ "Rio Grande do Sul (total)".

## Price on arrival × next crop (two aligned column charts)

```dax
Cor Preco =
VAR _media = CALCULATE ( [Preco Medio Jul Nov], REMOVEFILTERS ( custo_insumo_x_quebra ),
    custo_insumo_x_quebra[ano_chegada] >= 2015, custo_insumo_x_quebra[ano_chegada] <= 2024 )
RETURN IF ( [Preco Medio Jul Nov] > _media * 1.2, "#F2B93B", "#A9C3A5" )

Desvio Safra Seguinte =
VAR _meso = [Mesorregiao Selecionada]
VAR _razao = CALCULATE (
    DIVIDE ( SUM ( fato_quebra_soja_enso[rendimento_kg_ha] ), SUM ( fato_quebra_soja_enso[tendencia_kg_ha] ) ),
    fato_quebra_soja_enso[mesorregiao] = _meso )
RETURN IF ( NOT ISBLANK ( _razao ), _razao - 1 )

Cor Coluna Insumo =
VAR _d = [Desvio Safra Seguinte]
RETURN SWITCH ( TRUE (), ISBLANK ( _d ), "#A9C3A5", _d < -0.20, "#E8573D", _d < 0, "#F2B93B", "#8FD16B" )
```
Both charts: X axis `custo_insumo_x_quebra[Rotulo Eixo]`, visual filter `ano_chegada` 2015–2024, same position and width; X-axis labels shown on one chart only. Format string of `Desvio Safra Seguinte`: `+0%;-0%;0%`.

## Price seasonality matrix

```dax
Desvio Preco Mes =
ROUND ( DIVIDE ( AVERAGE ( sazonalidade_preco_grupo[indice_preco_mediano] ), 100 ) - 1, 2 )
```
Rows `grupo` (sorted by `grupo_ordem`), columns `mes_nome` (sorted by `mes`). Format `+0%;-0%;0%`. Background gradient: −0.10 `#8FD16B` (cheaper), 0 `#1F4D2B`, +0.10 `#E8573D` (more expensive).

## Slicer interactions (Format → Edit interactions)

| Slicer | Field | Affects | Set to "None" |
|---|---|---|---|
| Fertilizer | `dim_fertilizante[grupo]` | cards 1–2, calendar, price chart | card 3, deviation chart, risk, matrix |
| Season | `custo_insumo_x_quebra[Rotulo Eixo]` (2015–2024) | the three cards | every chart |
| Region | `fato_quebra_soja_enso[mesorregiao]` | card 3, deviation chart | everything else |
