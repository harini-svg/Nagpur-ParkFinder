
from pathlib import Path
import geopandas as gpd
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"

INPUT_FILE = DATA / "sitabuldi_side_lane_candidates.geojson"
OUTPUT_GEOJSON = DATA / "sitabuldi_lane_inventory.geojson"
OUTPUT_CSV = DATA / "sitabuldi_lane_inventory.csv"

print("Loading candidate road segments...")

lanes = gpd.read_file(INPUT_FILE)

# Calculate actual road lengths in metres
projected = lanes.to_crs(epsg=32644)
lanes["length_m"] = projected.geometry.length.round(2)

# Create stable IDs from OSM identifiers
lanes["lane_id"] = [
    f"lane_{osm_id}" if pd.notna(osm_id) else f"lane_unknown_{i}"
    for i, osm_id in enumerate(lanes["id"])
]

# Descriptive road information
lanes["road_name"] = lanes["name"].fillna("Unnamed road")
lanes["road_class"] = lanes["highway"]

# Explicitly mark information not yet verified
lanes["legal_status"] = "unknown"
lanes["parking_status"] = "unverified"
lanes["availability_status"] = "unknown"
lanes["parking_capacity"] = None
lanes["vehicle_support"] = "unknown"
lanes["historical_data_status"] = "not_available"
lanes["last_verified"] = None
lanes["data_source"] = "OpenStreetMap"

# Save complete spatial inventory
lanes.to_file(OUTPUT_GEOJSON, driver="GeoJSON")

# Save a non-spatial CSV for backend processing
lanes.drop(columns="geometry").to_csv(
    OUTPUT_CSV,
    index=False
)

print("\nLANE INVENTORY CREATED SUCCESSFULLY!")
print("Total candidate segments:", len(lanes))

print("\nRoad classifications:")
print(lanes["road_class"].value_counts().to_string())

print("\nTotal road length:",
      round(lanes["length_m"].sum(), 2), "metres")

print("\nFiles saved:")
print(OUTPUT_GEOJSON)
print(OUTPUT_CSV)
