
import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Test reports and genuine reports use separate database files.
PARKFINDER_MODE = os.getenv("PARKFINDER_MODE", "live").lower()

if PARKFINDER_MODE == "test":
    DB_FILE = DATA_DIR / "parkfinder_test.db"
else:
    DB_FILE = DATA_DIR / "parkfinder.db"


def get_connection():
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS parking_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lane_id TEXT NOT NULL,
                status TEXT NOT NULL,
                vehicle_type TEXT,
                duration_minutes INTEGER NOT NULL,
                session_id TEXT NOT NULL,
                reporter_lat REAL,
                reporter_lon REAL,
                created_at TEXT NOT NULL
            )
        """)

        columns = connection.execute(
            "PRAGMA table_info(parking_reports)"
        ).fetchall()

        vehicle_column = next(
            (
                column
                for column in columns
                if column["name"] == "vehicle_type"
            ),
            None
        )

        if vehicle_column and vehicle_column["notnull"] == 1:

            connection.execute("""
                ALTER TABLE parking_reports
                RENAME TO parking_reports_old
            """)

            connection.execute("""
                CREATE TABLE parking_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lane_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    vehicle_type TEXT,
                    duration_minutes INTEGER NOT NULL,
                    session_id TEXT NOT NULL,
                    reporter_lat REAL,
                    reporter_lon REAL,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                INSERT INTO parking_reports (
                    id, lane_id, status, vehicle_type,
                    duration_minutes, session_id,
                    reporter_lat, reporter_lon, created_at
                )
                SELECT
                    id, lane_id, status, vehicle_type,
                    duration_minutes, session_id,
                    reporter_lat, reporter_lon, created_at
                FROM parking_reports_old
            """)

            connection.execute("""
                DROP TABLE parking_reports_old
            """)

        connection.commit()
