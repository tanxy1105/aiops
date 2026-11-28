# AIOps 学习与研发项目

目标：以业务流程驱动方式，从零开始实现最小智能运维闭环，再逐步接入真实数据、建设服务并优化算法。当前版本 v0.1.2：保留固定和动态基线 Z-Score，新增指标→异常事件→告警的模拟流程。

Python 3.10 或更新版本，目前仅使用标准库。首次克隆：

```bash
git clone https://github.com/tanxy1105/aiops.git
cd aiops
```

已克隆项目运行 git pull 更新。当前流程课程（从项目根目录运行）：

```bash
python -m stage01_basics.flow01_dataflow.main
python -m stage01_basics.flow01_dataflow.main --alert-min 50
python -m unittest discover -s tests -p test_flow01_dataflow.py -v
python -m unittest discover -s tests -v
```

原算法实验（保留）：

```bash
python stage01_basics/day01_zscore/main.py
python stage01_basics/day01_zscore/main.py --threshold 1
python -m stage01_basics.day02_rolling_zscore.main
python -m stage01_basics.day02_rolling_zscore.main --window 10
```

详见 LEARNING_PLAN.md、LEARNING_PROGRESS.md、AGENTS.md 和各课 README。GitHub 为正式源码来源；开发前读取最新源码。代码完成不等于学习完成。当前模拟流程不发送真实通知，不执行真实运维操作。
