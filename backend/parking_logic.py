
from datetime import datetime, timezone


def calculate_availability(
    reports,
    now=None,
    freshness_minutes=30
):
    """
    Estimate parking availability using recent user reports.

    Available = 100%
    Limited = 50%
    Full / Occupied = 0%

    Recent reports receive higher weight.
    Expired and future reports are ignored.
    """

    if now is None:
        now = datetime.now(timezone.utc)

    availability_weights = {
        "available": 1.0,
        "limited": 0.5,
        "full": 0.0,
        "occupied": 0.0
    }

    total_weight = 0.0
    available_weight = 0.0
    recent_count = 0

    for report in reports:

        status = report.get("status")

        if status not in availability_weights:
            continue

        try:
            report_time = datetime.fromisoformat(
                report["created_at"].replace("Z", "+00:00")
            )

            if report_time.tzinfo is None:
                report_time = report_time.replace(
                    tzinfo=timezone.utc
                )

            age_minutes = (
                now - report_time
            ).total_seconds() / 60

        except (ValueError, TypeError, KeyError):
            continue

        if age_minutes < 0 or age_minutes > freshness_minutes:
            continue

        weight = 1 - (age_minutes / freshness_minutes)

        recent_count += 1
        total_weight += weight

        available_weight += (
            availability_weights[status] * weight
        )

    if recent_count == 0 or total_weight == 0:
        return {
            "status": "unknown",
            "availability_percentage": None,
            "confidence": "none",
            "recent_reports": 0,
            "message": "No recent parking reports available."
        }

    availability = (
        available_weight / total_weight
    ) * 100

    if availability >= 70:
        status = "green"
        message = "Parking is likely available."

    elif availability <= 30:
        status = "red"
        message = "Parking is likely occupied."

    else:
        status = "orange"
        message = "Parking availability is limited or uncertain."

    if recent_count >= 5:
        confidence = "high"
    elif recent_count >= 2:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "status": status,
        "availability_percentage": round(availability, 2),
        "confidence": confidence,
        "recent_reports": recent_count,
        "message": message
    }
