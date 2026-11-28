# 流程第一课：AIOps 系统架构与数据流转

目标：理解指标、检测结果、异常事件、告警、故障事件与候选根因的区别。先打通指标→检测→事件→告警，不深入算法推导。

## 模块与契约
- MetricSample：采样 ID、资源 ID、指标名、时间、数值、单位。
- DetectionResult：原始采样、算法评分、算法阈值、异常判断。
- AnomalyEvent：事件 ID、事件类型、检测证据。
- Alert：告警 ID、关联事件 ID、资源、指标、时间、级别、状态。
- Incident 与 Root Cause：下次逐步实现；故障聚合与候选根因不是本课产物。

复用第一课 baseline、zscore、is_anomaly。教学告警策略：仅对 CPU 高值异常且数值达到通知阈值的事件创建 warning 告警，不发送通知。异常不等于故障；告警与异常是不同职责。生产系统还可能存在独立固定阈值规则等来源。

## 本地实践（20～30 分钟）
在项目根目录执行：

```bash
git pull
python -m stage01_basics.flow01_dataflow.main
python -m stage01_basics.flow01_dataflow.main --alert-min 50
python -m unittest discover -s tests -p test_flow01_dataflow.py -v
```

默认 CPU 样本 30、55、90；检测阈值 3；告警阈值 80。预期 3 条检测结果、2 条异常事件、1 条告警。修改告警阈值为 50 后，异常事件仍是 2 条，告警变为 2 条。沿 sample_id、event_id 查找告警来源。专项测试 6 项。

复习：为何修改告警策略不应改变检测结果？一个异常一定需要通知运维人员吗？

限制：单资源、单指标、固定历史基线、离线模拟；未实现真实接入、持久化、告警去重、持续时间、通知、故障聚合及根因分析。无效基线抛出异常，后续需增加错误隔离。模拟样本 ID 只在本次演示内唯一。
