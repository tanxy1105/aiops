# AIOps 学习与研发项目

目标：从零开始，通过六阶段学习逐步开发可运行的智能运维原型。当前版本 v0.1.1，已实现固定基线 Z-Score 和滑动窗口动态基线；其他阶段目录为预留。

## 运行环境
Python 3.10 或更新版本（目前仅用标准库）。

```bash
git clone https://github.com/tanxy1105/aiops.git
cd aiops
python stage01_basics/day01_zscore/main.py
python stage01_basics/day01_zscore/main.py --threshold 1
python -m stage01_basics.day02_rolling_zscore.main
python -m stage01_basics.day02_rolling_zscore.main --window 10
python -m unittest discover -s tests -v
```

已克隆项目使用 git pull 获取更新。第二课须从项目根目录以 python -m 运行，复用第一课函数。学习资料见 LEARNING_PLAN.md、LEARNING_PROGRESS.md 和各课 README。代码完成不等于学习完成。GitHub 为正式源码来源；后续开发前读取最新源码，不假设本地已同步。
