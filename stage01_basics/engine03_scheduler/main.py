"""课程03：用虚拟时钟演示周期调度，复用课程02的分析接口。"""
import argparse
import json
from dataclasses import dataclass
from stage01_basics.engine02_contracts.main import AnalysisTask, MetricSource, analyze, demo_sources


@dataclass(frozen=True)
class Schedule:
    task: AnalysisTask
    source: MetricSource
    interval: int
    enabled: bool = True

    def __post_init__(self):
        if type(self.interval) is not int or self.interval <= 0:
            raise ValueError('周期必须为正整数秒')


class Scheduler:
    """串行执行；错过多个周期只执行最近一次，不补跑历史任务。"""
    def __init__(self, schedules, executor=analyze):
        self.schedules = list(schedules)
        ids = [s.task.task_id for s in self.schedules]
        if len(set(ids)) != len(ids):
            raise ValueError('任务 ID 不得重复')
        self.next_due = dict.fromkeys(ids, 0)
        self.last_tick = -1
        self.executor = executor

    def tick(self, now):
        if type(now) is not int or now < 0 or now < self.last_tick:
            raise ValueError('虚拟时间必须为非负、非递减整数秒')
        self.last_tick = now
        records = []
        for s in self.schedules:
            tid = s.task.task_id
            due = self.next_due[tid]
            if not s.enabled or now < due:
                continue
            skipped = (now - due) // s.interval
            scheduled = due + skipped * s.interval
            self.next_due[tid] = scheduled + s.interval
            record = dict(task_id=tid, scheduled_at=scheduled, dispatched_at=now,
                          missed=skipped, run_status='completed')
            try:
                record['result'] = self.executor(s.task, s.source)
            except Exception as exc:
                # 单个任务失败不影响其他任务；下一个周期照常执行。
                record.update(run_status='failed', error=str(exc))
            records.append(record)
        return records


def demo_schedules(interval=60):
    a, b = demo_sources()
    return [Schedule(AnalysisTask('fast', 'db-01', 'cpu_usage'), a, interval),
            Schedule(AnalysisTask('slow', 'db-01', 'cpu_usage', 50), b, 120),
            Schedule(AnalysisTask('missing', 'unknown', 'cpu_usage'), a, 120)]


def main():
    parser = argparse.ArgumentParser(description='周期调度虚拟时钟实验')
    parser.add_argument('--seconds', type=int, default=180)
    parser.add_argument('--interval', type=int, default=60)
    parser.add_argument('--tick', type=int, default=1)
    args = parser.parse_args()
    if args.seconds < 0 or args.tick <= 0 or args.interval <= 0:
        parser.error('时长必须非负，周期和步长必须为正')
    scheduler = Scheduler(demo_schedules(args.interval))
    for now in range(0, args.seconds + 1, args.tick):
        for record in scheduler.tick(now):
            print(json.dumps(record, ensure_ascii=False))


if __name__ == '__main__':
    main()
