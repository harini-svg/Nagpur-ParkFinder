
from pydantic import BaseModel
from typing import Literal, Optional


class ParkingReport(BaseModel):

    lane_id: str

    status: Literal[
        "available",
        "limited",
        "full",
        "occupied"
    ]

    vehicle_type: Optional[
        Literal[
            "two_wheeler",
            "four_wheeler"
        ]
    ] = None

    duration_minutes: Literal[15, 30, 60, 120]

    session_id: Optional[str] = None

    reporter_lat: Optional[float] = None

    reporter_lon: Optional[float] = None
