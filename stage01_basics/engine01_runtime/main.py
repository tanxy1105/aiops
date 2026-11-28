"""课程01：一次分析任务的运行机制（离线模拟）。"""
import json
from dataclasses import dataclass, asdict
from stage01_basics.day01_zscore.main import baseline, zscore, is_anomaly


@dataclass(frozen=True)
class AnalysisTask:
    task_id: str
    resource_id: str
    metric: str
    threshold: float = 3


# 每条时间序列的独立历史基线及当前值；后续替换为只读数据查询接口。
DATA = {
    ('db-01', 'cpu_usage'): ([28, 30, 32, 29, 31], 90),
    ('app-01', 'cpu_usage'): ([48, 50, 52, 49, 51], 51),
}


def execute(task, source=DATA):
    """执行一次检测；缺失或无效数据返回无法评分，而非正常。"""
    result = dict(task=asdict(task), algorithm='zscore', status='unscorable')
    try:
        history, current = source[(task.resource_id, task.metric)]
        mu, sigma = baseline(history)
        score = zscore(current, mu, sigma)
        abnormal = is_anomaly(score, task.threshold)
    except (KeyError, ValueError) as exc:
        return dict(result, reason=str(exc))
    return dict(result, status='anomaly' if abnormal else 'normal',
                value=current, mean=mu, std=sigma, score=score)


def main():
    tasks = [AnalysisTask('t1', 'db-01', 'cpu_usage'),
             AnalysisTask('t2', 'app-01', 'cpu_usage')]
    for task in tasks:
        print(json.dumps(execute(task), ensure_ascii=False))


if __name__ == '__main__':
    main()
