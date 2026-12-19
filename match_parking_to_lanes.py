
from pathlib import Path
import geopandas as gpd
import pandas as pd
import json
import ast

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"

parking = gpd.read_file(DATA / "sitabuldi_parking.geojson")
roads = gpd.read_file(DATA / "sitabuldi_side_lane_candidates.geojson")

parking_m = parking.to_crs(epsg=32644)
roads_m = roads.to_crs(epsg=32644)

def parse_tags(value):
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            return json.loads(value)
        except (ValueError, TypeError):
            try:
                return ast.literal_eval(value)
            except (ValueError, SyntaxError):
                return {}
    return {}

results = []

for idx, feature in parking_m.iterrows():
    point = feature.geometry.centroid

    distances = roads_m.geometry.distance(point)
    nearest_idx = distances.idxmin()

    nearest_road = roads.loc[nearest_idx]
    distance = float(distances.loc[nearest_idx])

    tags = parse_tags(feature.get("tags"))
    access = tags.get("access", "unknown")
    parking_type = feature.get("parking")

    if access == "private":
        status = "private"
    elif parking_type == "lane" and access == "yes":
        status = "mapped_lane_access_yes"
    else:
        status = "legal_status_unknown"

    if distance <= 20:
        proximity = "close_candidate"
    elif distance <= 50:
        proximity = "nearby_not_confirmed"
    else:
        proximity = "not_associated"

    results.append({
        "parking_id": feature.get("id"),
        "amenity": feature.get("amenity"),
        "parking_type": parking_type,
        "access": access,
        "parking_status": status,
        "nearest_road_name": nearest_road.get("name"),
        "nearest_road_type": nearest_road.get("highway"),
        "distance_metres": round(distance, 2),
        "proximity": proximity
    })

result = pd.DataFrame(results)

result.to_csv(DATA / "parking_lane_matches.csv", index=False)

output = parking.copy()

for column in result.columns:
    output[column] = result[column].values

output.to_file(
    DATA / "parking_lane_matches.geojson",
    driver="GeoJSON"
)

print("Updated matching completed!")
print("\nProximity classification:")
print(result["proximity"].value_counts())

print("\nParking status:")
print(result["parking_status"].value_counts())

print("\nComplete results:")
print(result.to_string(index=False))

