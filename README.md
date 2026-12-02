# AIOps 智能分析引擎

目标：复用现有指标与日志采集平台，研发独立、可集成的异常检测、趋势预测和根因分析引擎。以六阶段36课为主线，结合项目教材，先掌握运行机制和业务流程，再优化算法。

Python 3.10+，当前仅使用标准库。版本 v0.1.5（文档版本）。

首次克隆：
```bash
git clone https://github.com/tanxy1105/aiops.git
cd aiops
```
已克隆使用 `git pull` 同步最新源码。

## 前端交互式教学原型

[前端源码](frontend/prototype/index.html) · [使用说明及课程映射](frontend/prototype/README.md)

项目根目录运行（无需安装额外依赖）：

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory frontend/prototype
```

浏览器访问 http://127.0.0.1:8000/ ，或直接打开 `frontend/prototype/index.html`。原型用于展示策略、任务、算法、基线、模型、异常检测、趋势预测和根因分析等目标功能。当前为浏览器内教学模拟，与 Python 后端尚未联通，不代表对应课程已经完成。

## Python 学习实验

当前课程04：[算法注册、模型与基线接口](stage01_basics/engine04_registry/README.md)（实验已实现，学习待反馈）。

```bash
python -m stage01_basics.engine04_registry.main
python -m stage01_basics.engine04_registry.main --case missing-model
python -m unittest discover -s tests -p test_engine04_registry.py -v
```

从项目根目录运行已有课程实验：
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
