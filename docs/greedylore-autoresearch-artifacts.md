# CORAL AutoResearch 产物：组织、内容与保存规则

更新：2026-11-24，依据当前仓库实现；不表示已部署到活动 Run。本文适用于 GreedyLoRE 和 ARC-TopK 的单岛任务。先从 [架构](greedylore-autoresearch-architecture.md) 理解分工，从 [工作流](greedylore-autoresearch-workflow.md) 理解阶段；本文说明如何定位和解释实际记录。

## 1. 身份与证据层次

| 身份 | 含义 |
| --- | --- |
| Run | 一个持续研究工作区，保存配置、Contract（固定评估协议）、代码和状态；停止／恢复进程可沿用同一 Run |
| Node，如 `N001` | 一个核心假设及其开发、最终评估、Analysis 和 Engineering；`N000` 是固定 Root |
| 设计轮次／轨迹 | Node 内的一份冻结设计及对应训练；暂停和原样续跑仍属同一轨迹 |
| 候选 SHA／Attempt | SHA 是固定代码版本的 Git 提交标识，Attempt 保存正式提交及其评估历史；一个开发 Node 可有多个候选，最终只选一个 Research SHA |
| 执行／请求 ID | 区分一次训练、timing、诊断或 grader 调用；分阶段任务使用显式请求 ID，普通 grader run 通常生成 UUID |
| Analysis 版本 | 新报告为 `analysis.json`／`engineering.json` 内的 `version`，历史格式如 `research_analysis_v1`；与训练轮次、测速 repetition、执行 ID 分别编号 |

`tree.md`、节点 README 和 `evaluation.md` 是导航或投影，不替代原始执行证据。公开研究档案记录设计、观察、决策和最终选择；Analysis 解释这些事实，Summary/Wisdom 汇总认识。核实结论时沿引用回到固定 SHA、Contract、执行记录和结果，不能只读摘要。

## 2. Run 布局

以下展示新 v5 Research 子节点的主要路径，文件在对应阶段产生，并非启动时全部存在。Root bootstrap 和历史节点仍保留各自原格式；研究档案 v5 与评估 Contract v5 是独立版本。

```text
<run>/
├── repo/                                # Git 对象及候选代码历史
├── agents/<agent_id>/                   # 生产 Agent worktree，可退休
└── .coral/
    ├── config.yaml                      # 保存的运行配置
    ├── private/                         # 宿主持有，Agent 不直接访问
    │   ├── eval_contract.yaml
    │   ├── dense_references/
    │   ├── root_bootstrap.json
    │   ├── autoresearch_state.json
    │   ├── research_records/<Node>.json  # 研究档案权威状态与请求身份
    │   ├── research_staged/<Node>.json   # 请求身份、预算与恢复 journal
    │   ├── analysis_history/<Node>/     # canonical 报告修订前的历史版本
    │   ├── dynamic_artifacts.json
    │   ├── checkpoint_retention.json
    │   └── memory_state.json
    └── public/
        ├── attempts/<SHA>.json
        ├── eval_logs/<SHA>/<execution-id>/ # Root、历史协议及其他任务
        ├── diagnostics/                 # 历史诊断及附件
        ├── logs/
        └── notes/
            ├── tree.md
            ├── nodes/<Node>/
            │   ├── README.md            # 节点产物导航
            │   ├── research.json        # 初始定义、迭代及最终选择
            │   ├── evaluation.md        # 派生评估导航
            │   ├── analysis.json        # Research 判断与问题，直接交接
            │   ├── engineering.json     # Engineer 最终判断
            │   ├── attachments/<agent>/<request>/ # 可选附件、manifest.json
            │   └── executions/<request-id>/
            │       ├── execution.json   # 代码、身份、状态及输出／日志引用
            │       └── outputs/         # 训练／timing／诊断适配器结果与日志
            ├── toolkit/                 # 角色操作参考及资源目录
            ├── research_summary.md
            ├── engineering_summary.md
            └── wisdom.md
```

历史节点可能另含 `spec.md`、`handover.json`、`research_details/` 和带版本号的 Analysis JSON／Markdown／evidence sidecar；新子节点不生成这些兼容副本。Root 的固定定义仍使用 `spec.md`，普通 grader 和历史执行仍可能写 `eval_logs/`。

Agent 通过运行时共享目录访问公开文件，如 `.codex/notes/`。返回的 `eval_logs/...`、`notes/...` 引用通常相对于本 Run 的 `.coral/public/`，不表示 worktree 中又存了一份结果。代码应通过 Run 的 Git 历史和固定 SHA 查找，不依赖已退休 Agent 的 `source_worktree` 路径。

v5 Contract 的 `seed` 声明包含 ID、Root 描述、上游仓库／commit 和导入文件哈希。候选内的 `source_manifest.json` 区分 GreedyLoRE 原始快照、ARC 导入源、适配后哈希与原因。`root_bootstrap.json` 保持既有 v1 结构，其中 `source_commit` 是适配后的本地初始代码快照 S0，不能当成 ARC 上游 SHA。Seed ID 与训练随机种子也是不同概念。独立 Seed 的 Dense 目录及旧 Contract 兼容规则见工作流文档。

## 3. 研究档案与正式结果

节点研究档案位于 `<run>/.coral/public/notes/nodes/<Node>/research.json`，新注册采用 version-5 格式（档案格式版本），旧 v2/v3/v4 档案仍可读取。新 Research 子节点的初始定义统一保存在 `origin`，不发布独立 `spec.md`；内部初始定义读取接口优先读取新档案，兼容历史 Spec。`origin` 保存研究起点及来源；`iterations[]` 保存各轮设计 `design`、固定代码版本 `code_sha`、执行、观察、测时和决策；`selected_iteration` 记录最终选中的轮次，`selection_rationale` 记录选择理由，`final_evaluation` 追加冻结后的各项最终评估证据。旧设计、负结果和修正理由不覆盖。Agent 经托管命令请求宿主更新档案，不能直接编辑公开文件。

当前精简注册直接校验并保存 `parent_node / problem_ref / question / rationale / approach / checks`，附加 Host 的固定 Parent SHA 和来源引用；不再先派生旧 Spec 或 `research_intent`。中断期间只保存待完成的原始注册请求，发布成功后清除。历史输入仍由兼容适配器读取。`README.md` 与 `evaluation.md` 保留为 Host 派生的导航／评估视图，不属于 Agent 交接协议。

job 指一次训练、测时或诊断任务；journal 是宿主保存其请求、状态与结果的执行账本。它们与可计分的正式提交 Attempt 不一一对应，例如暂停训练或运行诊断都不等于完成正式评估。`research finish` 冻结候选后完成最终评估并发布相应正式结果，开发质量通过不等于最终评分成功。Root 的固定候选直接走正式评估。Engineering 只重新测效率，质量继承自固定 Research 代码版本，标为 `inherited (provisional)`，表示没有重新实测质量。

新 v5 公开档案省去重复的 checkpoint `config / model_layout / files` 和完整 parent snapshot，不生成 `research_details` 副本；执行输出持有具体运行元数据，parent 关联保留路径和哈希。宿主私有状态保存请求去重及恢复所需信息。

有 canonical `execution_record` 入口的测速结果，在公开 `research.json` 和命令返回视图中省去 `bundle.metadata` 下的 `hardware_comparison / evidence_paths / evaluation_policy / contract_hash / source_commit`。完整字段保留在所引用 `execution.json` 的 `result` 中；默认视图仍保留指标、波动、可比性、警告、失败原因和计时协议。没有该入口的记录保持完整，不新增详情文件。此前已发布的 v5 视图仍可校验，重新发布时采用精简格式。

历史 v2/v3/v4 公开阅读视图与私有研究档案分开：公开 `research.json` 省去 checkpoint 的 `config / model_layout / files` 及 `parent_handover.snapshot`，在受影响的 origin／observation／timing／Final 条目附上 `detail_ref`。宿主先将该条目的精确原内容保存为 `notes/nodes/<Node>/research_details/<SHA256>.json`，再发布视图；引用的文件确实存在，文件名按原始字节计算 SHA256。指标、失败原因、可比性、checkpoint 限制和研究判断保留。细节缺失或内容不匹配会阻止校验，不用空内容替代。Analyzer 冻结证据时携带这些文件，Engineer 仍读取同一路径，由宿主核对公开视图和完整记录。

私有档案和执行 journal 保持原有恢复、计数和幂等性职责。既有 observation 写入时对完全匹配 checkpoint manifest 的 `config / model_layout` 去重机制不变；其 `manifest_ref / manifest_sha256` 仍指向原证据。没有运行中档案的批量迁移；历史全量公开档案仍可校验，历史协议档案更新／重发时仍按原协议生成其视图，新 v5 档案使用不含 detail sidecar 的视图。Checkpoint 元数据存在不代表 tensor 仍被保留。

正式 Attempt 位于 `<run>/.coral/public/attempts/<SHA>.json`，保存状态、评分、反馈、候选归属及 `metadata.grader_runs` 等运行历史。普通 grader 的同 SHA 基础设施重试追加执行记录与日志目录，不抹去原失败。分阶段 job 的关联及恢复以请求 journal 和 `research.json` 为准；预算看宿主记录，不能按日志目录数量推算。

定位测量时，先看节点目录中的 `research.json`／`evaluation.md` 及 Attempt 的证据引用。新 v5 分阶段执行位于 `notes/nodes/<Node>/executions/<执行ID>/`；`execution.json` 记录状态、固定代码、预算信息及 stdout/stderr 的实际路径，适配器产物保存在 `outputs/`，不额外复制一棵 `eval_logs` 目录。下面表格列的是执行输出内可能出现的文件。新 v5 Engineering 正式测时也使用节点内的 `engineering-<UUID>` 执行目录；Analyzer／Engineer 诊断分别使用带角色和任务身份的执行 ID。Root、其他任务及历史执行仍以 `eval_logs/<SHA>/<执行ID>/` 为证据根。所有引用以该次宿主返回路径为准；私有恢复缓存及外部大型 tensor 不搬入节点公开目录。

| 内容 | 作用 |
| --- | --- |
| `quality/<workload>/all_results.json` | `<workload>` 为评估任务名，如 `llama130m_muon`；保存语言最终 validation loss、步数及训练配置，vision 保存对应 validation 指标 |
| 语言训练输出中的 `communication/rank-<rank>.jsonl` 与 `communication/validation/step-<step>.json` | opt-in v7 保存各 rank 的训练通信区间及对应验证点的 loss，供宿主核对完整轨迹、首次达标和策略身份 |
| `efficiency/r1-350m_adamw_bf16/` 等 | 350M 模型、AdamW、BF16 下的测时原始结果及配置；`r1` 是第一轮，第二轮 `r2` 按相反精度顺序执行 |
| `*.process/` 中的 `process.json`、stdout/stderr | 实际命令、退出状态及超时情况；stdout/stderr 分别是标准输出／错误输出日志。部分 staged 执行还在执行目录根部保存 `process.json` |
| `evaluation_context.json`（相应评估路径提供时） | 该次固定评估的任务配置、门槛及匹配 Dense 信息 |
| GPU 资源事件、来源身份及 checkpoint manifest | 记录使用的 GPU、实际代码版本，以及 checkpoint 文件清单和哈希；具体文件位置按该次执行返回的证据路径查找 |

实际目录名由该次执行返回的证据路径确定；旧 v1–v3 timing 仍可能含 `130m_adamw_*`。staged 执行 ID 可来自请求 ID 并带阶段后缀，不必是 UUID。某个 `all_results.json` 已存在、stderr 非空或单个组件 completed，都不足以判断整个评估成败，应结合终态、失败类别、Contract、完整配方与硬件可比性。Timing 是异步 DDP 端到端 step time，不是独立通信耗时，bucket 字节也不等于实际网络流量。

硬件证据保留各运行的拓扑指纹和 NUMA 分布。重新生成测时视图时，符合现行可比性条件的历史 `cross_topology` 结果显示为可比，原始 Attempt 仍保留当时的记录。

## 4. Analysis、Handover 与全局记忆

新 v5 Research Analysis 作者提交 `assessment`（`answer` 列表、机制及实际收益 verdict）、`findings`（`text / evidence_refs` 列表）和 `open_questions`（`question / test` 列表）。宿主在单一 `analysis.json` 中补入 `node_id / mode / research_sha / version`；Engineer 的 `engineering.json` 保存同样的基本身份以及 `summary / findings / limitations`。新格式不生成 Markdown、evidence sidecar 或派生 handover，不对科学文字长度、finding 数量或后续问题数量设置任意配额；仍校验字段结构、类型、固定身份和发布版本。空 findings 可表达没有新发现，证据是否足以支持结论由作者与审阅者判断。

当前公开文件保存最新版本。同一版本相同内容可幂等重发，冲突内容拒绝；合法递增修订先将旧 JSON 保存到宿主私有 `analysis_history/<Node>/`，再替换 canonical 报告。公开路径不等于永不变化的版本标识，引用应说明版本、SHA 和判断背景。模型 `output.json` 存在不表示正式发布完成；宿主封存输出和发布状态用于中断恢复，无需重复调用模型。

新 Analyzer 从本 Run 允许访问的公开根按需读取 `research.json`、Evaluation、执行结果及相关历史，并使用固定 Research SHA 的代码和受控 checkpoint 挂载；不逐文件复制整个研究树或生成引用认证清单。宿主保留冻结研究身份、执行预算和评估有效性约束，发布时不认证每条科学引用。持久执行／诊断记录仍是核实证据的入口，临时工作文件不能因此被当成已归档的执行事实。Engineering 同时产生的新结果不改变 Research Analysis 的固定研究身份。

新子节点直接读取父节点 `analysis.json` 的 `open_questions`，按顺序提供 Q1、Q2 等选题引用，不再生成 `handover.json`。引用旧版 handover 时沿用已发布的问题编号。父来源关联保留路径和哈希。训练准入接受注册时固定的新版 JSON 引用及历史版本化 Markdown 引用，并检查文件存在、路径位于 notes 根内且不经过符号链接。Engineering 作者提交总结后由宿主发布，不另调用 Engineering Analyzer。

历史 Analysis 继续按原记录解释：包括 JSON-in-MD、完整 JSON＋Markdown，以及精简阅读 JSON／Markdown＋`.evidence.json` 的三文件格式。当前为旧版 Node 生成 Analysis 时，Analyzer 读取冻结证据并提交 `summary / findings / limitations / handover`。历史 handover、最多两项问题、引用清单／sidecar 哈希校验和冻结输入复制规则仅适用于对应旧协议；不会据新格式规则重写历史报告。旧 Analyzer 输入可能包含 `evidence_manifest.json`、`evidence_index.md` 和 detail 文件，容量限制可能使部分原始证据未复制，不能声称已检查未提供的细节。

每个 Node 完成后异步排队 Memory，单 worker 发布三份文档：研究 Summary、工程 Summary、Wisdom；不是“累计三个节点才更新”。宿主维护三者的 `processed_analyses`，全部发布成功才确认本次整理。已封存的输出可用于中断恢复而不再调用模型。覆盖记录表示已纳入的 Analysis 版本，不保证每次读取全部历史；旧 Run 缺少 Wisdom 时可补入既有覆盖。

迁移旧 Run 的研究档案时，在当前 Run 的 `.coral/config.yaml` 中用 `grader.args.memory_archive_roots` 登记 `notes/` 下的归档目录名，例如 `[archive-v5]`。Memory 保留 `archive-v5/nodes/N001/analysis.json` 这样的完整来源路径，以区分当前 Run 的同号节点。归档报告参与引用与来源校验。只有当前 `notes/nodes/` 的正式完成记录触发整理。

`wisdom.md` 简要呈现全局研究进展、可复用认识、开放问题及值得继续的方向，随新证据修订。研究 Summary 记录典型方法和结果，工程 Summary 记录实现取舍、实测性能和未解决问题。Wisdom 设独立的开放问题章节。Memory 每次返回三份文档更新后的完整正文，由宿主添加覆盖记录并发布。沿相对 `notes/` 的来源链接查阅相应版本的 Analysis。结构示例见 [Memory 提示词](../tasks/greedylore_autoresearch/prompts/global_memory_manager.md#4-examples)。

Memory 对包含新 `analysis.json` / `engineering.json` 的任务直接开放本 Run 的公开只读根，不逐文件复制或重新封装原始证据。任务描述 `memory_task.json` 位于会话 scratch，列出触发节点、待整理报告和累计覆盖；`notes_root` 明确引用基准。历史格式任务继续使用兼容准备路径。Agent 按当前问题读取相关历史和执行输出，覆盖列表不代表逐文件检查。

## 5. 诊断与补充证据

新 v5 Analyzer／Engineer 的诊断公开入口与 Researcher 执行一致：

```text
public/notes/nodes/<Node>/executions/<role>-<task>-<request>/
├── execution.json
└── outputs/
    ├── scripts/
    ├── input-results/
    ├── results/
    ├── stdout.log
    ├── stderr.log
    └── artifact_inventory.json
```

工作 workspace 和隔离执行副本留在动态存储。Host 返回公开 `record_ref` 及已归档结果路径，后续角色在工作目录退休后仍可读取。历史诊断保留 `public/diagnostics/<task>/records/<request>/record.json` 路径。手动上传附件位于新节点的 `attachments/<agent>/<request>/`，包含 `manifest.json` 和提交文件；附件不是一次执行，不伪装成 `execution.json`。


这是逻辑视图；节点的大型 workspace 可位于宿主管理的动态根。引用优先使用返回的持久 `record_ref` 和归档文件。请求 ID 相同且参数相同返回原任务；改变脚本或参数需要新 ID。排队中的可写脚本不等于最终执行输入，获准执行时冻结的快照才用于归因。归档有限额，缺失或超额文件会明确记录；不保证超大输出完整保留。

Analyzer 的进程会话日志与某次诊断的 stdout/stderr 是两层记录。普通非诊断 runner 的系统临时目录不属于稳定证据归档，ephemeral 会话也不承诺完整可恢复的对话。Engineer 使用 claim 返回的本 Run 专属 scratch；Researcher 诊断另由 staged job 留存。路径和身份边界见 [运行时文档](greedylore-runtime-reliability-design-20261029.md)。

通过 `autoresearch evidence archive` 上传的自检附件带作者、SHA 和内容哈希，但属于 Agent 提供的材料；不等于宿主验证过的实际执行。受管诊断记录与附件需分别解释。

## 6. Checkpoint、清理与备份

大型 tensor、候选快照、编译及临时产物位于 `dynamic_artifact_root` 下按 Run/Node 组织的动态空间，默认 `/dev/shm/wyr_tmp`。公开目录保存小型 manifest、配置、指标、日志和归档；公开 manifest 与私有存储账本关联，不能据其存在承诺 tensor 仍在。

开发期间保留当前最佳候选及正在执行任务所需的 payload，其他终态候选可被裁剪；冻结后为 Analysis 保留选中候选的终态 checkpoint。无合格候选时保留失败代表供分析，不因此获得 Engineering 资格。普通 Node 完成且 grader、诊断与 Analyzer 排空后清理动态产物和评估 tensor；Root 保留 baseline checkpoint。宿主先记完成与删除账本，再清理，错误留待后续重试。

清理后 Spec、研究档案、Attempt、指标、日志、Analysis 和 Git 身份继续保留；Node 可作为代码／Analysis Parent，但被清理的 tensor 不能再用于续训或诊断。checkpoint 描述中的 `access`、`retention`、`diagnostic_path` 说明当前权限和可用性：manifest 可公开读取，tensor 仅由宿主选择并挂载到受管诊断。

恢复需要完整 Run 的配置、私有状态与基线、公开证据和 Git 对象，单独复制 `notes/` 不足以恢复工作流；动态 tensor 还受外部存储寿命约束。对外分享应选择公开产物，不分发凭据或私有会话目录。共享状态的 Git 快照排除 tensor 和运行缓存，仍保留 manifest、指标、日志与分析；历史大对象不会由当前忽略规则自动回收。

用户明确作废整轮产物并要求重新开始时，操作方先停止所属控制进程及作业，再清理受影响的报告、输出缓存、执行账本、派生工作树和动态 tensor，重建导航及交接。新一轮沿用原有预算限制，从清理后的账本重新计数；不额外继承被作废阶段的消耗。未受影响的 Root 基线、Analysis 和操作审计按本次授权范围保留。普通中断恢复仍沿用已有账本及消耗，不隐式重置额度。

## 实现入口

初始定义读取：[node_records.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/node_records.py)。研究档案与执行：[execution_storage.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/execution_storage.py)、[research_record.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/research_record.py)、[staged_execution.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/staged_execution.py)。产物发布与导航：[artifacts.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/artifacts.py)、[navigation.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/navigation.py)、[validation.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/validation.py)。存储与清理：[runtime_artifacts.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/runtime_artifacts.py)、[checkpoint_retention.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/checkpoint_retention.py)、[node_cleanup.py](../tasks/greedylore_autoresearch/autoresearch/src/autoresearch/node_cleanup.py)。

### 前瞻质量策略身份

`private/prospective_policy.json` 由宿主保存固定的 grandfathered Node IDs、原始合约 hash 和新质量阈值；`notes/toolkit/evaluation_policy.json` 是 reconcile 发布的只读说明。新 Node 的提交元数据、执行结果、Final 缓存及 timing context 绑定 `policy_hash` / `base_contract_hash`，防止跨策略复用证据。该身份不替代既有合约身份，也不重写旧记录。质量策略不生成通信参照或计量文件。
