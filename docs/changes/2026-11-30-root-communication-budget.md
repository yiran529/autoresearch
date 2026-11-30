# 2026-11-30：固定 Root 通信预算与质量门槛

本轮用户批准在新 Contract v6 中按 workload 固定 Root 通信预算：候选最多使用同 Contract Root 通信量的 1.05 倍，不随 Parent 逐代放宽；语言最终 loss 相对同 Contract Dense 上限为 1.04，视觉 validation accuracy 最多下降 0.75 个百分点。该条是本轮授权需求的摘要，不冒充逐字引文；交接未提供可移植消息 ID。

宿主对标准 NCCL GPU collective 计量，按操作、dtype／count 和 communicator 大小计算 `collective-ring-bytes-v1` 模型字节。完整训练中的 dense prefix、标量同步、refresh／basis 更新和自适应动作均计入；timing 按匹配 Root cell 和完整窗口比较。此指标不是 NIC 实测流量。超预算诊断可保留研究价值，但不能证明候选合格；缺失或不完整计量不能按零通信处理。

目的在于保持研究树的统一通信约束，使技术改进不能靠逐代放宽通信成本换取质量。v6 沿用固定训练任务和现有 GPU／诊断预算；新基线必须重新建立，不能替换旧证据哈希。旧 v1–v5 Contract 的字段、哈希和结果解释保持原样，活动 Run 不自动部署或迁移。正式 GPU 计量有效性需要独立运行证据，CPU 检查不替代该证据。

通信基准固定取 N000 的 Research 测量，不随 Parent 或 Engineering 最优实现改变。Root 质量失败不使完整通信基准失效。候选完整训练按总量比较，timing 各重复分别与 Root 同 cell、同窗口的重复均值比较；缺少匹配窗口不能宣称合格。断点续训追踪实际 checkpoint 来源，只累计通向最终结果的轨迹，失败后丢弃的尾段和缓存重放不重复计入。提交提名、最终评分及 Engineering timing 均保留通信门槛。

当前操作边界见[评估参考](../../tasks/greedylore_autoresearch/references/evaluation_tasks.md)与[工作流](../greedylore-autoresearch-workflow.md)；实现入口为 [contract.py](../../tasks/greedylore_autoresearch/grader/src/greedylore_autoresearch_grader/contract.py) 和宿主 communication meter。

验证：368 项定向回归通过，覆盖契约兼容、真实 LD_PRELOAD 加模拟 NCCL 后端、Root 固定基准、续训／缓存恢复、提名和评分门槛；另有 GreedyLoRE v4 与 ARC v5 两个历史命令行工作流模拟通过。相关生产 Python lint 与 diff 检查通过。未执行真实 GPU 通信或训练验证，未部署到活动 Run；采用 v6 前需要真实 NCCL smoke test 和新 Dense／Root 基线。
