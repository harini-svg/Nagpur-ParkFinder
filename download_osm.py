
from pathlib import Path
from pyrosm import get_data_by_bbox

# Sitabuldi, Nagpur
BBOX = [79.070, 21.135, 79.100, 21.160]

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"

DATA_DIR.mkdir(parents=True, exist_ok=True)
RAW_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = DATA_DIR / "sitabuldi.osm.pbf"

print("Downloading Sitabuldi OpenStreetMap data...")

pbf_file = get_data_by_bbox(
    BBOX,
    crop=True,
    download=True,
    directory=str(RAW_DIR),
    output_path=str(OUTPUT_FILE)
)

print("\nDownload completed!")
print("Saved file:", pbf_file)

print(
    "File size:",
    round(Path(pbf_file).stat().st_size / (1024 * 1024), 2),
    "MB"
)
