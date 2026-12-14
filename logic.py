from math import radians, sin, cos, sqrt, atan2
from datetime import datetime, timezone, timedelta
from . import config

def distance_m(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = radians(lat1), radians(lat2)
    dp = radians(lat2-lat1)
    dl = radians(lon2-lon1)
    a = sin(dp/2)**2 + cos(p1)*cos(p2)*sin(dl/2)**2
    return 2*r*atan2(sqrt(a), sqrt(1-a))

def evaluate_telemetry(data, state):
    alerts = []
    lat, lon = data.latitude, data.longitude
    if lat is not None and lon is not None:
        d = distance_m(config.GEOFENCE_CENTER_LAT, config.GEOFENCE_CENTER_LON, lat, lon)
        state["distance_m"] = round(d, 1)
        state["outside_geofence"] = d > config.GEOFENCE_RADIUS_M
        if state["outside_geofence"]:
            alerts.append(("GEOFENCE", f"Device is {d:.0f} m from the safe-zone centre (limit {config.GEOFENCE_RADIUS_M:.0f} m)."))
    else:
        state["distance_m"] = None
        state["outside_geofence"] = None

    if data.motion:
        state["last_motion_at"] = data.timestamp
        state["inactive_seconds"] = 0
    else:
        last = state.get("last_motion_at") or data.timestamp
        inactive = max(0, (data.timestamp-last).total_seconds())
        state["inactive_seconds"] = int(inactive)
        if inactive >= config.INACTIVITY_ALERT_SECONDS:
            alerts.append(("INACTIVITY", f"No movement reported for {inactive/60:.0f} minutes."))

    state["last_seen"] = data.timestamp
    state["device_id"] = data.device_id
    state["latitude"] = lat
    state["longitude"] = lon
    state["motion"] = data.motion
    state["accel_magnitude"] = data.accel_magnitude
    state["battery_percent"] = data.battery_percent
    return alerts
