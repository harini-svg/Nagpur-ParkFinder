
from pathlib import Path
import geopandas as gpd

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"

ROAD_FILE = DATA_DIR / "sitabuldi_roads.geojson"
OUTPUT_FILE = DATA_DIR / "sitabuldi_side_lane_candidates.geojson"

print("Loading Sitabuldi roads...")

roads = gpd.read_file(ROAD_FILE)

# Potential side-lane road classifications
candidate_types = ["residential", "tertiary", "unclassified", "service"]

side_lanes = roads[
    roads["highway"].isin(candidate_types)
].copy()

# Save candidate roads
side_lanes.to_file(OUTPUT_FILE, driver="GeoJSON")

print("\nSide-lane candidate extraction completed!")
print("Total candidate segments:", len(side_lanes))

print("\nCandidate road types:")
print(side_lanes["highway"].value_counts().to_string())

print("\nSaved file:", OUTPUT_FILE)
