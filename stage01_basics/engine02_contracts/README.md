# 课程02：统一数据结构与分析接口

教材：《智能运维实践》6.2、6.3，印刷页112–113（PDF126–127）。教材阐述多源数据集成、公共字段、时间同步和单位转换；本实验的接口属于工程补充。

目标：复用已有监控平台，通过只读适配器统一字段、时间、单位；复用课程01 AnalysisTask 和 execute，不重新实现算法。两种模拟API格式并非真实 Prometheus 或任何厂商的完整API。

约定：MetricPoint 保存资源ID、指标名、UTC时间、数值、单位、来源。MetricSource.query 返回按时间升序的单条时间序列；最后一点是待检测值，其余为历史。本例仅支持CPU百分数，资源ID假设已统一，缺失数据/重复时间点/非法值不当作正常。

后续契约设计：LogRecord(resource_id,timestamp,level,message,source,log_id)；AnalysisEvent(event_id,resource_id,timestamp,event_type,evidence_ids)。这些仅为设计草案，日志查询和事件接口后续实现。生产环境还需时间区间、步长、标签、资源ID映射、来源标识、缺失和超时处理。

## 实践（20–30分钟）
从根目录运行：
```bash
python -m stage01_basics.engine02_contracts.main
python -m unittest discover -s tests -p test_engine02_contracts.py -v
```
两种模拟来源均返回90%、anomaly、评分约42.43；未知资源unscorable。把 demo_sources 的最后一个值改为31，重新运行应两者均normal；恢复后试将比例数据最后一项改为90（非法比例）或百分数单位改为MB，观察unscorable，最后恢复并测试（8项）。
复习：新增第三个指标来源，是否应修改Z-Score？为什么？日志和指标关联为何需要统一资源标识和时间？

尚未接入实际数据源、处理采样间隔、实现日志适配或真实时间范围查询。不要提交真实敏感数据。
