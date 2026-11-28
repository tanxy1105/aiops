# AIOps 学习与研发项目

目标：从零开始，通过六阶段学习逐步开发可运行的智能运维原型。当前版本 v0.1.0，仅实现第一课 Z-Score，其他目录为预留。

## 运行环境
Python 3.10 或更新版本（第一课仅用标准库）。

```bash
git clone https://github.com/tanxy1105/aiops.git
cd aiops
python stage01_basics/day01_zscore/main.py
python stage01_basics/day01_zscore/main.py --threshold 1
python -m unittest discover -s tests -v
```

学习资料见 LEARNING_PLAN.md、LEARNING_PROGRESS.md 和第一课 README。代码完成不等于学习完成。GitHub 为正式源码来源；后续开发前读取最新源码，本地通过 git pull 更新。
