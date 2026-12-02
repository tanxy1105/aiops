import unittest
from dataclasses import replace
from stage01_basics.engine04_registry.main import demo, Contract
from stage01_basics.engine03_scheduler.main import Schedule, Scheduler


class TestRegistry(unittest.TestCase):
    def setUp(self):
        self.registry, self.source, self.policies = demo()

    def run_policy(self, i=0, **changes):
        return self.registry.execute(replace(self.policies[i], **changes), self.source)

    def test_statistical_route(self):
        r = self.run_policy()
        self.assertEqual(r["status"], "anomaly")
        self.assertAlmostEqual(r["score"], 42.4264068712)
        self.assertEqual(r["baseline_version"], "1")

    def test_model_routes(self):
        for i, origin in [(1, "local"), (2, "pretrained")]:
            r = self.run_policy(i)
            self.assertEqual(r["status"], "anomaly")
            self.assertAlmostEqual(r["score"], 60)
            self.assertEqual(r["model_origin"], origin)
            self.assertTrue(r["simulated"])

    def test_normal(self):
        self.source.rows[-1]["value"] = "0.31"
        self.assertTrue(all(self.run_policy(i)["status"] == "normal" for i in range(3)))

    def test_missing_dependencies(self):
        self.assertEqual(self.run_policy(baseline_key="missing")["status"], "unscorable")
        self.assertEqual(self.run_policy(2, model_key="missing")["status"], "unscorable")
        self.assertEqual(self.run_policy(version="unknown")["status"], "unscorable")

    def test_unpublished_and_mismatched_model(self):
        self.assertEqual(self.run_policy(2, model_key="mock-local")["status"], "unscorable")
        m = self.registry.models["mock-pretrained"]
        self.registry.models[m.key] = replace(m, published=False)
        self.assertEqual(self.run_policy(2)["status"], "unscorable")
        self.registry.models[m.key] = replace(m, contract=Contract(interval=30))
        self.assertEqual(self.run_policy(2)["status"], "unscorable")

    def test_bad_interval_and_window(self):
        self.source.rows[-1]["timestamp"] += 30
        self.assertEqual(self.run_policy()["status"], "unscorable")
        self.source.rows.pop()
        self.assertEqual(self.run_policy()["status"], "unscorable")

    def test_bad_unit(self):
        from stage01_basics.engine02_contracts.main import demo_sources
        source = demo_sources()[1]
        source.rows[-1]["unit"] = "bytes"
        self.assertEqual(self.registry.execute(self.policies[0], source)["status"], "unscorable")

    def test_bad_feature_and_scope(self):
        self.assertEqual(self.run_policy(metric="memory_usage")["status"], "unscorable")
        m = self.registry.models["mock-pretrained"]
        self.registry.models[m.key] = replace(m, resources=("other",))
        self.assertEqual(self.run_policy(2)["status"], "unscorable")

    def test_baseline_time_and_scope(self):
        b = self.registry.baselines["db-cpu"]
        self.registry.baselines[b.key] = replace(b, end_at="2099-01-01T00:00:00Z")
        self.assertEqual(self.run_policy()["status"], "unscorable")
        self.registry.baselines[b.key] = replace(b, resource_id="other")
        self.assertEqual(self.run_policy()["status"], "unscorable")

    def test_scheduler_and_duplicate_registration(self):
        scheduler = Scheduler([Schedule(p, self.source, 60) for p in self.policies],
                              executor=self.registry.execute)
        self.assertEqual(len(scheduler.tick(0)), 3)
        self.assertEqual(scheduler.tick(1), [])
        self.assertEqual(len(scheduler.tick(60)), 3)
        with self.assertRaises(ValueError):
            self.registry.register(self.registry.algorithms[("zscore", "1")])

    def test_invalid_threshold_and_remote(self):
        self.assertEqual(self.run_policy(threshold=0)["status"], "unscorable")
        m = self.registry.models["mock-pretrained"]
        self.registry.models[m.key] = replace(m, execution="remote")
        self.assertEqual(self.run_policy(2)["status"], "unscorable")
