import unittest
from datetime import datetime, timezone
from app.logic import distance_m, evaluate_telemetry
from app.models import Telemetry
from app import config

class AuraGuardLogicTests(unittest.TestCase):
    def test_distance_same_point_is_zero(self):
        self.assertAlmostEqual(distance_m(10, 76, 10, 76), 0, places=3)

    def test_inside_geofence(self):
        state = {}
        t = Telemetry(latitude=config.GEOFENCE_CENTER_LAT,
                      longitude=config.GEOFENCE_CENTER_LON, motion=True)
        alerts = evaluate_telemetry(t, state)
        self.assertFalse(state["outside_geofence"])
        self.assertEqual(alerts, [])

    def test_outside_geofence(self):
        state = {}
        t = Telemetry(latitude=config.GEOFENCE_CENTER_LAT + 0.02,
                      longitude=config.GEOFENCE_CENTER_LON + 0.02, motion=True)
        alerts = evaluate_telemetry(t, state)
        self.assertTrue(state["outside_geofence"])
        self.assertTrue(any(a[0] == "GEOFENCE" for a in alerts))

if __name__ == "__main__":
    unittest.main()
