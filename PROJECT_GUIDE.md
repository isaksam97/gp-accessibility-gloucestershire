# Portfolio Project — Step-by-Step Guide

## GP Surgery Accessibility & Future Demand
### A project that shows GIS **and** Data Science together

*Built for Isak Sam · your edge is doing both — this project proves it.*

---

## What this project is (in one sentence)

You'll map **which neighbourhoods are furthest from a GP surgery**, then use data science to **predict where demand will grow**, so the analysis says not just "who is underserved today" but "where the problem will get worse."

That single project shows:
- **GIS / spatial analysis:** coordinate systems, geocoding, nearest-distance analysis, choropleth mapping (your QGIS skills)
- **Data science:** correlation with deprivation, and a simple predictive model (your MSc skills)

Employers see one candidate who can do the whole job. That's rare.

---

## Why this project wins interviews

- It's **real public-sector work** — exactly what councils, the NHS, and consultancies do.
- It uses **only free, open, real data** — no work data, nothing confidential.
- It produces a **map an employer can look at in 5 seconds** and understand.
- It's **clickable** — it fills the empty "Projects" section on your CV with proof.
- It plays to **your unique combination** — most applicants can't do both halves.

---

## The story you'll tell in interviews

> *"I was interested in healthcare access, so using only open NHS and ONS data I mapped how far each neighbourhood in Gloucestershire is from its nearest GP surgery. I found the underserved areas, checked whether they overlap with deprivation, and built a simple model to predict which areas will face the most pressure as their population grows. I did the spatial analysis in QGIS and the modelling in Python."*

That sentence alone separates you from most candidates.

*(You can swap Gloucestershire for anywhere — London, where you live, works too. Pick one area and keep it small.)*

---

## The free data you need (all real, all open)

| Data | What it gives you | Where to get it (search these terms) |
|---|---|---|
| **GP practice locations** | Every GP surgery + its postcode | NHS Digital "epraccur" / "GP practice data" |
| **Postcode → coordinates** | Turns postcodes into map points | ONS "NSPL" (National Statistics Postcode Lookup) or "ONSPD" |
| **Neighbourhood boundaries (LSOA)** | Small-area map shapes | ONS Geoportal "LSOA boundaries" |
| **Population by LSOA** | People per neighbourhood | ONS "LSOA population estimates" |
| **Deprivation (IMD)** | Which areas are deprived | GOV.UK "English indices of deprivation" (IMD) |
| **Population projections** *(for the prediction part)* | Expected future population | ONS "subnational population projections" |

All downloadable as CSV or shapefile, all free, no login needed.

---

## Part A — The GIS part (do this in QGIS)

**Goal:** a map coloured by how far each neighbourhood is from its nearest GP.

1. **Load the neighbourhood boundaries** (LSOA shapefile/GeoPackage) for your chosen area into QGIS. Set the project CRS to **British National Grid (EPSG:27700)** — the skill already on your CV.
2. **Filter to your area** — e.g. keep only Gloucestershire LSOAs. (Select by attribute, export selected.)
3. **Get GP surgery points:** open the NHS GP CSV, keep the surgeries in your area, join each to its postcode coordinates (from NSPL). Import as a point layer (Add Delimited Text Layer → X/Y from the postcode lookup).
4. **Reproject** the GP points to EPSG:27700 so everything matches.
5. **Nearest-distance analysis:** use **Vector → Analysis → Distance to Nearest Hub** (or the "Join by nearest" tool). This gives each neighbourhood centroid its distance to the closest GP.
6. **Make the choropleth:** style the neighbourhood layer graduated by that distance — green (close) to red (far). Add the GP points on top, a title, legend, and north arrow.
7. **Export** the map as a PNG (Layout → Export). This is your headline image.

*(See `example_accessibility_map.png` for what the finished map should look like.)*

---

## Part B — The Data Science part (do this in Python)

**Goal:** go beyond the map — add analysis that shows you can model, not just draw.

Use the provided script **`gp_demand_analysis.py`** (it's commented and ready). It does three things:

1. **Computes nearest-GP distance for every neighbourhood** (same as QGIS, but in code — proves you can automate it).
2. **Tests the link with deprivation:** does poor GP access correlate with higher deprivation? Runs a correlation + a simple regression and prints the result. This is a real, defensible finding.
3. **Predicts future demand:** combines current population, projected growth, and access distance into a simple "future pressure score," and ranks the top 10 neighbourhoods most likely to be under strain. This is your predictive/data-science headline.

Run it after you've downloaded the real data (the script tells you exactly which columns it expects). It outputs a results table and a second map.

---

## Part C — Publish it (this is what makes it count)

A project only helps if employers can see it. Put it on **GitHub** (your CV already links `github.com/isaksam97`).

1. Create a new repository, e.g. `gp-accessibility-gloucestershire`.
2. Upload: your two map images, the Python script, and the `README.md` case study (provided — just fill in your real numbers).
3. On your CV, replace the vague projects with **one line linking this repo**.
4. Add it to your LinkedIn "Projects" / featured section too.

**Rule:** it's better to have ONE finished, published project than five half-built ones sitting on your laptop.

---

## Your checklist

- [ ] Pick your area (Gloucestershire or London)
- [ ] Download the 6 open datasets
- [ ] Build the accessibility map in QGIS → export PNG
- [ ] Run `gp_demand_analysis.py` on the real data
- [ ] Note your 2-3 key findings (e.g. "X% of residents live >Ykm from a GP")
- [ ] Fill your numbers into `README.md`
- [ ] Publish to GitHub
- [ ] Add the link to your CV and LinkedIn
- [ ] Keep applying to sponsor employers — now with proof attached

---

*Data sources are all public: NHS Digital (GP data), ONS (postcodes, boundaries, population, projections), GOV.UK (IMD deprivation).*
