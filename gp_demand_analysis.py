"""
GP Surgery Accessibility & Future Demand
========================================
Combines GIS (spatial nearest-distance analysis) with Data Science
(correlation, regression, and a simple demand-prediction model).

Author: Isak Sam
Data: all open/public - NHS Digital (GP practices), ONS (postcodes,
      LSOA boundaries, population, subnational projections),
      GOV.UK (IMD deprivation). No confidential or work data used.

HOW TO USE
----------
1. Download the datasets named in PROJECT_GUIDE.md.
2. Save them next to this script and update the FILENAMES below.
3. Run:  python gp_demand_analysis.py
4. It prints your key findings and saves a results CSV + a map.

The script is written to be READABLE - in an interview you should be
able to explain every step. That's the point.

Requires: pandas, numpy, geopandas, scikit-learn, matplotlib
    pip install pandas numpy geopandas scikit-learn matplotlib
"""

import numpy as np
import pandas as pd

# ---------------------------------------------------------------
# 0. CONFIG - point these at your downloaded files
# ---------------------------------------------------------------
LSOA_BOUNDARIES = "data/LSOA_Gloucestershire.geojson"  # ONS LSOA boundaries (Gloucestershire)
GP_POINTS       = "data/gp_practices.csv"    # NHS GP list w/ lon,lat (after geocoding)
POPULATION      = "data/lsoa_population.csv" # ONS mid-year population by LSOA
DEPRIVATION     = "data/imd_by_lsoa.csv"     # GOV.UK IMD score/rank by LSOA
PROJECTIONS     = "data/population_projection.csv" # ONS projected % growth by area

TARGET_CRS = 27700   # British National Grid - metres, so distances are real

# Expected key columns (rename yours to match, or edit here):
#   LSOA layer:  'LSOA21CD', geometry
#   GP points:   'lon', 'lat'
#   population:  'LSOA21CD', 'population'
#   deprivation: 'LSOA21CD', 'imd_score'   (higher = more deprived)
#   projections: 'LSOA21CD', 'growth_pct'  (e.g. 0.08 = +8% by 2030)


def load_and_project():
    """Load the neighbourhood polygons and GP points into a common CRS."""
    import geopandas as gpd
    from shapely.geometry import Point

    lsoa = gpd.read_file(LSOA_BOUNDARIES).to_crs(epsg=TARGET_CRS)

    gp = pd.read_csv(GP_POINTS)
    gp = gpd.GeoDataFrame(
        gp,
        geometry=[Point(xy) for xy in zip(gp["lon"], gp["lat"])],
        crs=4326,               # lon/lat come in WGS84
    ).to_crs(epsg=TARGET_CRS)   # convert to British National Grid
    return lsoa, gp


def nearest_gp_distance(lsoa, gp):
    """
    GIS CORE: for every neighbourhood centroid, find the distance (metres)
    to the nearest GP surgery. This is the same operation as QGIS
    'Distance to Nearest Hub', done in code.
    """
    from scipy.spatial import cKDTree

    lsoa = lsoa.copy()
    cent = lsoa.geometry.centroid
    lsoa_xy = np.column_stack([cent.x.values, cent.y.values])
    gp_xy   = np.column_stack([gp.geometry.x.values, gp.geometry.y.values])

    tree = cKDTree(gp_xy)
    dist_m, _ = tree.query(lsoa_xy, k=1)
    lsoa["dist_km"] = dist_m / 1000.0
    return lsoa


def add_tables(lsoa):
    """Join population, deprivation and projected growth onto each LSOA."""
    pop  = pd.read_csv(POPULATION)[["LSOA21CD", "population"]]
    imd  = pd.read_csv(DEPRIVATION)[["LSOA21CD", "imd_score"]]
    proj = pd.read_csv(PROJECTIONS)[["LSOA21CD", "growth_pct"]]

    df = (lsoa.merge(pop,  on="LSOA21CD", how="left")
              .merge(imd,  on="LSOA21CD", how="left")
              .merge(proj, on="LSOA21CD", how="left"))
    return df


def analyse_deprivation_link(df):
    """
    DATA SCIENCE 1: is poor GP access linked to deprivation?
    Correlation + simple linear regression. A real, defensible finding.
    """
    from sklearn.linear_model import LinearRegression

    d = df.dropna(subset=["dist_km", "imd_score"])
    r = np.corrcoef(d["dist_km"], d["imd_score"])[0, 1]

    X = d[["imd_score"]].values
    y = d["dist_km"].values
    model = LinearRegression().fit(X, y)

    print("\n=== Finding 1: GP access vs deprivation ===")
    print(f"Correlation (distance vs deprivation): r = {r:.3f}")
    print(f"Regression slope: {model.coef_[0]:.4f} km per IMD point")
    if r > 0.15:
        print("-> More deprived areas tend to be FURTHER from a GP.")
    elif r < -0.15:
        print("-> More deprived areas tend to be CLOSER to a GP (often urban).")
    else:
        print("-> No strong linear link - worth noting honestly.")
    return r


def predict_future_pressure(df):
    """
    DATA SCIENCE 2: a simple, explainable 'future pressure' score.
    Combines how underserved an area is now with how fast it will grow.
    Ranks the neighbourhoods most likely to be under strain.
    """
    d = df.dropna(subset=["dist_km", "population", "growth_pct"]).copy()

    # future population = today x (1 + projected growth)
    d["future_pop"] = d["population"] * (1 + d["growth_pct"])

    # normalise the two drivers to 0-1 so they're comparable
    def norm(s):
        return (s - s.min()) / (s.max() - s.min() + 1e-9)

    d["pressure_score"] = 0.5 * norm(d["dist_km"]) + 0.5 * norm(d["future_pop"])

    top = d.sort_values("pressure_score", ascending=False).head(10)
    print("\n=== Finding 2: Top 10 neighbourhoods at future risk ===")
    print(top[["LSOA21CD", "dist_km", "population",
               "growth_pct", "pressure_score"]].to_string(index=False))

    d.drop(columns="geometry").to_csv("results_pressure_scores.csv", index=False)
    print("\nSaved -> results_pressure_scores.csv")
    return d


def make_map(d):
    """Save a choropleth of the future pressure score."""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 7))
    d.plot(column="pressure_score", cmap="RdYlGn_r", legend=True,
           edgecolor="white", linewidth=0.1, ax=ax)
    ax.set_title("Predicted GP demand pressure by neighbourhood\n"
                 "(red = most at risk)", fontweight="bold")
    ax.axis("off")
    plt.tight_layout()
    plt.savefig("map_future_pressure.png", dpi=150, bbox_inches="tight")
    print("Saved -> map_future_pressure.png")


def main():
    lsoa, gp = load_and_project()
    lsoa = nearest_gp_distance(lsoa, gp)
    df = add_tables(lsoa)

    share_far = (df["dist_km"] > 2).mean() * 100
    print(f"\nHeadline: {share_far:.1f}% of neighbourhoods are >2km "
          f"from their nearest GP surgery.")

    analyse_deprivation_link(df)
    d = predict_future_pressure(df)
    make_map(d)
    print("\nDone. Put the maps + this script + README on GitHub.")


if __name__ == "__main__":
    main()
