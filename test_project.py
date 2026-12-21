import os
import unittest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "events")
import django
from django.test import Client

django.setup()


class ScheduleTests(unittest.TestCase):
    def test_active_events(self):
        events = Client().get("/events/").json()["events"]
        self.assertEqual(len(events), 2)
        self.assertIn("Git Night", events)
        # Add a regression check here.
        self.assertEqual(events[0], "Python Lab")
