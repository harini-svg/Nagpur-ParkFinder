
from pathlib import Path
import geopandas as gpd
from shapely.geometry import Point

# Locate the project data
BASE_DIR = Path(__file__).resolve().parent.parent

LANE_FILE = (
    BASE_DIR / "data" / "sitabuldi_lane_inventory.geojson"
)

# Load lane geometries
lanes = gpd.read_file(LANE_FILE)

# Project coordinates into metres
lanes_m = lanes.to_crs(epsg=32644)

# Create lane ID lookup
LANE_GEOMETRIES = {
    str(row["lane_id"]): row.geometry
    for _, row in lanes_m.iterrows()
}


def verify_location(
    lane_id,
    reporter_lat,
    reporter_lon,
    max_distance=50
):
    """
    Verify whether a reporter is within
    50 metres of the selected lane.
    """

    if reporter_lat is None or reporter_lon is None:
        return {
            "verified": False,
            "distance_metres": None,
            "message": "GPS coordinates are required."
        }

    if not (-90 <= reporter_lat <= 90):
        return {
            "verified": False,
            "distance_metres": None,
            "message": "Invalid latitude."
        }

    if not (-180 <= reporter_lon <= 180):
        return {
            "verified": False,
            "distance_metres": None,
            "message": "Invalid longitude."
        }

    lane_geometry = LANE_GEOMETRIES.get(str(lane_id))

    if lane_geometry is None:
        return {
            "verified": False,
            "distance_metres": None,
            "message": "Lane not found."
        }

    # Convert GPS coordinates into the same
    # projected coordinate system as the lanes
    point = gpd.GeoSeries(
        [Point(reporter_lon, reporter_lat)],
        crs="EPSG:4326"
    ).to_crs(epsg=32644).iloc[0]

    distance = point.distance(lane_geometry)

    verified = distance <= max_distance

    return {
        "verified": verified,
        "distance_metres": round(float(distance), 2),
        "message": (
            "Location verified."
            if verified
            else "You are too far from this parking lane."
        )
    }
