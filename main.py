from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from datetime import datetime, timezone
from collections import deque
from threading import Lock
from .models import Telemetry, BuzzerCommand
from .logic import evaluate_telemetry
from . import config

ROOT = Path(__file__).parent
app = FastAPI(title="AuraGuard API", version="1.0.0",
              description="Prototype backend for AuraGuard wearable safety monitoring.")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

state = {
    "device_id": "AURAGUARD-01", "latitude": None, "longitude": None,
    "last_seen": None, "last_motion_at": None, "motion": None,
    "accel_magnitude": None, "battery_percent": None, "distance_m": None,
    "outside_geofence": None, "inactive_seconds": 0, "buzzer": False,
}
events = deque(maxlen=100)
commands = deque()
lock = Lock()

def add_event(kind, message):
    events.appendleft({"type": kind, "message": message,
                       "time": datetime.now(timezone.utc).isoformat()})

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/status")
def get_status():
    with lock:
        result = dict(state)
        last = result.get("last_seen")
        if last:
            age = (datetime.now(timezone.utc) - last).total_seconds()
            result["online"] = age <= config.DEVICE_OFFLINE_SECONDS
            result["last_seen"] = last.isoformat()
        else:
            result["online"] = False
        if result.get("last_motion_at"):
            result["last_motion_at"] = result["last_motion_at"].isoformat()
        result["safe_zone_radius_m"] = config.GEOFENCE_RADIUS_M
        result["safe_zone_center"] = {
            "latitude": config.GEOFENCE_CENTER_LAT,
            "longitude": config.GEOFENCE_CENTER_LON
        }
        return result

@app.post("/api/telemetry")
def receive_telemetry(data: Telemetry):
    with lock:
        alerts = evaluate_telemetry(data, state)
        for kind, message in alerts:
            if not events or events[0]["message"] != message:
                add_event(kind, message)
        return {"ok": True, "alerts": [{"type": k, "message": m} for k, m in alerts]}

@app.get("/api/events")
def get_events():
    return list(events)

@app.post("/api/commands/buzzer")
def buzzer(command: BuzzerCommand):
    with lock:
        state["buzzer"] = command.enabled
        commands.append({"command": "BUZZER", "enabled": command.enabled})
        add_event("COMMAND", f"Buzzer {'ON' if command.enabled else 'OFF'} command queued.")
    return {"ok": True, "buzzer": command.enabled}

@app.get("/api/commands/next")
def next_command():
    with lock:
        if commands:
            return commands.popleft()
        return {"command": "NONE"}

@app.post("/api/demo")
def demo(mode: str = "near"):
    samples = {
        "near": (config.GEOFENCE_CENTER_LAT + 0.0005, config.GEOFENCE_CENTER_LON + 0.0005, True),
        "outside": (config.GEOFENCE_CENTER_LAT + 0.0100, config.GEOFENCE_CENTER_LON + 0.0100, True),
        "inactive": (config.GEOFENCE_CENTER_LAT, config.GEOFENCE_CENTER_LON, False),
    }
    if mode not in samples:
        raise HTTPException(status_code=400, detail="mode must be near, outside, or inactive")
    lat, lon, motion = samples[mode]
    data = Telemetry(latitude=lat, longitude=lon, motion=motion,
                     accel_magnitude=1.0 if motion else 0.02, battery_percent=87)
    return receive_telemetry(data)

@app.get("/health")
def health():
    return {"status": "ok"}
