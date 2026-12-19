
from pathlib import Path
from datetime import datetime, timezone, timedelta
import uuid
import os

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models import ParkingReport
from database import get_connection, initialize_database
from parking_logic import calculate_availability
from prediction_logic import predict_availability
from gps_validation import verify_location


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = FastAPI(title="Nagpur ParkFinder API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://nagpur-park-finder.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent.parent
LANE_FILE = BASE_DIR / "data" / "sitabuldi_lane_inventory.csv"

lanes_df = pd.read_csv(LANE_FILE)
VALID_LANE_IDS = set(lanes_df["lane_id"].astype(str))

REPORT_COOLDOWN_MINUTES = 15

# Test mode is only for local development.
PARKFINDER_MODE = os.getenv("PARKFINDER_MODE", "live").lower()

if PARKFINDER_MODE not in ("live", "test"):
    raise ValueError(
        "PARKFINDER_MODE must be 'live' or 'test'"
    )

# Initialize the database selected by database.py.
initialize_database()


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Nagpur ParkFinder API is running",
        "mode": PARKFINDER_MODE
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "mode": PARKFINDER_MODE
    }


# --------------------------------------------------
# LANE SUMMARY
# --------------------------------------------------

@app.get("/api/lanes/summary")
def lanes_summary():
    return {
        "total_lanes": len(VALID_LANE_IDS)
    }


# --------------------------------------------------
# SUBMIT PARKING REPORT
# TEST MODE AND LIVE GPS VERIFICATION
# --------------------------------------------------

@app.post("/api/reports")
def submit_report(report: ParkingReport):

    lane_id = str(report.lane_id)

    if lane_id not in VALID_LANE_IDS:
        raise HTTPException(
            status_code=404,
            detail="Lane not found."
        )

    # TEST MODE: GPS verification is bypassed locally.
    if PARKFINDER_MODE == "test":

        gps_result = {
            "verified": True,
            "message": (
                "Development test mode. GPS verification bypassed. "
                "This is not a real-world verified report."
            ),
            "distance_metres": None
        }

        reporter_lat = None
        reporter_lon = None

    # LIVE MODE: actual GPS verification is mandatory.
    else:

        gps_result = verify_location(
            lane_id=lane_id,
            reporter_lat=report.reporter_lat,
            reporter_lon=report.reporter_lon
        )

        if not gps_result["verified"]:
            raise HTTPException(
                status_code=403,
                detail={
                    "message": gps_result["message"],
                    "distance_metres": gps_result["distance_metres"]
                }
            )

        reporter_lat = report.reporter_lat
        reporter_lon = report.reporter_lon

    session_id = report.session_id or str(uuid.uuid4())

    cutoff_time = (
        datetime.now(timezone.utc)
        - timedelta(minutes=REPORT_COOLDOWN_MINUTES)
    ).isoformat()

    with get_connection() as connection:

        recent_report = connection.execute(
            """
            SELECT id, created_at
            FROM parking_reports
            WHERE lane_id = ?
              AND session_id = ?
              AND created_at >= ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (lane_id, session_id, cutoff_time)
        ).fetchone()

        if recent_report:
            raise HTTPException(
                status_code=429,
                detail={
                    "message": (
                        "You have already reported this lane recently. "
                        "Please try again after 15 minutes."
                    ),
                    "previous_report_id": recent_report["id"],
                    "previous_report_time": recent_report["created_at"]
                }
            )

        created_at = datetime.now(timezone.utc).isoformat()

        cursor = connection.execute(
            """
            INSERT INTO parking_reports
            (
                lane_id,
                status,
                vehicle_type,
                duration_minutes,
                session_id,
                reporter_lat,
                reporter_lon,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                lane_id,
                report.status,
                report.vehicle_type,
                report.duration_minutes,
                session_id,
                reporter_lat,
                reporter_lon,
                created_at
            )
        )

        connection.commit()
        report_id = cursor.lastrowid

    return {
        "message": "Parking report submitted successfully.",
        "report_id": report_id,
        "session_id": session_id,
        "lane_id": lane_id,
        "status": report.status,
        "gps_verification": gps_result,
        "created_at": created_at,
        "mode": PARKFINDER_MODE
    }


# --------------------------------------------------
# GET PARKING REPORTS
# --------------------------------------------------

@app.get("/api/reports")
def get_reports(lane_id: str = None):

    with get_connection() as connection:

        if lane_id:
            rows = connection.execute(
                """
                SELECT *
                FROM parking_reports
                WHERE lane_id = ?
                ORDER BY created_at DESC
                """,
                (lane_id,)
            ).fetchall()

        else:
            rows = connection.execute(
                """
                SELECT *
                FROM parking_reports
                ORDER BY created_at DESC
                """
            ).fetchall()

    return [dict(row) for row in rows]


# --------------------------------------------------
# BULK AVAILABILITY FOR ALL LANES
# --------------------------------------------------

@app.get("/api/lanes/availability")
def all_lanes_availability():

    now = datetime.now(timezone.utc)

    cutoff_time = (
        now - timedelta(minutes=30)
    ).isoformat()

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT lane_id, status, created_at
            FROM parking_reports
            WHERE created_at >= ?
            ORDER BY created_at DESC
            """,
            (cutoff_time,)
        ).fetchall()

    reports_by_lane = {
        lane_id: []
        for lane_id in VALID_LANE_IDS
    }

    for row in rows:
        lane_id = str(row["lane_id"])

        if lane_id in reports_by_lane:
            reports_by_lane[lane_id].append({
                "status": row["status"],
                "created_at": row["created_at"]
            })

    results = []

    for lane_id in sorted(VALID_LANE_IDS):

        availability = calculate_availability(
            reports_by_lane[lane_id],
            now=now
        )

        results.append({
            "lane_id": lane_id,
            "availability": availability
        })

    return {
        "total_lanes": len(results),
        "data_source": "actual_user_reports",
        "freshness_minutes": 30,
        "mode": PARKFINDER_MODE,
        "lanes": results
    }


# --------------------------------------------------
# INDIVIDUAL LANE AVAILABILITY
# --------------------------------------------------

@app.get("/api/lanes/{lane_id}/availability")
def lane_availability(lane_id: str):

    if lane_id not in VALID_LANE_IDS:
        raise HTTPException(
            status_code=404,
            detail="Lane not found."
        )

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT status, created_at
            FROM parking_reports
            WHERE lane_id = ?
            ORDER BY created_at DESC
            """,
            (lane_id,)
        ).fetchall()

    availability = calculate_availability(
        [dict(row) for row in rows]
    )

    return {
        "lane_id": lane_id,
        "availability": availability
    }


# --------------------------------------------------
# HISTORICAL PARKING TRENDS
# LAST 24 HOURS
# --------------------------------------------------

@app.get("/api/lanes/{lane_id}/trends")
def lane_trends(lane_id: str):

    if lane_id not in VALID_LANE_IDS:
        raise HTTPException(
            status_code=404,
            detail="Lane not found."
        )

    now = datetime.now(timezone.utc)

    start_time = (
        now.replace(minute=0, second=0, microsecond=0)
        - timedelta(hours=23)
    )

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT status, created_at
            FROM parking_reports
            WHERE lane_id = ?
              AND created_at >= ?
            ORDER BY created_at ASC
            """,
            (lane_id, start_time.isoformat())
        ).fetchall()

    hourly_data = {}

    for i in range(24):

        hour = start_time + timedelta(hours=i)

        hourly_data[hour.strftime("%Y-%m-%d %H:00")] = {
            "available_reports": 0,
            "occupied_reports": 0,
            "limited_reports": 0,
            "total_reports": 0
        }

    for row in rows:

        report_time = datetime.fromisoformat(
            row["created_at"].replace("Z", "+00:00")
        )

        if report_time.tzinfo is None:
            report_time = report_time.replace(
                tzinfo=timezone.utc
            )

        hour_key = (
            report_time.astimezone(timezone.utc)
            .replace(minute=0, second=0, microsecond=0)
            .strftime("%Y-%m-%d %H:00")
        )

        if hour_key not in hourly_data:
            continue

        if row["status"] == "available":
            hourly_data[hour_key]["available_reports"] += 1

        elif row["status"] == "limited":
            hourly_data[hour_key]["limited_reports"] += 1

        elif row["status"] in ["full", "occupied"]:
            hourly_data[hour_key]["occupied_reports"] += 1

        hourly_data[hour_key]["total_reports"] += 1

    return {
        "lane_id": lane_id,
        "period": "last_24_hours",
        "timezone": "UTC",
        "data_source": "actual_user_reports",
        "total_reports": len(rows),
        "hourly_trends": [
            {
                "hour": hour,
                **values
            }
            for hour, values in hourly_data.items()
        ]
    }


# --------------------------------------------------
# PARKING AVAILABILITY PREDICTION
# --------------------------------------------------

@app.get("/api/lanes/{lane_id}/prediction")
def lane_prediction(lane_id: str):

    if lane_id not in VALID_LANE_IDS:
        raise HTTPException(
            status_code=404,
            detail="Lane not found."
        )

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT status, created_at
            FROM parking_reports
            WHERE lane_id = ?
            ORDER BY created_at DESC
            """,
            (lane_id,)
        ).fetchall()

    prediction = predict_availability(
        [dict(row) for row in rows]
    )

    return {
        "lane_id": lane_id,
        "prediction": prediction
    }
