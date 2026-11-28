"""课程02：只读数据适配与统一分析接口（模拟 CPU 数据）。"""
import json
import math
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Protocol
from stage01_basics.engine01_runtime.main import AnalysisTask, execute


@dataclass(frozen=True)
class MetricPoint:
    resource_id: str
    metric: str
    timestamp: str
    value: float
    unit: str
    source: str


class MetricSource(Protocol):
    def query(self, resource_id: str, metric: str) -> list[MetricPoint]: ...


def utc_time(value):
    dt = (datetime.fromtimestamp(value, timezone.utc) if isinstance(value, (int, float))
          else datetime.fromisoformat(value.replace('Z', '+00:00')))
    if dt.tzinfo is None:
        raise ValueError('时间必须包含时区')
    return dt.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z')


def normalize(row, kind):
    if kind == 'ratio':
        resource, metric, time, value = row['instance'], row['metric'], row['timestamp'], float(row['value'])
        if metric != 'cpu_usage_ratio' or not 0 <= value <= 1:
            raise ValueError('只接受 0~1 CPU 比例')
        value *= 100
    elif kind == 'percent':
        resource, metric, time, value = row['deviceId'], row['metricName'], row['time'], float(row['value'])
        if metric != 'cpu_usage' or row['unit'] != '%' or not 0 <= value <= 100:
            raise ValueError('只接受 0~100 CPU 百分数')
    else:
        raise ValueError('未知数据源格式')
    if not isinstance(resource, str) or not resource or not math.isfinite(value):
        raise ValueError('资源 ID 或数值无效')
    return MetricPoint(resource, 'cpu_usage', utc_time(time), value, '%', kind)


class MockSource:
    def __init__(self, rows, kind):
        self.rows, self.kind = rows, kind

    def query(self, resource_id, metric):
        points = [normalize(row, self.kind) for row in self.rows]
        return sorted((p for p in points if (p.resource_id, p.metric) == (resource_id, metric)),
                      key=lambda p: datetime.fromisoformat(p.timestamp.replace('Z', '+00:00')))


def analyze(task, source: MetricSource):
    try:
        points = source.query(task.resource_id, task.metric)
        if len(points) < 3 or len({p.timestamp for p in points}) != len(points):
            raise ValueError('历史不足或存在重复时间点')
        if any((p.resource_id, p.metric, p.unit) != (task.resource_id, task.metric, '%') for p in points):
            raise ValueError('时间序列标识或单位不一致')
        result = execute(task, {(task.resource_id, task.metric): ([p.value for p in points[:-1]], points[-1].value)})
        return dict(result, timestamp=points[-1].timestamp, source=points[-1].source, unit=points[-1].unit)
    except (KeyError, ValueError, TypeError, OverflowError, OSError) as exc:
        return dict(task=asdict(task), algorithm='zscore', status='unscorable', reason=str(exc))


def demo_sources():
    values = [28, 30, 32, 29, 31, 90]
    a = [dict(instance='db-01', metric='cpu_usage_ratio', timestamp=1795831200+i*60, value=str(v/100)) for i,v in enumerate(values)]
    b = [dict(deviceId='db-01', metricName='cpu_usage', time=utc_time(1795831200+i*60), value=v, unit='%') for i,v in enumerate(values)]
    return MockSource(a, 'ratio'), MockSource(b, 'percent')


def main():
    task = AnalysisTask('t1', 'db-01', 'cpu_usage')
    for source in demo_sources():
        print(json.dumps(analyze(task, source), ensure_ascii=False))
    print(json.dumps(analyze(AnalysisTask('t2', 'unknown', 'cpu_usage'), demo_sources()[0]), ensure_ascii=False))


if __name__ == '__main__':
    main()
