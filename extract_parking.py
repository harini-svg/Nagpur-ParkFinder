
from pathlib import Path
from pyrosm import OSM

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"

PBF_FILE = DATA_DIR / "sitabuldi.osm.pbf"
OUTPUT_FILE = DATA_DIR / "sitabuldi_parking.geojson"

print("Reading original OSM data...")

osm = OSM(str(PBF_FILE))

print("Searching for mapped parking facilities...")

parking = osm.get_data_by_custom_criteria(
    custom_filter={
        "amenity": ["parking", "parking_space"]
    },
    filter_type="keep",
    keep_nodes=True,
    keep_ways=True,
    keep_relations=True
)

if parking is None or parking.empty:
    print("\nNo mapped parking facilities found in this area.")
else:
    parking.to_file(OUTPUT_FILE, driver="GeoJSON")

    print("\nParking extraction successful!")
    print("Number of mapped parking features:", len(parking))
    print("Available columns:", list(parking.columns))
    print("Saved to:", OUTPUT_FILE)

    if "amenity" in parking.columns:
        print("\nParking feature types:")
        print(parking["amenity"].value_counts().to_string())
