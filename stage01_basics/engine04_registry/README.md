# 第04课：算法注册、模型与基线接口

## 学习目标
理解算法、统计基线、模型、策略、训练任务、执行器的区别。对照 frontend/prototype/index.html 的算法中心、基线管理、模型中心、分析策略。教材：《智能运维实践》2.4 能力域，印刷页15–19（PDF29–33）；算法注册及生命周期契约属于工程补充。

## 最小业务闭环
Policy + Schedule → Scheduler.tick → Registry.execute → MetricSource.query → 输入校验 → 按算法ID和版本查找 → 校验基线/模型绑定 → score → 依据策略阈值输出 normal / anomaly / unscorable。复用第01–03课和原Z-Score函数，旧代码保持不变。

- Contract：特征顺序、单位、60秒采样、6点窗口（5个历史点+1个当前点）、time,feature布局、掩码不支持、horizon=0、标准化与分数语义。
- Algorithm：注册算法实现、版本、依赖类型、训练需求及模型来源；Registry.register 拒绝重复算法版本。
- Baseline：绑定资源、指标、单位、采样和历史截止时间，保存均值、标准差。基线截止时间须早于待测点。
- Model：模拟本地训练/预训练两种来源，声明执行位置、契约、适用设备、版本与发布状态。真实或远程推理不支持。
- Policy：选择算法版本、基线或模型ID、阈值；执行周期由 Schedule 管理。执行结果记录策略/算法/依赖版本及来源。
- TrainingTask：本课只讨论训练任务职责，不实际拟合或实现训练调度。

## 实践（20–30分钟）
在项目根目录运行：

```bash
git pull
python -m stage01_basics.engine04_registry.main
python -m stage01_basics.engine04_registry.main --case normal
python -m stage01_basics.engine04_registry.main --case missing-model
python -m stage01_basics.engine04_registry.main --case unpublished
python -m stage01_basics.engine04_registry.main --case bad-interval
python -m unittest discover -s tests -p test_engine04_registry.py -v
```

| 场景 | stat | local | pretrained |
| --- | --- | --- | --- |
| default，当前90% | anomaly 42.4264 | anomaly 60 | anomaly 60 |
| normal，当前31% | normal 0.7071 | normal 1 | normal 1 |
| missing-model | anomaly | anomaly | unscorable |
| unpublished | anomaly | anomaly | unscorable |
| bad-interval | unscorable | unscorable | unscorable |

在 main.py 的 demo() 中尝试修改 stat 的 threshold 为50，或将 pretrained 的 model_key 换成 mock-local；分别观察 normal、unscorable。完成后恢复。注意 Z-Score 为无量纲分数，mock_absolute_error_percentage_points 为百分点误差，不能直接横向比较分数，也不是故障概率。mock-local 和 mock-pretrained 使用同一个简单历史平均误差函数，绝非实际训练或预训练推理。

## 验证与边界
沙箱实测五种场景及新增11项专项测试全部通过，6个被执行的Python源码/测试文件与远端Git blob哈希一致。未重跑既有43项测试，未核实GitHub Actions。本课仅支持单变量、无掩码、固定样本窗口的CPU检测；其他布局、多变量、预测时域仅作契约设计，未实现。基线和模型注册表在内存中，策略按ID绑定当前记录，尚无持久化、多版本并存或回滚；基线新鲜度、正常样本筛选、模型分布适用性和阈值校准留待后续。前端仍独立模拟，没有连接Python API。

## 复习
1. Z-Score需要历史基线，是否意味着必须训练ML模型？
2. 预训练权重可直接推理，是否意味着无需输入契约和本地验证？
3. 模型未发布或采样间隔不匹配时，应该返回normal还是unscorable？
4. 为什么算法代码、模型产物和策略不能当作同一个对象？

下一课：检测策略与异常检测完整流程。仅在用户明确反馈完成后推进。
