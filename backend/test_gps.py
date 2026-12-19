
from gps_validation import verify_location, LANE_GEOMETRIES
import geopandas as gpd

lane_id = "lane_27110324"

# Get the actual geometry of the selected lane
lane = LANE_GEOMETRIES[lane_id]

# Find a point directly on the lane
test_point = lane.interpolate(0.5, normalized=True)

# Convert coordinates from UTM to latitude and longitude
point_wgs84 = gpd.GeoSeries(
    [test_point],
    crs="EPSG:32644"
).to_crs(epsg=4326).iloc[0]

# Print coordinates for API testing
print("\nTEST COORDINATES")
print("Test latitude:", point_wgs84.y)
print("Test longitude:", point_wgs84.x)

# Verify GPS location
nearby_result = verify_location(
    lane_id=lane_id,
    reporter_lat=point_wgs84.y,
    reporter_lon=point_wgs84.x
)

print("\nGPS VERIFICATION RESULT")
print(nearby_result)
