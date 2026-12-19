
from pathlib import Path
import geopandas as gpd

BASE = Path(__file__).resolve().parent
FILE = BASE / "data" / "sitabuldi_lane_inventory.geojson"

lanes = gpd.read_file(FILE)

print("INVENTORY VALIDATION")
print("--------------------")

print("Total records:", len(lanes))
print("Unique lane IDs:", lanes["lane_id"].nunique())
print("Missing geometries:", lanes.geometry.isna().sum())
print("Empty geometries:", lanes.geometry.is_empty.sum())
print("Invalid geometries:", (~lanes.geometry.is_valid).sum())
print("Missing road classifications:", lanes["road_class"].isna().sum())

print("\nRoad classification summary:")
print(lanes["road_class"].value_counts())

print("\nLegal status summary:")
print(lanes["legal_status"].value_counts())

print("\nValidation completed!")
