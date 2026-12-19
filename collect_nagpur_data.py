
from pathlib import Path
import geopandas as gpd
from pyrosm import OSM, get_data_by_bbox

# Sitabuldi working boundary
# Order: west longitude, south latitude,
# east longitude, north latitude
BBOX = [79.070, 21.135, 79.100, 21.160]

# Project folders
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

PBF_DIR = DATA_DIR / "raw"
PBF_DIR.mkdir(exist_ok=True)

print("Starting Sitabuldi OpenStreetMap collection...")

# Download the smallest available extract
# covering our selected bounding box.
print("Finding a suitable OSM extract...")

pbf_file = get_data_by_bbox(
    BBOX,
    crop=True,
    download=True,
    directory=str(PBF_DIR)
)

print("Downloaded extract:", pbf_file)

# Read the cropped OpenStreetMap file
osm = OSM(str(pbf_file))

print("Extracting road network...")
roads = osm.get_network(
    network_type="all"
)

if roads is None or roads.empty:
    print("No road features found. Check the boundary.")
    raise SystemExit(1)

roads.to_file(
    DATA_DIR / "sitabuldi_roads.geojson",
    driver="GeoJSON"
)

print("Roads exported:", len(roads))

# Extract all mapped parking-related features
print("Extracting parking-related features...")

parking = osm.get_data_by_custom_criteria(
    custom_filter={
        "amenity": ["parking", "parking_space"],
        "parking": True,
        "parking:lane": True,
        "parking:condition": True
    },
    filter_type="keep",
    keep_nodes=True,
    keep_ways=True,
    keep_relations=True
)

if parking is None or parking.empty:
    print("No mapped parking features found.")
else:
    parking.to_file(
        DATA_DIR / "sitabuldi_parking_features.geojson",
        driver="GeoJSON"
    )
    print("Parking features exported:", len(parking))

print("\nCollection finished.")
print("Output folder:", DATA_DIR)
