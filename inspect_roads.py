
from pathlib import Path
import geopandas as gpd

PROJECT_DIR = Path(__file__).resolve().parent
ROAD_FILE = PROJECT_DIR / "data" / "sitabuldi_roads.geojson"

roads = gpd.read_file(ROAD_FILE)

print("Total road segments:", len(roads))
print("\nRoad type counts:")

print(
    roads["highway"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nSample road names and types:")

print(
    roads[["name", "highway"]]
    .head(20)
    .to_string(index=False)
)
