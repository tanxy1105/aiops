# AIOps 智能分析引擎

目标：复用现有指标与日志采集平台，研发独立、可集成的异常检测、趋势预测和根因分析引擎。以六阶段36课为主线，结合项目教材，先掌握运行机制和业务流程，再优化算法。

Python 3.10+，当前仅使用标准库。版本 v0.1.5（文档版本）。

首次克隆：
```bash
git clone https://github.com/tanxy1105/aiops.git
cd aiops
```
已克隆使用 git pull。从项目根目录运行当前课程：
```bash
python -m stage01_basics.engine03_scheduler.main
python -m stage01_basics.engine03_scheduler.main --interval 30
python -m stage01_basics.engine03_scheduler.main --seconds 190 --tick 190
python -m unittest discover -s tests -p test_engine03_scheduler.py -v
python -m unittest discover -s tests -v
```
原实验保留：

课程01：`python -m stage01_basics.engine01_runtime.main`。
课程02：`python -m stage01_basics.engine02_contracts.main`。

```bash
python stage01_basics/day01_zscore/main.py
python stage01_basics/day01_zscore/main.py --threshold 1
python -m stage01_basics.day02_rolling_zscore.main
python -m stage01_basics.day02_rolling_zscore.main --window 10
python -m stage01_basics.flow01_dataflow.main
python -m stage01_basics.flow01_dataflow.main --alert-min 50
```
学习路线、进度、教材索引及开发规范见 LEARNING_PLAN.md、LEARNING_PROGRESS.md、docs/LEARNING_RESOURCES.md 和 AGENTS.md。当前已实现虚拟时钟的周期调度实验，执行器与数据适配器复用静态模拟数据，不是常驻调度器，不接入真实数据源、不发送真实通知。GitHub为正式源码来源。
