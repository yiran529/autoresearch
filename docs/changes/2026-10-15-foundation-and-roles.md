# 最小任务适配与角色生命周期（10-15～10-21）

2026-11-12 回溯整理。复用 CORAL 和独立研究判断的意图仍适用；早期 Review、Engineer 选点及 Memory 触发已经被后续需求替代。当前分工见 [Architecture](../greedylore-autoresearch-architecture.md)，长期偏好见 [PROJECT](../PROJECT.md)。

## 用户依据

- 10-14 16:10:35，Session `01a13b2e-016f-7af1-8b30-3a83f1cc16bf`，10/15 rollout L9：用户指定 `CORAL_AutoResearch_V1_Handoff_Refined.md` 为自己的 proposal handoff，以 GreedyLoRE 为 Root，要求 quality 与训练 timing 评测；16:39:26 L300 明确“好的开始实施”。该 handoff 当前仍在本机项目外，仓库内可追溯初始设计如下。
- 10-15 04:18:19，同 Session L1594：“减少对 CORAL 核心框架的修改，复用现有基础设施，同时保留必要的实验可靠性、权限隔离和 Artifact 可追溯性。”这是 Simple First 的明确要求，不是取消可靠性边界。
- 10-15 15:12:16，同 Session L6123：“移除 Reviewer，不再对每次 Analysis 进行强制审查”，允许按需 Subagent 而不增加固定工作流，增加低频 Memory，Reference Toolkit 当阶段保持静态。15:48:54 L6282 又撤销 Cron，改 Researcher 启动／重启时异步检查，不新增后台调度服务。
- 10-16 10:14:36，同 Session L6962：要求 Node 独立身份、worktree、session 和生命周期，并尽量复用 AgentManager 等设施。10:54:31 L7105 纠正“engineer node”的理解：Node 对应研究，不是另一棵工程树。
- 10-19 07:57:56，Session `01a15315-1610-79e0-8bc6-7864873d1a2c` L173 批准此前 L165 的具体方案：Engineer 撰写总结，宿主冻结、核验并发布后才完成；Engineering 不再另启动独立 Analyzer。这是**用户批准的 Agent 方案**，不是 L165 本身为用户原话。
- 10-19 14:52:45，Session `01a154a3-a70a-7890-8c64-95a006e99486` L13：要求 Research 完成后并行启动 Analyzer 与质量达标时的 Engineer，“二者都完成才是完成”，Engineer 从游离选点改为 Node 内的必要阶段。
- 10-20 15:51:09，Session `01a1597b-1ac3-7f11-a256-531c7ceffa8c` L1007：Summary 管理改为“在每个node结束后都启动manager”，替代三 Node 门槛。

## 决策与演变

初始 `c573011` 采用 CORAL 最小 fork 加 task-local 适配器，算法、协议和研究规则留在任务包；拒绝另建通用工作流平台，也不要求零框架改动。初始设计包含 Reviewer 和单次 Research Attempt：

```bash
git show c573011:docs/superpowers/specs/2026-10-15-greedylore-autoresearch-coral-design.md
```

后续 `cac4ba5` 移除 Reviewer，`74c457f`／`700e0b8` 建立原子状态与 Node 绑定生命周期，`61158eb` 自动分析及收尾；这些是为满足新的动态运行要求增加的机制，不能用初始“薄适配器”否定一切必要状态管理。

`9bdd56f` 发布 Engineer 自写 Analysis，`89801e4` 将 Engineering 绑定 Node，`3ffd3aa` 清理独立 Engineering Analyzer；Research Analysis 仍独立。`dc6951e` 的启动检查／三 Node Memory 在 `552f563` 改为每 Node 完成整理。当前 Summary/Wisdom 语义见 [Artifacts](../greedylore-autoresearch-artifacts.md)。

结果是减少固定模型审查和重复职责，同时由宿主负责身份、调度与可信发布。取消 Reviewer 不取消证据校验，也不取消上游 PR 的人类责任。当前并发数、预算和完成判定见 [Workflow](../greedylore-autoresearch-workflow.md)；早期“三 Node”或“一 Node 只能一次代码候选”不能继续作为现行要求。
