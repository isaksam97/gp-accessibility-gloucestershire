# GP Surgery Accessibility & Future Demand — Gloucestershire

*A geospatial + data science analysis using only open public data.*

---

## Summary

This project maps how far each neighbourhood in Gloucestershire is from its nearest GP surgery, tests whether poor access is linked to deprivation, and predicts which areas will face the most pressure on GP services as their populations grow.

**Key findings**
- **28.8%** of neighbourhoods are more than **2 km** from their nearest GP surgery.
- GP access and deprivation show **no strong link** in Gloucestershire (r = **-0.07**) — unlike many urban areas, poor GP access here isn't concentrated in the most deprived neighbourhoods. A genuine, honestly-reported null result rather than a forced conclusion.
- The **10 neighbourhoods most at risk** of future strain are identified by combining current access with projected population growth (see `results_pressure_scores.csv`) — the top-ranked neighbourhood is 12.6 km from its nearest GP with a growing population, while others are currently well-served but flagged due to projected growth of 8-12% by 2035.

---

## The map

![Accessibility map](accessibility_map.png)

*Neighbourhoods coloured by distance to nearest GP surgery (green = well served, red = underserved). GP surgeries shown as points.*

![Future pressure map](map_future_pressure.png)

*Predicted demand pressure — combining current access with projected population growth.*

---

## Methods

**Spatial analysis (QGIS + Python)**
- Coordinate reference system: **British National Grid (EPSG:27700)**, so distances are in real metres.
- Geocoded GP surgeries from postcodes; computed nearest-GP distance for every neighbourhood (LSOA) centroid.

**Data science (Python)**
- Correlation + linear regression between GP distance and deprivation (IMD).
- A simple, explainable "future pressure" score combining current access and ONS projected population growth, used to rank at-risk neighbourhoods.
- Population projections are only published by ONS at local authority (district) level, not per neighbourhood. Each district's projected 2025-2035 growth rate was applied uniformly to every LSOA within it - a standard, clearly-stated simplifying assumption for small-area analysis.

---

## Data sources (all open / public)

| Dataset | Source |
|---|---|
| GP practice locations | NHS Digital (epraccur) |
| Postcode coordinates | ONS NSPL / ONSPD |
| Neighbourhood (LSOA) boundaries | ONS Open Geography Portal |
| Population estimates | ONS mid-year estimates |
| Deprivation (IMD) | GOV.UK English Indices of Deprivation 2025 |
| Population projections | ONS subnational population projections |

*No confidential or employer data was used.*

---

## Run it yourself

```bash
pip install -r requirements.txt
python gp_demand_analysis.py
```

Raw data files are not included in this repo (too large / re-downloadable). See the data sources table above - each is a free download requiring no login. Place them in a `data/` folder alongside the script, matching the filenames at the top of `gp_demand_analysis.py`.

---

## Tools

QGIS · Python (pandas, geopandas, scikit-learn, matplotlib) · British National Grid / WGS84 · choropleth mapping · nearest-neighbour spatial analysis · regression · predictive scoring.

---

*Built by Isak Sam — GIS & Geospatial Data Analyst. [linkedin.com/in/isaksam](https://linkedin.com/in/isaksam)*
