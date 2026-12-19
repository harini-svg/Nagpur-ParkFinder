
from pathlib import Path
import geopandas as gpd
import json
import ast

PROJECT_DIR = Path(__file__).resolve().parent
FILE = PROJECT_DIR / "data" / "sitabuldi_parking.geojson"

parking = gpd.read_file(FILE)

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

print("TOTAL PARKING FEATURES:", len(parking))

for index, row in parking.iterrows():
    tags = parse_tags(row.get("tags"))

    print(f"\nParking feature {index + 1}")
    print("OSM ID:", row.get("id"))
    print("Type:", row.get("amenity"))
    print("Parking type:", row.get("parking"))
    print("Latitude:", row.geometry.centroid.y)
    print("Longitude:", row.geometry.centroid.x)
    print("All tags:", tags)
