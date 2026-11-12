# CORAL AutoResearch：项目意图与阅读入口

本页说明为什么做这个项目、希望保留什么。当前结构和执行细节由下表文档负责，重要需求与决策的来由见 [Changes](changes/README.md)。最新用户明确要求可修订本页；旧实现、旧设计和 Agent 的总结不能自行成为用户意图。

## 项目目标与长期意图

**已确认的用户意图：** 复用 CORAL 和已有算法／评测基线，让 Agent 持续研究分布式训练的通信压缩，在质量约束下改善端到端质量—成本权衡，并得到有学术创新性的方法。科学认识、可解释的负结果及工程证据应帮助下一轮提出和检验更有针对性的方法，不能只重复已有算法或追逐一个分数。依据见[初始目标](changes/2026-10-15-foundation-and-roles.md)和[研究方向](changes/2026-10-29-research-intent.md)。

研究以 GreedyLoRE 起步，已按用户要求支持 ARC-TopK Seed。允许不同 Seed 使用共享研究系统，但只在实际需要处扩展，不预设通用的任意仓库接入平台。当前支持范围见[架构](greedylore-autoresearch-architecture.md)，原始要求见[Seed 演变](changes/2026-11-03-seeds-recovery-and-context.md)。

## 设计偏好

以下有直接用户表述或明确批准的方案支持，保留其强度与适用范围；新需求可以改变偏好。

- **简单、直接、有用。** 复用 CORAL 的 Agent、worktree、Attempt、grader 与共享状态，只增加研究所需的任务适配和可信边界；不为了未来可能性建立另一套平台。
- **研究判断交给 Agent。** 给角色清楚的目的、输入、可用操作和边界；避免规定完整思考顺序。Researcher 提出并验证方法，独立 Analyzer 解释机制与问题，Engineer 保持算法语义优化实现，Memory 累积可复用认识。职责的历史调整见[角色演变](changes/2026-10-15-foundation-and-roles.md)。
- **有偏好的探索，而非排他路线。** 低秩与稀疏化是优先主线；其他路线可辅助，组合与自适应方法有空间。可以借鉴已有工作，不能把直接照搬已验证方法当成原创研究。机制或期望性质也可成为起点，不必机械承接 handover 问题。详见[研究方向与依据](changes/2026-10-29-research-intent.md)。
- **用实验改进理解。** 开发中允许暂停、诊断、有限修订；选定候选后冻结，再做最终评估。记录原假设、失败、修正与竞争解释；实用收益和机制解释分别判断。具体预算、任务与门槛属于[工作流契约](greedylore-autoresearch-workflow.md)，不固定为长期项目目标。
- **事实可追溯，维护有边界。** 固定代码、配置和原始测量，保留重要推翻与替代原因；小型证据持久保存，大型动态产物按生命周期清理。正常恢复与用户明确作废重跑不同，不能用自动“保护”逻辑改变用户要求。见[产物](greedylore-autoresearch-artifacts.md)及[恢复纠正记录](changes/2026-11-03-seeds-recovery-and-context.md)。
- **用户决定 Intent 与 Spec，Agent 自主实现。** Intent 依据用户实际要求提炼；Agent 拟定 Spec，不改变语义的细化可自主完成，新 Spec 及实质变更经用户同意后生效。Agent 在有效 Intent、Spec 和授权范围内自主设计、实现、测试与维护文档，持续核对实际行为。详见[一致性原则](../.agents/skills/maintaining-autoresearch-docs/SKILL.md#intent--spec--implementation)和[本次决策](changes/2026-11-12-intent-spec-implementation.md)。重要变化留历史，普通小改不要求 Changes。

## 非目标与证据边界

不默认引入第二套通用调度器、数据库、MCTS／自动选点评分器、固定多 Agent 审批流水线或大量文档模板。需要这些能力时应有新的明确需求，不能由当前实现反推长期授权。

不把 `improved`、辅助 utility、局部诊断或单次 Seed 成绩当作质量通过、完整性能证明或学术创新证明。最终评估在后续节点中反复被使用后，也不再是整场研究独立的 held-out；独立确认的范围与限制应另外说明。项目设计可演进，但冻结 Run 的 Contract、Node Spec 和历史结果不能为适应新设计而被重标。

## 文档分工

| 需要了解什么 | 主要文档 |
| --- | --- |
| 目标、长期偏好、非目标、入口 | 本页 |
| 系统结构、角色、Seed、调度与可信边界 | [Architecture](greedylore-autoresearch-architecture.md) |
| Root、开发、冻结、评估、预算与完成条件 | [Workflow](greedylore-autoresearch-workflow.md) |
| 研究档案、来源、Analysis、保存与清理 | [Artifacts](greedylore-autoresearch-artifacts.md) |
| 身份、沙箱、资源、等待和恢复 | [Runtime](greedylore-runtime-reliability-design-20261029.md) |
| 重要需求、选择理由与被替代的决策 | [Changes](changes/README.md) |
| 已执行检查的范围和历史限制 | [验证索引](greedylore-runtime-reliability-validation-20261029.md) |
| 具体命令、字段和启动操作 | [任务 README](../tasks/greedylore_autoresearch/README.md)及其 references、[启动 Skill](../.agents/skills/starting-coral-autoresearch/SKILL.md) |
| 历史研究的过程与原始来源 | [v5 案例档案](greedylore-v5-case-studies/README.md) |
| 独立验证代码与版本管理 | [Validation 子项目](../validation/README.md) |

## 本次历史整理的暂定理解与未知

**合理推断（暂定）：** 当前目标是维护 CORAL 上的通信算法 AutoResearch 项目；因此保留既有 GreedyLoRE 命名路径，复用当前文档，不将本轮扩展成通用 CORAL 文档站改造或运行系统改造。新增 Seed 的进一步通用程度、未来研究领域和量化成功指标尚未确定，不提前设计。

**仍未知：** 当前可访问记录未找到 11 月研究案例归档和独立 Validation 子模块的直接用户请求；可确认其提交和内容，不能确认其全部长期动机。见[记录边界](changes/2026-11-11-research-records-and-validation.md)。各历史 Run 是否已同步当前代码、取得何种独立复现结论，必须按 Run 和验证记录核查，本页不作全局承诺。
