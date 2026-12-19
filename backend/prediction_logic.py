
from datetime import datetime, timezone, timedelta


def predict_availability(reports, now=None, minimum_reports=5):

    if now is None:
        now = datetime.now(timezone.utc)

    cutoff = now - timedelta(hours=24)

    available_count = 0
    occupied_count = 0

    for report in reports:

        try:
            report_time = datetime.fromisoformat(
                report["created_at"].replace("Z", "+00:00")
            )

            if report_time.tzinfo is None:
                report_time = report_time.replace(
                    tzinfo=timezone.utc
                )

        except (ValueError, TypeError, KeyError):
            continue

        if report_time < cutoff or report_time > now:
            continue

        if report["status"] == "available":
            available_count += 1

        elif report["status"] == "occupied":
            occupied_count += 1

    total_reports = available_count + occupied_count

    # Check whether sufficient data is available
    if total_reports < minimum_reports:
        return {
            "prediction_status": "insufficient_data",
            "estimated_likelihood_percentage": None,
            "confidence": "insufficient",
            "reports_analyzed": total_reports,
            "message": "Not enough recent reports to estimate parking availability."
        }

    # Calculate rule-based availability estimate
    likelihood = (
        available_count / total_reports
    ) * 100

    if likelihood >= 70:
        prediction = "high"
        message = "Parking availability is likely to be high."

    elif likelihood <= 30:
        prediction = "low"
        message = "Parking availability is likely to be low."

    else:
        prediction = "moderate"
        message = "Parking availability is uncertain."

    if total_reports >= 20:
        confidence = "high"
    elif total_reports >= 10:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "prediction_status": prediction,
        "estimated_likelihood_percentage": round(likelihood, 2),
        "confidence": confidence,
        "reports_analyzed": total_reports,
        "message": message,
        "method": "rule_based_estimate"
    }
