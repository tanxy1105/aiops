# 课程03：分析任务与任务调度

教材：《智能运维实践》2.3 场景实现、2.4 能力域，印刷页14–15（PDF28–29）。场景表说明异常发现、故障预测和根因定位的业务需求；以下调度设计是工程补充。

## 核心流程
任务配置（Schedule 包装已有 AnalysisTask 和 MetricSource）→ Scheduler.tick(now) 检查是否到期 → 复用课程02 analyze → 返回执行记录和分析结果。调度器不计算异常分数。

本例用虚拟整数秒，从0秒首次执行，串行运行。fast 周期60秒、slow 和 missing 周期120秒。fast 与 slow 检测同一模拟资源，阈值分别3和50，用于演示独立任务策略；missing 查询不存在的资源。run_status 表示执行是否抛出异常，result.status 表示分析结论；unscorable 不等于 normal。错过多个周期只执行最近一次，记录 missed，失败不影响其他任务，下个周期照常调度而非立即重试。

## 实践（20–30分钟）
项目根目录执行：
```bash
python -m stage01_basics.engine03_scheduler.main
python -m stage01_basics.engine03_scheduler.main --interval 30
python -m stage01_basics.engine03_scheduler.main --seconds 190 --tick 190
python -m unittest discover -s tests -p test_engine03_scheduler.py -v
```
默认180秒（含0、180）输出8条记录：fast 4次，slow 2次，missing 2次。fast 周期30秒时总计11条。跳到190秒时，fast 最近应执行180秒，跳过60、120秒两次，下一次240秒。观察 scheduled_at、dispatched_at、missed、run_status、result.status。预期专项8项通过。

复习：一个每60秒执行的检测任务在0秒执行后，调度器直到190秒才恢复，本例应执行几次、记录多少个错过周期？为什么实时检测与历史回放的补跑策略可能不同？

## 边界
虚拟时钟不等待真实时间，不是常驻调度服务；重复查询的是相同静态样本，不是实时检测，未实现按调度时间查询历史数据、并发、跨进程防重、持久化、超时或立即重试。后续按需引入生产调度框架、数据新鲜度检查和任务队列。不重建采集平台。
