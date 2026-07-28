"""
Join GP practices (epraccur.csv) to their coordinates (NSPL_Gloucestershire.csv)
via postcode, keeping only ACTIVE practices whose postcode is in Gloucestershire.

epraccur.csv is NHS ODS's "Prescribing Cost Centres" list, which also includes
non-GP services (continence clinics, ADHD services, recovery teams, etc). The
Prescribing Setting field (column 26) with code RO76 identifies actual GP
Practices specifically - confirmed against NHS ODS reference data catalogue
and cross-checked against England-wide counts (~6,564 RO76 records, matching
the known number of GP practices in England).

Run from the project root:
    python scripts/build_gp_points.py

Input (in data/):
    epraccur.csv               - all English GP practices, no header row
    NSPL_Gloucestershire.csv   - Gloucestershire postcodes with lat/long

Output (in data/):
    gp_practices.csv - columns: org_code, name, postcode, lon, lat
                        (matches what gp_demand_analysis.py expects)
"""

import csv

# load Gloucestershire postcode -> (lon, lat) lookup
postcode_coords = {}
with open("data/NSPL_Gloucestershire.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        pc = row["pcds"].strip().upper()
        postcode_coords[pc] = (row["long"], row["lat"])

# read GP practices and keep only ACTIVE ones with a Gloucestershire postcode
matched = []
with open("data/epraccur.csv", newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    for row in reader:
        org_code = row[0]
        name = row[1]
        postcode = row[9].strip().upper()
        status = row[12]
        prescribing_setting = row[25]

        if status != "ACTIVE":
            continue
        if prescribing_setting != "RO76":
            continue
        if postcode not in postcode_coords:
            continue

        lon, lat = postcode_coords[postcode]
        matched.append((org_code, name, postcode, lon, lat))

print(f"Active Gloucestershire GP practices matched: {len(matched)}")

with open("data/gp_practices.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["org_code", "name", "postcode", "lon", "lat"])
    writer.writerows(matched)

print("Saved -> data/gp_practices.csv")
