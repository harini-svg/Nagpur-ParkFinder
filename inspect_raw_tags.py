
from pathlib import Path
import geopandas as gpd
import json
import ast
from collections import Counter

PROJECT_DIR = Path(__file__).resolve().parent
FILE = PROJECT_DIR / "data" / "sitabuldi_side_lane_candidates.geojson"

roads = gpd.read_file(FILE)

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

tag_counts = Counter()

for value in roads["tags"].dropna():
    tags = parse_tags(value)

    for key, val in tags.items():
        if any(word in key.lower() for word in [
            "parking", "access", "motorcar", "vehicle",
            "restriction", "lit"
        ]):
            tag_counts[(key, str(val))] += 1

print("PARKING-RELATED TAGS FOUND:\n")

if tag_counts:
    for (key, value), count in tag_counts.most_common():
        print(f"{key} = {value}: {count}")
else:
    print("No parking-related tags found in candidate road records.")

print("\nSample raw tag values:")
for value in roads["tags"].dropna().head(5):
    print(value)
