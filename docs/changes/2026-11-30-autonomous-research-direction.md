# 2026-11-30：自主选题、Parent 与按需参考

## 要求与决定

本轮用户明确批准：Researcher 自主结合研究方向选择代码 Parent，以两个简短段落分别说明选题和 Parent 选择；稀疏化作为主要技术偏好，其他技术可辅助。根据结果决定继续、质疑或改变路线；反复负面证据影响优先级，不默认选择最新节点。取消宿主分配研究类别及相应概率配置，不以新的标签替代。研究新方法与机制、组合的互补性和自适应方法的依据及成本要求保留。

研究参考保留原有文件组织，提供按需使用的方法论、领域工具、文献和例子；不替 Agent 规定研究方向、思考顺序或强制路线。操作参考继续精确说明真实命令、权限、预算、质量门槛与证据要求。

上述要求来自本轮用户批准，由当前仓库变更落实；本条为需求摘要，不冒充逐字引文。当前交接未附可移植的消息 ID，具体行为以 [Researcher](../../tasks/greedylore_autoresearch/roles/researcher.md)、[工作流](../greedylore-autoresearch-workflow.md) 和同次实现变更核查。

## 理由与影响

方向和代码继承共同服务于研究问题，由 Researcher 判断；宿主负责身份、Parent 资格、预算、执行及发布。早期[研究偏好记录](2026-10-29-research-intent.md)保留历史依据，其中低秩与稀疏化并列优先的约定由本次偏好取代。

新 assignment、指令、Spec 和派生导航不再生成研究类别。已保存的元数据及冻结 Spec 保持原样，运行时忽略旧类别和概率设置，恢复不改写历史 Spec。Research／Engineering 的职责与提交类型、质量协议、预算和长等待要求不变。本次只更新仓库，不部署或重跑活动实验，也不据文字修改声称科研效果提升。

## 编写依据与验证范围

遵循仓库 [prompt 编写 skill](../../.agents/skills/coral-greedylore-prompt-writing/SKILL.md)，并参考 Anthropic 的 [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)：只补充任务所需上下文，研究判断保留自由度，易错操作使用精确接口，参考材料按需读取。该指南用于组织提示词，不是科研成效证据。

本次验证：162 项聚焦单元测试通过，覆盖动态指令、注册、研究记录、独立问题、staged 调度与计时、资源文件及历史请求重放；GreedyLoRE 与 ARC-TopK 的两个离线成功场景分别通过实际 CLI／宿主流程模拟。模拟使用替代 Agent 和训练结果，不验证模型行为或科研收益。源代码 Ruff 检查通过；测试文件沿用允许 assert 的检查口径。参考链接、公式条件和接口经独立审查，`git diff --check` 通过。

完整旧版测试集未宣称通过：另一次 handover 检查中的三个非 staged 用例依赖本次改动前已缺失的 `roles/workflow_rules_legacy.md`。受限沙箱中的模拟曾停滞；上述成功场景是在允许本地 Unix socket 的环境中完成。没有运行真实模型或 GPU 研究。
