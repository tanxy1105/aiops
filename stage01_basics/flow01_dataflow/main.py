"""流程第一课：指标 → 检测结果 → 异常事件 → 告警。"""
import argparse
import json
import math
from dataclasses import asdict, dataclass

from stage01_basics.day01_zscore.main import HISTORY, baseline, zscore, is_anomaly


@dataclass(frozen=True)
class MetricSample:
    sample_id: str
    resource_id: str
    metric: str
    timestamp: str
    value: float
    unit: str = '%'


@dataclass(frozen=True)
class DetectionResult:
    sample: MetricSample
    score: float
    threshold: float
    abnormal: bool


@dataclass(frozen=True)
class AnomalyEvent:
    event_id: str
    detection: DetectionResult
    event_type: str = 'metric_anomaly'


@dataclass(frozen=True)
class Alert:
    alert_id: str
    event_id: str
    resource_id: str
    metric: str
    timestamp: str
    severity: str
    status: str = 'firing'


def detect(sample, history, threshold=3):
    """检测与告警策略解耦；无效基线由上层处理，不视为正常。"""
    score = zscore(sample.value, *baseline(history))
    return DetectionResult(sample, score, threshold, is_anomaly(score, threshold))


def to_event(result):
    if not result.abnormal:
        return None
    return AnomalyEvent('evt-' + result.sample.sample_id, result)


def to_alert(event, alert_min=80):
    """教学规则：仅对 CPU 高值异常且达到通知阈值的事件创建告警。"""
    if not math.isfinite(alert_min) or not 0 <= alert_min <= 100:
        raise ValueError('CPU 告警阈值必须在 0 到 100 之间')
    sample = event.detection.sample
    if sample.metric != 'cpu_usage' or sample.unit != '%' or sample.value < alert_min or event.detection.score <= 0:
        return None
    return Alert('alert-' + event.event_id, event.event_id, sample.resource_id,
                 sample.metric, sample.timestamp, 'warning')


def run(samples, history, threshold=3, alert_min=80):
    results, events, alerts = [], [], []
    for sample in samples:
        result = detect(sample, history, threshold)
        results.append(result)
        event = to_event(result)
        if event is not None:
            events.append(event)
            alert = to_alert(event, alert_min)
            if alert is not None:
                alerts.append(alert)
    return results, events, alerts


def demo_samples():
    return [MetricSample(f's{i}', 'db-01', 'cpu_usage', f'2026-01-01T10:0{i}:00Z', value)
            for i, value in enumerate([30, 55, 90], 1)]


def main():
    parser = argparse.ArgumentParser(description='智能运维数据流实验')
    parser.add_argument('--alert-min', type=float, default=80)
    args = parser.parse_args()
    results, events, alerts = run(demo_samples(), HISTORY, alert_min=args.alert_min)
    for name, rows in [('检测结果', results), ('异常事件', events), ('告警', alerts)]:
        print(f'{name}: {len(rows)} 条')
        for row in rows:
            print(json.dumps(asdict(row), ensure_ascii=False))
    print(f'汇总: 指标 {len(results)}，异常事件 {len(events)}，告警 {len(alerts)}')


if __name__ == '__main__':
    main()
