import unittest
from stage01_basics.engine02_contracts.main import AnalysisTask, MockSource, analyze, demo_sources, normalize, utc_time


class TestContracts(unittest.TestCase):
    def setUp(self):
        self.task = AnalysisTask('t1', 'db-01', 'cpu_usage')
        self.a, self.b = demo_sources()

    def test_equivalent_sources(self):
        a, b = analyze(self.task, self.a), analyze(self.task, self.b)
        self.assertEqual(a['status'], 'anomaly')
        self.assertEqual(a['timestamp'], b['timestamp'])
        self.assertAlmostEqual(a['score'], b['score'])
        self.assertEqual(a['value'], 90)

    def test_timezone(self):
        self.assertEqual(utc_time('2026-11-28T12:40:00+08:00'), '2026-11-28T04:40:00Z')
        with self.assertRaises(ValueError):
            utc_time('2026-11-28T12:40:00')

    def test_missing_series(self):
        self.assertEqual(analyze(AnalysisTask('t2','unknown','cpu_usage'), self.a)['status'], 'unscorable')

    def test_invalid_unit(self):
        self.b.rows[-1]['unit'] = 'MB'
        self.assertEqual(analyze(self.task, self.b)['status'], 'unscorable')

    def test_duplicate_timestamp(self):
        self.a.rows.append(self.a.rows[-1])
        self.assertEqual(analyze(self.task, self.a)['status'], 'unscorable')

    def test_out_of_order(self):
        self.a.rows.reverse()
        self.assertEqual(analyze(self.task, self.a)['value'], 90)

    def test_current_excluded(self):
        self.assertAlmostEqual(analyze(self.task, self.a)['mean'], 30)

    def test_invalid_ratio(self):
        self.a.rows[-1]['value'] = '90'
        self.assertEqual(analyze(self.task, self.a)['status'], 'unscorable')
