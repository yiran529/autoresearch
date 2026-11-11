# 分阶段研究、冻结与证据（10-25～10-27）

2026-11-12 回溯整理。替代早期一次正式 Research Attempt 后才能分析和另建 Child 的流程；当前协议见 [Workflow](../greedylore-autoresearch-workflow.md)，产物见 [Artifacts](../greedylore-autoresearch-artifacts.md)。

## 为什么改变

10-25 03:49:27，Session `01a1712d-7075-79b1-a066-f12534dd0514`，11:49 rollout L12：用户观察 Analyzer 有看似合理的 findings，但后续方法改善有限，希望兼顾评估效率、可信度和问题到方法的推理。09:43:08 L490 提议先做开发实验验证机制，不符合时允许少量调整，再留一个 held-out。

同 Session 的 17:45 续会话（文件尾 `_01a17273-337b-74e2-93a5-a16f623b0389`）：

- 10-25 15:18:48 L227：开发可中途诊断，诊断后续跑或修改重跑，“最多3次，最好两次”；这里是有界研究迭代，不是无界超参数搜索。
- 10-26 03:09:49 L631：初始 Spec 难以表达调整后方案，希望能 append 迭代信息，例如 JSON。
- 10-26 03:32:47 L752：动态 checkpoint 等放在指定目录，默认 `/dev/shm/wyr_tmp`，避免写爆根盘，Node 结束后清理；Researcher 完成前持续持有四卡。
- 10-26 04:23:22 L901：checkpoint 周期由权威入口参数控制，默认 1000。

10-26 13:39:19，Session `01a1779f-7e99-7660-b18c-3f0a617f9837` L928：要求最终阶段加入 ResNet18 和必做 timing，prompt 以开发／最终阶段区分实验；13:48:00 L975 批准据此修改并使用既有 ResNet18 配置。

## 采用的设计与后果

`29ba008` 先支持 Node 内有限 refinement；`aeb0d21`、`23616cd`、`cee6ec8`、`eed52eb` 加入周期 checkpoint、可追加研究档案、外置动态存储、持续 GPU reservation 和分阶段执行。初始 Spec 保留起点，后续设计与判断追加到 `research.json`，不伪装成最初就知道最终方案。

`6795318` 在选定候选、SHA、策略后冻结，再执行新的最终 timing、语言迁移与视觉任务；最终反馈不能反过来调参或换候选。开发 timing 可选，正式 timing 必做且不复用开发测量。具体字段、步数、预算及重试规则是版本化实现契约，不将每个数值提升为永久用户意图。

`e3d9ea9` 将 CIFAR100 日常搜索改为训练集内固定 validation，并将官方 test 留给搜索后的少数冻结候选确认。**历史设计事实：** 最终评估考察迁移和稳健性；其被后续 Node 多次使用后不再是整场研究独立 held-out。用户早期用“held out”表达的独立验证愿望，不能据此声称当前搜索已完成 campaign 级独立确认。

当前支持的精确续跑条件、可读 checkpoint 与清理边界见 [Runtime](../greedylore-runtime-reliability-design-20261029.md)。CPU roundtrip、合成工作流与局部诊断各有覆盖范围，历史检查见[验证索引](../greedylore-runtime-reliability-validation-20261029.md)，不代替真实 GPU 质量和性能证据。

**仍未知：** 下一轮跨任务、多 Seed 或 campaign 级独立确认的规模、预算和成功标准没有统一的最新授权；不为本次文档工作补建自动验证阶段。
