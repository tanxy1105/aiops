import unittest

from stage01_basics.day02_rolling_zscore.main import CPU, detect


class TestRollingZScore(unittest.TestCase):
    def test_warmup(self):
        rows = detect(CPU, 5)
        self.assertEqual(len(rows), len(CPU))
        self.assertTrue(all(r['status'] == '预热' for r in rows[:5]))
        self.assertIsNone(rows[4]['score'])

    def test_current_excluded(self):
        row = detect([28, 30, 32, 100], 3)[3]
        self.assertEqual(row['mean'], 30)
        self.assertEqual(row['status'], '异常')

    def test_window_moves(self):
        rows = detect(CPU, 5)
        self.assertEqual(rows[5]['mean'], 30)
        self.assertEqual(rows[6]['mean'], 34)

    def test_fixed_baseline(self):
        rows = detect(CPU, 5, dynamic=False)
        self.assertTrue(all(r['mean'] == 30 for r in rows[5:]))

    def test_adapts_and_detects_spike(self):
        rolling = detect(CPU, 5)
        fixed = detect(CPU, 5, dynamic=False)
        self.assertEqual(rolling[10]['status'], '正常')
        self.assertEqual(fixed[10]['status'], '异常')
        self.assertEqual(rolling[14]['status'], '异常')

    def test_constant_window(self):
        row = detect([30, 30, 30, 80], 3)[3]
        self.assertEqual(row['status'], '无法评分')
        self.assertIsNone(row['score'])

    def test_invalid_input(self):
        for window in [0, 1, 2.5]:
            with self.assertRaises(ValueError):
                detect(CPU, window)
        with self.assertRaises(ValueError):
            detect(CPU, 5, 0)
        with self.assertRaises(ValueError):
            detect([float('nan')], 2)

    def test_no_future_leakage(self):
        self.assertEqual(detect(CPU[:9], 5), detect(CPU, 5)[:9])


if __name__ == '__main__':
    unittest.main()
