
from datetime import datetime, timezone, timedelta

from parking_logic import calculate_availability

# Fixed time makes our tests reproducible
now = datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)


def create_report(status, age_minutes):
    report_time = now - timedelta(minutes=age_minutes)

    return {
        "status": status,
        "created_at": report_time.isoformat()
    }


# Test 1: Mostly available
available_reports = [
    create_report("available", 2),
    create_report("available", 4),
    create_report("available", 5),
    create_report("occupied", 8),
    create_report("available", 10)
]

# Test 2: Mixed availability
mixed_reports = [
    create_report("available", 5),
    create_report("occupied", 5)
]

# Test 3: Mostly occupied
occupied_reports = [
    create_report("occupied", 2),
    create_report("occupied", 4),
    create_report("occupied", 5),
    create_report("available", 8),
    create_report("occupied", 10)
]

# Test 4: No reports
no_reports = []

tests = [
    ("Mostly available", available_reports),
    ("Mixed availability", mixed_reports),
    ("Mostly occupied", occupied_reports),
    ("No reports", no_reports)
]

for name, reports in tests:

    result = calculate_availability(
        reports,
        now=now
    )

    print("\nTest:", name)
    print("Result:", result["status"])
    print("Availability:", result["availability_percentage"])
    print("Confidence:", result["confidence"])
    print("Recent reports:", result["recent_reports"])
    print("Message:", result["message"])
