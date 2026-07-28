"""
Build an LSOA-level population growth projection file.

ONS only publishes population projections at local authority district (LAD)
level, not LSOA level. This script applies each district's projected growth
rate (2025 -> 2035, from the ONS 2022-based Subnational Population
Projections, migration category variant - the ONS-recommended standard) to
every LSOA within that district. This is a standard simplifying assumption
for small-area analysis: it assumes uniform growth across a district's
neighbourhoods, which won't capture intra-district variation (e.g. a new
housing development in one corner of a district), but is a defensible,
clearly-stated approximation for a portfolio project.

Run from the project root:
    python scripts/build_projections.py

Input (in data/):
    NSPL_Gloucestershire.csv                        - postcode -> lsoa21cd + lad25cd
    snpp_extracted/2022 SNPP Population persons.csv  - ONS LAD projections
    (download the "migration category variant" zip from the ONS 2022-based
    Subnational Population Projections dataset and extract it to
    data/snpp_extracted/ before running this script)

Output (in data/):
    population_projection.csv - columns: LSOA21CD, growth_pct
"""

import csv

BASE_YEAR = "2025"
TARGET_YEAR = "2035"

GLOUCESTERSHIRE_LADS = {
    "E07000078",  # Cheltenham
    "E07000079",  # Cotswold
    "E07000080",  # Forest of Dean
    "E07000081",  # Gloucester
    "E07000082",  # Stroud
    "E07000083",  # Tewkesbury
}

# 1. Map each Gloucestershire LSOA to its district
lsoa_to_lad = {}
with open("data/NSPL_Gloucestershire.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        lsoa_to_lad[row["lsoa21cd"].strip()] = row["lad25cd"].strip()

# 2. Get each district's growth rate from the ONS projections
lad_growth = {}
with open("data/snpp_extracted/2022 SNPP Population persons.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row["AREA_CODE"] not in GLOUCESTERSHIRE_LADS:
            continue
        if row["AGE_GROUP"] != "All ages":
            continue
        base = float(row[BASE_YEAR])
        target = float(row[TARGET_YEAR])
        lad_growth[row["AREA_CODE"]] = (target - base) / base

print("District growth rates (2025 -> 2035):")
for lad, growth in lad_growth.items():
    print(f"  {lad}: {growth:+.1%}")

# 3. Apply each LSOA's district growth rate
out_rows = []
missing = 0
for lsoa, lad in lsoa_to_lad.items():
    if lad in lad_growth:
        out_rows.append((lsoa, lad_growth[lad]))
    else:
        missing += 1

print(f"\nLSOAs matched: {len(out_rows)}, unmatched: {missing}")

with open("data/population_projection.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["LSOA21CD", "growth_pct"])
    writer.writerows(out_rows)

print("Saved -> data/population_projection.csv")
