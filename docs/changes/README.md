# 重要需求与设计演变

这里保留影响长期理解的需求、选择理由、替代与纠正；当前目标见 [PROJECT](../PROJECT.md)，当前系统见 [Architecture](../greedylore-autoresearch-architecture.md)。本目录不是逐 commit 日志，也不要求普通修复、文字或例行测试新增记录。具体维护规则归[文档维护 Skill](../../.agents/skills/maintaining-autoresearch-docs/SKILL.md)。

## 索引

日期表示决策起点或主题整理范围；以下历史条目均在 2026-11-12 回溯补写，不冒充当时逐项签署的 ADR。

| 时期 | 主题与状态 |
| --- | --- |
| 10-15～10-21 | [最小任务适配与角色生命周期](2026-10-15-foundation-and-roles.md)：保留复用意图，Review、Engineer、Memory 机制已演进 |
| 10-25～10-27 | [分阶段研究、冻结与证据](2026-10-26-staged-research-and-evidence.md)：替代早期单次 Research Attempt 流程 |
| 10-23～10-29 | [研究新意、机制与方法空间](2026-10-29-research-intent.md)：有明确用户依据的当前偏好 |
| 11-02～11-03 | [多 Seed、恢复预算纠正与上下文](2026-11-03-seeds-recovery-and-context.md)：必要扩展、撤销越界继承、无损外置 |
| 11-11 | [研究档案与独立验证子项目](2026-11-11-research-records-and-validation.md)：提交事实已知，直接用户动机未找到 |
| 11-12 | [Intent-first 自主文档维护](2026-11-12-intent-first-docs.md)：本轮明确要求及规则协调 |
| 11-12，后续 | [Intent → Spec → Implementation](2026-11-12-intent-spec-implementation.md)：用户决定意图与规格，Agent 自主实现、持续验证 |

## 如何核查这些记录

**用户意图**来自直接表述或可定位的明确批准；**历史设计／实现事实**来自文档、代码、提交或运行记录；**合理推断／未知**单独标注。Agent 总结不能代替用户原话，问题式建议也不自动成为已批准接口。

本目录所有消息时间均为 **UTC**（换算北京时间需加 8 小时）。本地 Codex 原始文件位于 `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`；条目给出 Session ID、消息时间、短摘录及必要行号。fork／续会话可有多个同 ID 文件，应联合日期、摘录检索；行号仅为本次快照定位提示。已排除工具审批器转录、环境注入和子 Agent 任务中的伪用户消息。仓库保留的是必要摘要与摘录，不依赖所有读者拥有私有会话。

提交用短 SHA 标识，可用 `git show <SHA>` 看变更，`git show <SHA>:<path>` 看当时文件。例如初始设计：

```bash
git show c573011:docs/superpowers/specs/2026-10-15-greedylore-autoresearch-coral-design.md
```

已删除的旧设计仍在 Git 历史中；它们用于解释演变，不覆盖现行文档。当前实现正确与否需对照代码和契约；历史通过数量不表示本轮重跑，仓库更新不表示活动 Run 已部署。
