# AuraGuard – Working Prototype

A runnable software prototype based on the uploaded AuraGuard report:
- FastAPI backend
- Browser dashboard (works on a phone or computer)
- GPS location updates and 500 m geofence
- Motion/inactivity status
- Remote buzzer command queue
- Demo simulator so the project can be tested without ESP32 hardware
- Optional ESP32 firmware starter

> Important: the PDF describes the architecture and requirements, but it does not contain complete source-code listings. This ZIP is a newly implemented working prototype based on those requirements. The dashboard and backend run locally; real GPS/MPU6050/GSM operation requires the listed hardware, wiring, network access and firmware configuration. It is not a certified safety device and must not replace supervision.

## 1. Requirements
- Python 3.10+
- Internet only for installing Python packages (not needed after installation)
- Optional: ESP32, NEO-6M GPS, MPU6050, buzzer

## 2. Run on Windows
1. Extract this ZIP.
2. Open the extracted `AuraGuard_Working_Project` folder in VS Code.
3. Open Terminal in that folder.
4. Run:

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

5. Open `http://127.0.0.1:8000` in your browser.
6. Press **Start Demo** to send sample telemetry. Use **Move outside zone** to test the geofence alert. Use **Buzzer ON/OFF** to test remote commands.

## 3. Run on macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open `http://127.0.0.1:8000`.

## 4. API endpoints
- `GET /api/status` – latest device status
- `POST /api/telemetry` – submit device telemetry
- `GET /api/events` – alert/event history
- `POST /api/commands/buzzer` – queue buzzer ON/OFF
- `GET /api/commands/next` – ESP32 polls next pending command
- `POST /api/demo` – create demo telemetry

Example telemetry:
```json
{
  "device_id": "AURAGUARD-01",
  "latitude": 10.9984,
  "longitude": 76.9558,
  "motion": true,
  "accel_magnitude": 1.04,
  "battery_percent": 85
}
```

## 5. Configure safety zone
The default reference point is a demo location. Set your own centre in `app/config.py` using `GEOFENCE_CENTER_LAT` and `GEOFENCE_CENTER_LON`. Radius defaults to 500 metres.

## 6. Hardware notes
The PDF does not specify a definitive pin map. `firmware/auraguard_esp32.ino` uses configurable example pins:
- GPS UART2 RX=16, TX=17
- MPU6050 I2C SDA=21, SCL=22
- Buzzer GPIO=25

Check your actual circuit before connecting. SIM900A requires a suitable high-current supply and correct level/interface handling; do not power it from the ESP32 3.3 V pin. GSM network compatibility varies by region/operator. GSM/SMS/call code is intentionally not activated by default.

## 7. Run tests
```bash
python -m unittest discover -s tests -v
```

## 8. Limitations
- Demo mode simulates sensor input.
- Real hardware firmware is a starter and may need pin, power, library and endpoint adjustments.
- Browser geofence alerts use the configured reference location.
- No cloud hosting, authentication, encryption, SMS/calling or production deployment is configured.
