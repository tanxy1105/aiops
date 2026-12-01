import unittest
from stage01_basics.engine03_scheduler.main import Schedule, Scheduler, demo_schedules


class TestScheduler(unittest.TestCase):
    def test_two_intervals(self):
        scheduler = Scheduler(demo_schedules()[:2])
        self.assertEqual([r['task_id'] for r in scheduler.tick(0)], ['fast', 'slow'])
        self.assertEqual(scheduler.tick(59), [])
        self.assertEqual([r['task_id'] for r in scheduler.tick(60)], ['fast'])
        self.assertEqual([r['task_id'] for r in scheduler.tick(120)], ['fast', 'slow'])

    def test_repeated_tick(self):
        scheduler = Scheduler(demo_schedules())
        scheduler.tick(0)
        self.assertEqual(scheduler.tick(0), [])

    def test_missed_cycles(self):
        scheduler = Scheduler(demo_schedules()[:1])
        scheduler.tick(0)
        record, = scheduler.tick(190)
        self.assertEqual((record['scheduled_at'], record['dispatched_at'], record['missed']), (180, 190, 2))
        self.assertEqual(scheduler.next_due['fast'], 240)

    def test_disabled(self):
        s = demo_schedules()[0]
        self.assertEqual(Scheduler([Schedule(s.task, s.source, 60, False)]).tick(0), [])

    def test_invalid_config(self):
        s = demo_schedules()[0]
        with self.assertRaises(ValueError):
            Schedule(s.task, s.source, 0)
        with self.assertRaises(ValueError):
            Scheduler([s, s])

    def test_backward_clock(self):
        scheduler = Scheduler([])
        scheduler.tick(10)
        with self.assertRaises(ValueError):
            scheduler.tick(9)

    def test_failure_isolation_and_next_run(self):
        def executor(task, source):
            if task.task_id == 'fast':
                raise RuntimeError('simulated failure')
            return {'status': 'normal'}
        scheduler = Scheduler(demo_schedules()[:2], executor)
        self.assertEqual([r['run_status'] for r in scheduler.tick(0)], ['failed', 'completed'])
        self.assertEqual(scheduler.tick(60)[0]['run_status'], 'failed')

    def test_real_executor_status(self):
        records = Scheduler(demo_schedules()).tick(0)
        self.assertEqual([r['run_status'] for r in records], ['completed'] * 3)
        self.assertEqual([r['result']['status'] for r in records], ['anomaly', 'normal', 'unscorable'])
