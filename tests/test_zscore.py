import unittest
from stage01_basics.day01_zscore.main import baseline, zscore, is_anomaly, HISTORY


class TestZScore(unittest.TestCase):
    def test_baseline(self):
        mu, sigma = baseline(HISTORY)
        self.assertEqual(mu, 30)
        self.assertAlmostEqual(sigma ** 2, 3)

    def test_normal(self):
        self.assertFalse(is_anomaly(zscore(32, *baseline(HISTORY))))

    def test_high_anomaly(self):
        self.assertTrue(is_anomaly(zscore(70, *baseline(HISTORY))))

    def test_low_anomaly(self):
        self.assertTrue(is_anomaly(zscore(10, *baseline(HISTORY))))

    def test_threshold_boundary(self):
        self.assertFalse(is_anomaly(3))
        self.assertTrue(is_anomaly(-3.01))

    def test_empty_history(self):
        with self.assertRaises(ValueError):
            baseline([])

    def test_constant_history(self):
        with self.assertRaises(ValueError):
            zscore(31, *baseline([30, 30, 30]))

    def test_invalid_threshold(self):
        with self.assertRaises(ValueError):
            is_anomaly(1, 0)


if __name__ == '__main__':
    unittest.main()
