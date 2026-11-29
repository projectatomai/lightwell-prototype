import socket
import unittest
from datetime import datetime, time, timezone
from unittest.mock import patch
from lightwell import Controller, LightState, Schedule, SimulatedLights

class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.lights = SimulatedLights("holiday", "accent")
        self.controller = Controller(self.lights, {"holiday", "accent"})
        self.level = LightState(True, 45, (255, 181, 100))
        self.controller.add_scene("night", {"holiday":self.level, "accent":self.level})
        self.controller.add_schedule(Schedule("evening", time(18), "night"))
        self.now = datetime(2026, 11, 29, 18, 0, tzinfo=timezone.utc)

    def test_local_scene_does_not_open_network_connections(self):
        with patch.object(socket, 'socket', side_effect=AssertionError("unexpected network access")):
            self.assertEqual(self.controller.run_due(self.now), {"evening":{"holiday":"applied","accent":"applied"}})
        self.assertEqual(self.lights.states["holiday"], self.level)
        self.assertEqual(self.lights.states["accent"], self.level)

    def test_unreachable_device_keeps_its_last_state(self):
        before=self.lights.states["accent"]
        self.lights.offline_devices.add("accent")
        self.assertEqual(self.controller.apply("night"), {"holiday":"applied","accent":"unreachable"})
        self.assertEqual(self.lights.states["accent"], before)

    def test_schedule_runs_once_per_day_not_in_earlier_minute(self):
        self.assertFalse(self.controller.run_due(self.now.replace(hour=17, minute=59)))
        self.assertTrue(self.controller.run_due(self.now))
        self.assertFalse(self.controller.run_due(self.now.replace(second=45)))
        self.assertTrue(self.controller.run_due(self.now.replace(day=30)))

    def test_invalid_values_and_unknown_targets(self):
        with self.assertRaises(ValueError): LightState(True, 101, (1,2,3))
        with self.assertRaises(ValueError): LightState(True, 10, (1,2,256))
        with self.assertRaises(ValueError): self.controller.add_scene("bad", {"missing":self.level})
        with self.assertRaises(ValueError): self.controller.add_schedule(Schedule("bad", time(1), "missing"))
        with self.assertRaises(ValueError): self.controller.run_due(self.now.replace(tzinfo=None))

    def test_scene_is_snapshot_not_alias(self):
        desired={"accent":self.level}
        self.controller.add_scene("accent-only", desired)
        desired["holiday"]=self.level
        self.assertEqual(self.controller.apply("accent-only"), {"accent":"applied"})

if __name__ == "__main__":
    unittest.main()
