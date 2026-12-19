
from pathlib import Path
from pyrosm import OSM

PROJECT_DIR = Path(__file__).resolve().parent
PBF_FILE = PROJECT_DIR / "data" / "sitabuldi.osm.pbf"
OUTPUT_FILE = PROJECT_DIR / "data" / "sitabuldi_roads.geojson"

print("Reading Sitabuldi OSM data...")

osm = OSM(str(PBF_FILE))

print("Extracting road network...")

roads = osm.get_network(network_type="driving")

if roads is None or roads.empty:
    print("No roads found. Please check the OSM file.")
else:
    roads.to_file(OUTPUT_FILE, driver="GeoJSON")
    print("\nRoad extraction successful!")
    print("Total road segments:", len(roads))
    print("Saved to:", OUTPUT_FILE)
