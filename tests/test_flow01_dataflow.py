import unittest

from stage01_basics.day01_zscore.main import HISTORY
from stage01_basics.flow01_dataflow.main import demo_samples, detect, to_event, to_alert, run


class TestDataFlow(unittest.TestCase):
    def test_normal_no_event(self):
        self.assertIsNone(to_event(detect(demo_samples()[0], HISTORY)))

    def test_anomaly_without_alert(self):
        event = to_event(detect(demo_samples()[1], HISTORY))
        self.assertIsNotNone(event)
        self.assertIsNone(to_alert(event))

    def test_alert_keeps_event_id(self):
        event = to_event(detect(demo_samples()[2], HISTORY))
        alert = to_alert(event)
        self.assertEqual(alert.event_id, event.event_id)
        self.assertEqual(alert.resource_id, 'db-01')

    def test_policy_changes_alerts_not_events(self):
        _, events1, alerts1 = run(demo_samples(), HISTORY, alert_min=80)
        _, events2, alerts2 = run(demo_samples(), HISTORY, alert_min=50)
        self.assertEqual(events1, events2)
        self.assertEqual((len(alerts1), len(alerts2)), (1, 2))

    def test_zero_std_is_not_normal(self):
        with self.assertRaises(ValueError):
            detect(demo_samples()[2], [30, 30, 30])

    def test_invalid_alert_min(self):
        event = to_event(detect(demo_samples()[2], HISTORY))
        with self.assertRaises(ValueError):
            to_alert(event, 101)


if __name__ == '__main__':
    unittest.main()
