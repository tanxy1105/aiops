"""课程04：注册算法，绑定独立基线或模型，复用数据源和调度器。"""
import argparse
import json
import math
from dataclasses import dataclass, asdict, replace
from datetime import datetime
from statistics import mean
from typing import Callable

from stage01_basics.day01_zscore.main import baseline, zscore, is_anomaly
from stage01_basics.engine02_contracts.main import MetricSource, demo_sources
from stage01_basics.engine03_scheduler.main import Schedule, Scheduler


@dataclass(frozen=True)
class Contract:
    features: tuple = ("cpu_usage",)
    units: tuple = ("%",)
    interval: int = 60
    window: int = 6
    layout: str = "time,feature"
    accepts_mask: bool = False
    horizon: int = 0  # 检测而非预测
    preprocessing: str = "canonical_percent"
    output: str = "absolute_zscore"


@dataclass(frozen=True)
class Algorithm:
    key: str
    version: str
    dependency: str  # baseline / model
    contract: Contract
    score: Callable
    training: str  # baseline_only / local_fit / optional_finetune
    model_origin: str = "none"


@dataclass(frozen=True)
class Baseline:
    key: str
    version: str
    resource_id: str
    metric: str
    unit: str
    interval: int
    end_at: str
    mu: float
    sigma: float


@dataclass(frozen=True)
class Model:
    key: str
    version: str
    algorithm: str
    algorithm_version: str
    origin: str  # local / pretrained
    execution: str  # local / remote
    contract: Contract
    resources: tuple
    published: bool
    simulated: bool = True


@dataclass(frozen=True)
class Policy:
    task_id: str
    resource_id: str
    metric: str
    algorithm: str
    version: str = "1"
    threshold: float = 3
    baseline_key: str = ""
    model_key: str = ""
    policy_version: str = "1"


def instant(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("timestamp needs timezone")
    return dt


def validate(points, task, contract):
    # 仅支持六点、单特征、无缺失值的检测契约。
    if len(points) != contract.window:
        raise ValueError("window mismatch")
    if contract.features != (task.metric,) or len(contract.units) != 1:
        raise ValueError("feature mismatch")
    for p in points:
        if (p.resource_id, p.metric, p.unit) != (
            task.resource_id, task.metric, contract.units[0]
        ):
            raise ValueError("resource/feature/unit mismatch")
        if not math.isfinite(p.value) or not 0 <= p.value <= 100:
            raise ValueError("invalid sample")
    times = [instant(p.timestamp) for p in points]
    if any((b-a).total_seconds() != contract.interval for a,b in zip(times,times[1:])):
        raise ValueError("sampling interval mismatch")


class Registry:
    def __init__(self):
        self.algorithms = {}
        self.baselines = {}
        self.models = {}

    def register(self, algorithm):
        key = (algorithm.key, algorithm.version)
        if key in self.algorithms:
            raise ValueError("duplicate algorithm/version")
        self.algorithms[key] = algorithm

    def execute(self, task, source: MetricSource):
        result = dict(task=asdict(task), status="unscorable")
        try:
            algo = self.algorithms[(task.algorithm, task.version)]
            result.update(algorithm=algo.key, algorithm_version=algo.version,
                          output=algo.contract.output)
            if not math.isfinite(task.threshold) or task.threshold <= 0:
                raise ValueError("invalid threshold")
            points = source.query(task.resource_id, task.metric)
            validate(points, task, algo.contract)
            result.update(timestamp=points[-1].timestamp, source=points[-1].source,
                          unit=points[-1].unit, value=points[-1].value)
            if algo.dependency == "baseline":
                if task.model_key:
                    raise ValueError("unexpected model binding")
                dep = self.baselines[task.baseline_key]
                if (dep.resource_id, dep.metric, dep.unit, dep.interval) != (
                    task.resource_id, task.metric, points[-1].unit, algo.contract.interval
                ) or instant(dep.end_at) >= instant(points[-1].timestamp):
                    raise ValueError("baseline scope/time mismatch")
                result.update(baseline_id=dep.key, baseline_version=dep.version)
            elif algo.dependency == "model":
                if task.baseline_key:
                    raise ValueError("unexpected baseline binding")
                dep = self.models[task.model_key]
                if not dep.published or (dep.algorithm, dep.algorithm_version) != (
                    algo.key, algo.version
                ) or dep.contract != algo.contract or dep.origin != algo.model_origin:
                    raise ValueError("model unavailable or incompatible")
                if task.resource_id not in dep.resources:
                    raise ValueError("model scope mismatch")
                if dep.execution != "local" or not dep.simulated:
                    raise ValueError("real/remote inference not implemented")
                result.update(model_id=dep.key, model_version=dep.version,
                              model_origin=dep.origin, execution=dep.execution,
                              simulated=True)
            else:
                raise ValueError("unknown dependency")
            score = algo.score(points, dep)
            if not math.isfinite(score) or score < 0:
                raise ValueError("invalid score")
            return dict(result, score=score,
                        status="anomaly" if is_anomaly(score, task.threshold) else "normal")
        except (KeyError, ValueError, TypeError, OverflowError, OSError) as exc:
            return dict(result, reason=str(exc))


def statistical_score(points, dep):
    return abs(zscore(points[-1].value, dep.mu, dep.sigma))


def mock_score(points, dep):
    """模拟重建误差接口，绝非真实 ML 推理；只演示路由和结果语义。"""
    return abs(points[-1].value - mean(p.value for p in points[:-1]))


def demo():
    source = demo_sources()[0]
    points = source.query("db-01", "cpu_usage")
    mu, sigma = baseline([p.value for p in points[:-1]])
    registry = Registry()
    contract = Contract()
    registry.register(Algorithm("zscore", "1", "baseline", contract,
                                statistical_score, "baseline_only"))
    mock = replace(contract, output="mock_absolute_error_percentage_points")
    for key, origin, training in [
        ("mock-local", "local", "local_fit"),
        ("mock-pretrained", "pretrained", "optional_finetune"),
    ]:
        registry.register(Algorithm(key, "1", "model", mock, mock_score, training, origin))
        registry.models[key] = Model(key, "1", key, "1", origin, "local",
                                     mock, ("db-01",), True)
    registry.baselines["db-cpu"] = Baseline(
        "db-cpu", "1", "db-01", "cpu_usage", "%", 60,
        points[-2].timestamp, mu, sigma)
    policies = [
        Policy("stat", "db-01", "cpu_usage", "zscore", baseline_key="db-cpu"),
        Policy("local", "db-01", "cpu_usage", "mock-local", threshold=20, model_key="mock-local"),
        Policy("pretrained", "db-01", "cpu_usage", "mock-pretrained",
               threshold=20, model_key="mock-pretrained"),
    ]
    return registry, source, policies


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=["default", "missing-model", "bad-interval",
                                           "unpublished", "normal"], default="default")
    args = parser.parse_args()
    registry, source, policies = demo()
    if args.case == "missing-model":
        policies[2] = replace(policies[2], model_key="missing")
    if args.case == "unpublished":
        registry.models["mock-pretrained"] = replace(
            registry.models["mock-pretrained"], published=False)
    if args.case == "bad-interval":
        source.rows[-1]["timestamp"] += 30
    if args.case == "normal":
        source.rows[-1]["value"] = "0.31"
    scheduler = Scheduler([Schedule(p, source, 60) for p in policies],
                          executor=registry.execute)
    for record in scheduler.tick(0):
        print(json.dumps(record, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
