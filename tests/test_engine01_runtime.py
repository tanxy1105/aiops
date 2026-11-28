import unittest
from stage01_basics.engine01_runtime.main import AnalysisTask, execute


class TestEngineRuntime(unittest.TestCase):
    def test_anomaly(self):
        self.assertEqual(execute(AnalysisTask('t1', 'db-01', 'cpu_usage'))['status'], 'anomaly')

    def test_normal(self):
        self.assertEqual(execute(AnalysisTask('t2', 'app-01', 'cpu_usage'))['status'], 'normal')

    def test_missing_series(self):
        self.assertEqual(execute(AnalysisTask('t3', 'unknown', 'cpu_usage'))['status'], 'unscorable')

    def test_zero_std(self):
        task = AnalysisTask('t4', 'db-01', 'cpu_usage')
        self.assertEqual(execute(task, {('db-01', 'cpu_usage'): ([30, 30], 90)})['status'], 'unscorable')

    def test_task_policy(self):
        self.assertEqual(execute(AnalysisTask('t5', 'db-01', 'cpu_usage', 100))['status'], 'normal')
