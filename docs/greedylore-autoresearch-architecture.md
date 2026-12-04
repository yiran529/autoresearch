# CORAL AutoResearch 架构：GreedyLoRE 与 ARC-TopK Seed

更新：2026-11-24，依据当前仓库实现；不表示已部署到活动 Run。本文介绍共享 AutoResearch 系统的职责和边界；任务目录仍名为 `tasks/greedylore_autoresearch/`。保存过的 Run 按自身配置、Contract 和代码快照解释，修改仓库不会自动更新正在运行的实验。

## 阅读入口

| 想了解什么 | 文档 |
| --- | --- |
| 选 Seed、推进研究、理解评估和预算 | [工作流与评估协议](greedylore-autoresearch-workflow.md) |
| 找代码、研究档案、结果和清理后的证据 | [产物与保存规则](greedylore-autoresearch-artifacts.md) |
| 理解身份、资源视图、诊断、等待和恢复 | [运行时与资源访问](greedylore-runtime-reliability-design-20261029.md) |
| 查阅历史验证范围和归档 | [历史验证索引](greedylore-runtime-reliability-validation-20261029.md) |
| 准备运行及查询具体操作 | [任务 README](../tasks/greedylore_autoresearch/README.md)、[Researcher 命令](../tasks/greedylore_autoresearch/references/research_commands.md)、[Engineer 命令](../tasks/greedylore_autoresearch/references/engineer_commands.md) |

## 1. 系统分工

CORAL 提供 Agent 进程、Git worktree、正式 Attempt、grader 队列、可信命令和共享状态。任务包在其上实现研究树、分阶段开发与最终评估、独立分析、工程优化和研究记忆。

```mermaid
flowchart TD
    S[选择 Seed / 固定 Contract] --> R[Root N000 评估与收尾]
    R --> P[分配 Node / 选 Parent / 注册设计]
    P --> D[Development experiments]
    D --> F[冻结候选 / Final evaluation]
    F --> A[独立 Research Analysis]
    F --> E[质量达标时 Engineering]
    A --> C[Node 完成]
    E --> C
    C --> P
    C --> M[异步 Memory / Summary / Wisdom]
```

Researcher 在一个 Node 内检验核心假设并迭代设计；Analyzer 在开发冻结、最终评估终态后独立审视证据；Engineer 从固定 Research SHA 做保持算法语义的实现优化，并自行提交 Engineering Analysis；Memory 整理跨节点认识。Research Analysis 与 Engineering 可以并行，二者按规则收尾后 Node 才能成为 Parent。

研究共同目标是通过有学术新意的方法与科学认识改善质量—成本权衡。按 Run 当前策略用相对固定 Root 的 U 比较实用收益，同时重视能解释跨 Node 现象和差异的研究发现。Researcher 以稀疏化为主要技术偏好，优先考虑新方法和机制。组合与自适应方法需说明互补性、决策依据、状态和成本。共同目标见 [shared_research_goal.md](../tasks/greedylore_autoresearch/prompts/shared_research_goal.md)。

角色指引按职责目标、输入与能力、必要执行约定和交付组织。研究路线、分析方法及发现／问题数量由 Agent 判断；固定代码锚点、托管命令、冻结、请求重试和提交接口保持明确。文件职责集中在 `references/records.md`，具体接口与恢复细节按操作查阅 command references。

## 2. Seed 与固定协议

当前支持两个声明式 Seed：GreedyLoRE 和 ARC-TopK。二者使用共享模型、数据流、优化器、编排和评估协议；ARC-TopK 接入的是压缩算法及必要适配，不表示复现其上游训练配方，也不表示可接入任意原生仓库。

| 入口 | Contract 与用途 |
| --- | --- |
| [task_greedylore.yaml](../tasks/greedylore_autoresearch/task_greedylore.yaml) | v6，显式声明 GreedyLoRE 身份、来源与初始方法 |
| [task_arctopk.yaml](../tasks/greedylore_autoresearch/task_arctopk.yaml) | v6，声明 ARC-TopK 身份及导入来源 |
| [task.yaml](../tasks/greedylore_autoresearch/task.yaml) | GreedyLoRE v6 默认入口 |

v5 延续 v4 的固定训练与测时预算，增加 Seed 声明及受限方法参数处理。语言、vision 和 timing 使用共同的 hook 构造入口，防止各任务执行不同方法。Seed 身份、Root 描述、Contract 和来源哈希在准备 Run 时固定；恢复及 Engineering 验证读取保存的私有 Contract。v6 在此基础上增加按 workload 固定的 Root 通信预算和更严格质量门槛；v1–v5 的历史哈希与解释保持原样，新 Seed 不能直接沿用旧 Contract 的 Dense/Root 分数。

主要实现：[prepare_seed_run.py](../tasks/greedylore_autoresearch/scripts/prepare_seed_run.py)、[bootstrap.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/bootstrap.py)、[compression.py](../tasks/greedylore_autoresearch/grader/src/greedylore_autoresearch_grader/compression.py)。

v6 通信计量集中在宿主 [communication_meter.py](../tasks/greedylore_autoresearch/grader/src/greedylore_autoresearch_grader/communication_meter.py) 与 NCCL interposer；Linux 启动环境需提供系统 C 编译器 `cc`，首次使用按源码哈希编译缓存，无新增常驻服务。支持锁定环境的标准 NCCL 调用，统计模型字节而非 NIC 流量；不支持其他传输或 CUDA graph replay，也不是防恶意原生代码的安全边界。[communication.py](../tasks/greedylore_autoresearch/grader/src/greedylore_autoresearch_grader/communication.py) 聚合逐 rank 证据并执行独立于质量的预算检查；续训沿实际 checkpoint 来源累计，恢复缓存不重复计量。

已发布的入口默认使用 v6，沿用按 workload 的整段通信门槛，并以相对同 Contract Dense 的测时效率计分。可选 v7 在建 Run 前固定语言验证目标和验证间隔，另建同 Contract 的 Dense 与 Root 证据。已有 Run 继续按其保存的协议执行。目标、门槛及版本规则见[评估规范](../tasks/greedylore_autoresearch/references/evaluation_tasks.md#fixed-root-utility-opt-in-v7)。

## 3. 研究树与调度

一个 Node 对应一个核心研究假设，开发轨迹和普通 Git commit 不各自创建 Node。普通节点用 `parent_node / problem_ref / question / rationale / approach / checks` 登记研究起点和初始设计，宿主将初始定义写入 v5 `research.json`，固定一个 Parent、其 Research SHA 和来源引用；后续设计及观察追加到宿主管理的研究档案。核心假设改变需要另建 Node。Root `N000` 的来源和候选由 bootstrap 固定，不走普通选题与开发循环。

Parent 必须已经完成 Research Analysis 和 Engineering，或按宿主规则明确跳过 Engineering。质量失败节点仍可产生有信息的 Analysis，完成后可供后续研究引用。Child 从 Parent 的固定 Research SHA 出发；Engineering SHA 和 Analysis 可供研究参考，不替换 Research 继承基点。研究方向与代码 Parent 由 Researcher 结合选择，宿主不分配研究类别。当前没有集中式 MCTS/UCT 选点公式。

当前任务按 Run 配置中的 `max_active_nodes` 接纳 Node。正整数上限调低时，已获准的节点继续到完成，空位按原顺序补入；上调在下一次协调时生效。正式评测的 `grader.parallel.max_workers` 独立生效，daemon 检测到变化后等待所有已派发的评测结束，再按新上限派发。一个 Node 跨 Research、Analysis 和 Engineering 持有同一名额；Researcher 退休不释放名额，整个 Node 完成才释放。此模式下独立的 Researcher/Engineer 数量配置不再决定准入。恢复旧积压时优先推进较早的 Node，后续节点保留代码、会话和预算并等待。

`WorkflowStore.reconcile()` 生成 assignment roster，CORAL Manager 据此启动、恢复或退休生产 Agent；可信 dispatch filter 在正式执行前再次核验准入。各 Node 的 Research Analysis 可并行，Memory 使用独立的串行队列。常规调度信任宿主记录的完成状态并检查 canonical 报告存在性，复用本次 reconcile 的准入结果；发布、Parent 选择、显式完成检查和 checkpoint 删除仍校验相应身份、结构和正式资格；新 Analysis 不逐条认证科学引用，旧格式保留原证据校验。缺失或符号链接报告则继续占用名额。

Researcher／Engineer 的模型与推理强度由 `agents` 及各角色 assignment 配置；Analyzer 使用 `grader.args.analyzer_model`／`analyzer_reasoning_effort`，带诊断与只读入口均传递这些设置。Memory（Summary／Wisdom）单独使用 `memory_model`／`memory_reasoning_effort`，不继承 Analyzer 的强度。未配置时保留 CLI 默认行为。模型设置在会话启动时生效，修改活动 Run 后需停止并恢复相关会话；已发布 Analysis 不会因模型配置变化自动重写。

主要实现：[state.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/state.py)、[lifecycle.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/lifecycle.py)、[dynamic.py](../coral/agent/dynamic.py)、[manager.py](../coral/agent/manager.py)。

## 4. 执行、评估与可信发布

生产 Agent 在独立 worktree 中工作，Codex 的任务入口写入生成的 `AGENTS.md`，链接角色文件和公开 toolkit。Researcher/Engineer 的进程恢复沿用原身份与会话；Analyzer 使用独立会话、固定代码身份和允许访问的公开证据；新 v5 按需浏览公开根，历史协议保留冻结输入。当前任务关闭通用 heartbeat，动态工作流仅支持单岛。

Agent 通过 `autoresearch` 与 `coral eval` 等既有入口请求操作。宿主根据已登记进程身份验证 assignment、阶段、候选 SHA、固定 anchor 和预算。私有状态、评分记录和正式产物由可信入口维护；生产 Agent 不直接改权威研究树。正式 grader 在固定 commit 的隔离 checkout 中运行；分阶段 Research 控制器管理开发训练、诊断和冻结后的最终组件，使用同一固定 Contract 与评估实现。

v7 由宿主调度语言训练和固定数据上的真实验证。训练入口在计划验证点记录 loss，宿主核对逐 rank NCCL 训练区间及对应验证点，累计从轨迹起点到首次达标的模型字节。额外验证和通信计量限于语言训练评估，350M BF16/FP32 timing 独立执行并保留完整窗口和可比性检查。硬件证据保留拓扑和 NUMA 信息，满足评估规范的 timing 可跨拓扑比较。续训的通信证据随实际 checkpoint 轨迹合并。实现见 [quality.py](../tasks/greedylore_autoresearch/grader/src/greedylore_autoresearch_grader/quality.py) 和 [communication.py](../tasks/greedylore_autoresearch/grader/src/greedylore_autoresearch_grader/communication.py)。

v7 grader 核对最终质量、首次达标通信和可比 timing，证据齐全且过门槛才用固定 Root 汇总正式 Research U。相对 Dense 的效率仍作为测时诊断及 Engineering 评分，Engineering 的质量沿用冻结的 Research 证据。提名发生在冻结时，依据完整的开发有效性、质量及资源记录。最终 U 大小不影响已冻结候选，后续 Engineering 的准入仍要求有效的正式 Research 证据。公式和前置条件见[评估规范](../tasks/greedylore_autoresearch/references/evaluation_tasks.md#fixed-root-utility-opt-in-v7)，评分实现见 [first_hit_utility.py](../tasks/greedylore_autoresearch/grader/src/greedylore_autoresearch_grader/first_hit_utility.py)。

Researcher 持有的四卡 reservation 从 GPU 开发阶段延续至最终评估全部终态或明确跳过，各子任务串行借用。独立 Research Analysis 与 Engineering 使用各自受控执行入口和预算。具体排队、恢复及等待规则见运行时文档。

主要实现：[trusted_writes.py](../coral/grader/trusted_writes.py)、[submission.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/submission.py)、[staged_research.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/staged_research.py)、[staged_execution.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/staged_execution.py)、[任务 grader](../tasks/greedylore_autoresearch/grader/src/greedylore_autoresearch_grader/grader.py)。

## 5. 分析、记忆与可观测性

Research Analysis 区分机制解释、竞争解释、实际收益及未知。新 Research 子节点的研究档案采用 v5（Root bootstrap 保留原格式）：`research.json` 包含初始规范和迭代，`analysis.json` 是直接交接，`engineering.json` 保存 Engineer 的最终判断；不再生成独立 Spec 或派生 handover。历史记录由兼容读取入口处理。Agent 提交 assessment/findings/open_questions，宿主仅检查基本结构、身份和版本，研究解释和证据充分性由 Agent 判断。

Memory 对新报告使用公开目录的只读访问，按需浏览相关文件；旧格式保留历史输入兼容。执行结果以节点内 execution 记录关联代码、状态和输出，权限、预算、去重及正式评估约束仍由宿主负责。

Node 完成后异步触发 Memory，串行更新 `research_summary.md`、`engineering_summary.md` 和 `wisdom.md`。Summary 提供结果导航，Wisdom 随新证据更新全局认识、开放问题和可能的研究方向，保留适用边界及版本化来源。Researcher 在选题前阅读 Wisdom。Memory 发布不阻塞 Node 完成。覆盖记录与产物详见[产物文档](greedylore-autoresearch-artifacts.md#4-analysishandover-与全局记忆)。

状态以文件和 Git 持久化。`tree.md`、节点 README、`evaluation.md` 是派生视图；原始 Attempt、执行记录、Contract 和固定 Git SHA 用于核实事实，Analysis 在这些事实之上解释。通用 Dashboard 的 Git Attempt DAG 与任务的 Parent 研究树不同，`improved` 标签也不等于质量门槛通过。

主要实现：[analysis.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/analysis.py)、[engineering.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/engineering.py)、[memory.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/memory.py)、[navigation.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/navigation.py)、[web API](../coral/web/api.py)。
