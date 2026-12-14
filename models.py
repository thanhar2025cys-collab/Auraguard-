from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timezone

class Telemetry(BaseModel):
    device_id: str = "AURAGUARD-01"
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    motion: bool = True
    accel_magnitude: Optional[float] = None
    battery_percent: Optional[int] = Field(default=None, ge=0, le=100)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BuzzerCommand(BaseModel):
    enabled: bool
