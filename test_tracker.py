"""Run: python -m unittest -v test_tracker.py"""
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import tracker
import storage
from main import app


class TrackerTests(unittest.TestCase):
    def setUp(self):
        tracker.timer.clear()
        self.data = {"sessions": [], "tasks": [], "goal": 60}

    def tearDown(self):
        tracker.timer.clear()

    def test_pause_resume_and_rating(self):
        with patch("tracker.time.monotonic", return_value=100) as clock:
            tracker.start({"subject": "Math", "mode": "free"})
            clock.return_value = 110
            tracker.timer_action("pause", {}, self.data)
            clock.return_value = 150
            self.assertEqual(tracker.elapsed(), 10)
            tracker.timer_action("resume", {}, self.data)
            clock.return_value = 160
            tracker.timer_action("stop", {}, self.data)
            clock.return_value = 200
            self.assertEqual(tracker.elapsed(), 20)
            with self.assertRaises(ValueError):
                tracker.timer_action("save", {"focus": 11, "understanding": 7}, self.data)
            self.assertTrue(tracker.timer_action("save", {"focus": 8, "understanding": 7}, self.data))
            self.assertEqual(self.data["sessions"][0]["duration"], 20)
            self.assertEqual(self.data["sessions"][0]["focus"], 80)

    def test_countdown(self):
        with patch("tracker.time.monotonic", return_value=10) as clock:
            tracker.start({"subject": "English", "mode": "pomodoro", "minutes": 1})
            clock.return_value = 85
            self.assertEqual(tracker.snapshot()["state"], "rating")
            self.assertEqual(tracker.elapsed(), 60)

    def test_break(self):
        with patch("tracker.time.monotonic", return_value=10) as clock:
            tracker.start({"mode": "break", "minutes": 1})
            clock.return_value = 71
            self.assertEqual(tracker.snapshot()["state"], "done")
            self.assertEqual(self.data["sessions"], [])

    def test_empty_stats(self):
        self.assertEqual(tracker.stats(self.data)["count"], 0)
        self.assertIsNone(tracker.stats(self.data)["focus"])

    def test_storage_and_routes(self):
        with TemporaryDirectory() as folder:
            with patch.object(storage, "DATA_FILE", Path(folder) / "data.json"):
                client = app.test_client()
                self.assertEqual(client.get("/").status_code, 200)
                result = client.post("/api/tasks", json={"action": "add", "title": "Review notes"})
                self.assertEqual(result.status_code, 200)
                task_id = result.json["tasks"][0]["id"]
                client.post("/api/tasks", json={"action": "toggle", "id": task_id})
                self.assertTrue(storage.load_data()["tasks"][0]["done"])
                self.assertEqual(client.post("/api/goal", json={"minutes": 45}).status_code, 200)
                self.assertEqual(storage.load_data()["goal"], 45)
                self.assertEqual(client.post("/api/goal", json={"minutes": 0}).status_code, 400)
                self.assertEqual(client.post("/api/timer", json={"action": "start", "subject": ""}).status_code, 400)


if __name__ == "__main__":
    unittest.main()
