
from pathlib import Path
import geopandas as gpd

PROJECT_DIR = Path(__file__).resolve().parent
FILE = PROJECT_DIR / "data" / "sitabuldi_side_lane_candidates.geojson"

roads = gpd.read_file(FILE)

print("TOTAL CANDIDATE SEGMENTS:", len(roads))

print("\nALL AVAILABLE OSM COLUMNS:")
for column in roads.columns:
    print("-", column)

print("\nPARKING AND RESTRICTION RELATED COLUMNS:")

keywords = [
    "parking", "access", "vehicle", "motor",
    "restriction", "service", "width", "lit"
]

matching = [
    column for column in roads.columns
    if any(word in column.lower() for word in keywords)
]

if matching:
    for column in matching:
        print(f"\n{column}:")
        print(roads[column].value_counts(dropna=False).head(15))
else:
    print("No matching columns found.")
