# CORAL AutoResearch 历史验证索引

整理：2026-11-02。本文保留既有引用路径，汇总历史验证的版本、证据与限制；**不表示这些检查在当前 HEAD 重新执行过，也不表示活跃 Run 已部署最新代码**。当前机制见 [架构](greedylore-autoresearch-architecture.md)、[工作流](greedylore-autoresearch-workflow.md)、[产物](greedylore-autoresearch-artifacts.md) 和 [运行时](greedylore-runtime-reliability-design-20261029.md)。

## 1. 验证记录与可追溯来源

原顶层临时报告已合并到本索引。完整原文保存在整理前的 Git commit `64aa372`，可按下表路径读取，例如：

```bash
git show 64aa372:docs/greedylore-autoresearch-e2e-audit-20261026.md
```

| 日期／来源文件（`docs/` 下） | 当时的主要证据 | 验证边界 |
| --- | --- | --- |
| 10-26，`greedylore-autoresearch-e2e-audit-20261026.md`，被测 `8532a37` | 864 passed、2 skipped；6 个 staged 场景及 2 个兼容多节点场景；另有清理后产物接入 Memory 的增量／幂等检查 | 训练、GPU、模型输出为替身；缺 bubblewrap 的两项跳过不作为隔离成功 |
| 10-27，`greedylore-v4-recovery-plan-20261027.md` | 短 TMPDIR、IPC 快速失败、来源 SHA、checkpoint JSON 配置规范化及嵌套诊断路径修复；定向检查与真实 CPU/Gloo、局部 CUDA／模型探针分别记录 | 多次分阶段检查不是同一全量回归；局部探针不等于真实首节点完整科学评估；记录末尾仍有未完成的运行验收／清理 |
| 10-29，本文件原版，范围 `e0c3302..8d206cb` | 传输、资源视图、预检、受理回执；6 个 staged 场景通过，补充 97 项检查通过；真实 UDS、SRT/bwrap 与 CPU/Gloo 探针 | 首次受影响套件 234 passed、2 failed，缺 SRT PATH；补齐后 SRT 专项 2 passed。兼容副本的 115+1 项使用历史 legacy 资产，不等于主工作区全量通过 |
| 10-29，`greedylore-luna-behavior-validation-20261029.md` | fresh Luna 自编诊断与 Engineering 总结；生产者退休后独立消费者读取公开证据并核对哈希 | 首轮暴露跨 Run scratch 污染、未归档自由文本引用及哈希规则误读；重复和辅助澄清均保留，不记为首次盲测成功 |
| 10-29，`greedylore-luna-runtime-fixes-validation-20261029.md` | Run 专属 scratch、持久引用校验及清理后消费；199 项唯一相关检查；20 个 Engineer／18 个 Analyzer 已存在证据逐一核验 | GPU／科学输入合成；Analyzer 使用桥接启动器和未启用 authorizer 的测试 publisher；两条原始评估引用缺失，清理后的 checkpoint 不可由公开消费者重算 |

10-29 初始可靠性范围的独立代码审查记录为 0 Critical、0 Important 和 1 个已修正文档问题；审查者没有重跑广泛测试。后续 scratch 与引用修复有独立归档，不能将前一范围的审查自动套用于后续所有提交。

## 2. 保留的证据位置

本地持久归档在 `/home/wyr/coral-validation-artifacts/`：

- `greedylore-luna-behavior-20261029.tar.gz`：初轮行为、失败、干净重复、消费者与辅助哈希复核。原报告记录 SHA-256 为 `45b293051091a980ed4e9f006f50491e0f0bbfa6bfa8b4d2f47fe4341fdb28ee`。
- `greedylore-luna-runtime-fixes-20261029.tar.gz` 及相邻 `.sha256`：修复后的 fixture、生产者记录、退休后证据、首次与修正消费者报告。
- `greedylore-runtime-fixes-reviews-20261029.tar.gz` 及相邻 `.sha256`：修复审查材料。

原 10-26 审计目录为 `/tmp/coral-e2e-audit-20261026-8532a37/`；10-29 staged 输出为 `/tmp/coral-runtime-reliability-staged-final/`。这些是历史临时位置，可能已被清理，不视为跨机器持久接口。其他探针位置与精确命令保留在 Git 原报告中；本次整理未重跑历史实验或逐一重验归档内容。

## 3. 如何解释这些检查

脚本化模拟可覆盖真实 CLI、可信进程身份、冻结、恢复、发布、哈希与清理，同时替换昂贵执行边界。实际模型行为测试另外验证角色能否使用接口，但桥接启动器、合成发布身份及缺失历史输入仍限制结论。CPU/Gloo 状态 roundtrip 不自动证明完整训练中断与连续执行的轨迹等价；任一层检查都不能代替真实 GPU/NCCL 质量和性能测量。

初轮 Luna 暴露的问题已形成 Run 专属 scratch、持久引用校验和哈希规则说明；这不追溯改变初轮失败或宣称所有自由文本文件自动归档。修复后独立消费者首次混用哈希规则并把两个 fixture 当成同一谱系，澄清后的复核及其缺失输入限制仍一并保留。

## 4. 后续实现的验证入口

- 2026-11-03，`638a6fe` 的公共诊断环境与预算继承实现曾通过 **129 项检查，254.61s**，包含真实 CPU 依赖加载、本地 socket 往返和 staged 模拟；昂贵训练及模型输出使用测试替身。用户随后明确整轮作废重跑应重置额度，因此预算继承实现和对应 `test_discarded_budget.py` 已撤销；保留 [诊断环境测试](../tasks/greedylore_autoresearch/tests/test_diagnostic_runtime.py)，原有轨迹、工程评测、timing 与诊断预算按正常账本计数。历史通过数不表示撤销后的版本已重新执行同一套检查。

  撤销后重新执行诊断环境、研究轨迹、staged timing、staged research 与真实诊断往返检查，**87 passed in 7.25s**；另以真实 `authorize_attempt` 验证原有工程评测上限的 7 个准入边界（4 次成功／10 次总执行）。五个预算模块逐字节恢复到 `638a6fe` 前的版本，没有新增重置或继承接口。活动 Run 的角色产物与账本由一次性操作方清理后重新启动，Root／Dense 的 105 个文件哈希保持一致；这不表示新一轮研究已经完成。

- `6fe3573`：减少常规 reconcile 对已完成历史证据的重复检查；对应 [test_workflow_hot_path.py](../tasks/greedylore_autoresearch/tests/test_workflow_hot_path.py)，发布／Parent／清理的完整校验仍保留。
- `64aa372`：声明式 GreedyLoRE／ARC-TopK v5 Seed；对应 [test_arctopk_seed.py](../tasks/greedylore_autoresearch/tests/test_arctopk_seed.py)、[test_root_bootstrap.py](../tasks/greedylore_autoresearch/tests/test_root_bootstrap.py)、[staged 模拟](../tasks/greedylore_autoresearch/tests/test_staged_workflow_simulation.py) 及任务 README 的验证范围。此处列出可查入口，不新增通过数量或 GPU 效果结论。
- 2026-11-02，`9ede28a` 后的 launcher 参数修正：首次实际 Root 准备在训练前暴露 `torchrun` 对 ARC `--r` 的参数缩写歧义；三个真实单进程 CPU launcher 用例先复现失败，加入脚本前的 `--` 后，与 Seed、Root、契约、命令、策略、manifest、最终契约和 timing 的相关检查合计 **121 passed in 20.71s**。用例只运行参数探针，不加载模型或占用 GPU；不证明后续正式质量或性能。失败校准日志保留在 `/home/wyr/coral-experiments/arctopk-root-20261102/.coral/private/dense_reference_attempts/attempt-001-launcher-argparse/`，固定 A0 与 Contract 未重建。
- 2026-11-03，视觉入口校验修正：扩展 [ARC CPU/Gloo 用例](../tasks/greedylore_autoresearch/tests/arctopk_cpu_cases.py)，经过实际 `main()` 先复现 `unsupported vision compressor`，再验证两 rank、6 updates、跨压缩起始步的 Muon 训练，以及最终 checkpoint 中的 ARC 状态。仅替换 GPU 初始化、模型规模及数据来源等测试边界，使用真实 DDP、压缩 hook 和 checkpoint 实现；相关 ARC、视觉、manifest、策略、Root 与命令回归 **51 passed in 23.58s**。这不代表正式 GPU 评测成功；原 Run 的失败 A0 未替换或重试。

当前主工作区保留两份 legacy 角色文件的既有删除；依赖旧资产的测试可能受影响。阅读旧 Contract 的能力与当前能否初始化相应协议应分别核实。以后新增验证记录只记实际执行的版本、命令、结果与范围；例行文字修改无需复制历史通过数量或新建一份日期报告。

2026-11-03，角色模型设置传递：只读 Analyzer 与 Memory 的实际命令构造先复现未传 `--model`，补齐参数后，`test_analysis_cli.py`、`test_analysis_recovery.py`、`test_memory.py`、`test_analyzer_context.py` 合计 **65 passed in 0.95s**。测试替换模型进程边界，不调用真实模型服务；另行检查的 `test_parallel_analysis.py` 有 7 项因上述既有 legacy 文件缺失而失败，未恢复用户删除的资产。

2026-11-03，开场动态上下文外置：以 `9ee9ef0` 为修改前基准，通过 [离线回放脚本](../tasks/greedylore_autoresearch/tests/replay_prompt_artifacts.py) 读取 ARC-TopK Run 的 N000/N001/N002 已发布 Analysis，核对 91/306/181 条证据记录、源文件哈希及完整 manifest 往返一致。Analyzer 角色正文加动态 manifest／评估配置部分分别从 380,321／610,227／406,530 字符减至 16,240／16,837／16,589 字符（减少 95.7%／97.2%／95.9%）；加上首次读取的完整索引后分别为 28,071／55,477／38,225 字符。这是已发布产物的载荷回放，含分析后追加引用，不是历史开场消息精确重建；不含 checkpoint 说明、runner 后缀、后续证据读取或模型行为，不能据此推断整场 token 或科学质量改善。原 Run 只读，保存结果位于 `/home/wyr/coral-prompt-audit-20261103/verified-replay/`。

相关 Analyzer、Memory、公共上下文、checkpoint、引用路径与 CLI 回归 **137 passed、5 skipped**；CPU/Gloo 用例在允许 localhost 的环境通过，5 项真实 namespace 检查因环境无 bubblewrap 跳过，不能视为隔离验收成功。当前 staged 全流程模拟 **7 项通过**（6 个常规场景及 ARC-TopK success），使用脚本化 agent 和合成评估，验证实际启动输入、独立 Analysis、发布及清理，不调用真实模型或 GPU。旧协议全流程模拟的 2 项在启动前因既有 `workflow_rules_legacy.md` 缺失而失败；没有恢复已删除的 legacy 资产。GPT-6.1 Sol（high）独立检查改动及回放，核对 manifest 与索引无遗漏，并复核修正后的必读范围及按字段读取指引，无剩余阻塞项。实现未部署到活跃 Run。

复现载荷回放（输出目录需为新目录）：

```bash
.venv/bin/python tasks/greedylore_autoresearch/tests/replay_prompt_artifacts.py \
  --run /home/wyr/coral-experiments/arctopk-root-20261102 \
  --output /tmp/coral-prompt-replay \
  --baseline 9ee9ef033fda6348a84b7cb016b069099f521696
```

2026-11-03，研究记录重复明细与写命令回包精简：Development／Final 新观察仅在公共归档 manifest 与原 checkpoint 的 JSON 内容及类型一致时，外置 `config`／`model_layout`，保留引用与文件哈希；缺失、差异、路径不安全时保留原文。`design`／`decision` 默认短回执，`--full-output` 保留完整回包。研究记录、CLI、staged research／scheduling／timing、origin 与 runtime artifacts 回归 **143 passed in 6.31s**，包含 `true` 与 `1` 不得合并的先失败后通过用例；staged 全流程模拟 **7 passed in 239.85s**，使用脚本化角色及合成评估，不调用模型或 GPU。源码 Ruff 通过，测试文件忽略既有断言规则 S101 后通过。

只读实际 N001／N002 artifacts 回放位于 `/home/wyr/coral-prompt-audit-20261103/record-compaction/`。N001 的 4 份 checkpoint 明细可完整往返还原，研究记录由 276,424 降至 70,431 字符（74.5%）；N002 无对应重复明细，维持 42,597 字符。模拟 decision／design 回执分别 198／154 字符。原 Run 文件未改动；这些是序列化字符量，不代表整场 token 减幅。GPT-6.1 Sol（high）审查发现 JSON 类型比较边界，修复后复核无剩余阻塞。当前实现未同步到活跃 Run，历史研究记录不迁移。

另以 GPT-6 Luna（high）执行一次离线角色任务模拟：仅提供精简后 N001 记录、短回执、命令文档与引用入口，不提供原记录或标准答案；模型实际读取后，主 agent 用原记录核对。候选版本、开发／Final 指标、4 份 manifest 哈希、恢复限制、参数布局及回执边界均正确取得；初答未完整概述两个 Final checkpoint 配置，在不给标准答案的追问后从原入口补齐，关键字段与原记录一致；不能将其报告为首次回答无遗漏。未发现精简导致证据不可获取；单次明确任务清单模拟不代表自然研究过程必然主动读取必要证据。报告及验收保存在上述目录的 `luna-simulation.md`、`luna-simulation-verdict.md`。


2026-11-05，精简研究记录与合并 Research Analysis：注册／记录视图／CLI／staged 执行定向检查 **103 passed**；Analysis 发布、来源封存、崩溃恢复、Parent／公开上下文／Memory 传递、输入与 toolkit 检查 **160 passed, 1 skipped**。跳过项为实际 bubblewrap 隔离不可用，不能记作隔离验证成功。源码 Ruff、测试 Ruff（忽略既有断言规则 S101）和 diff 检查通过。独立审查发现并修复带空格 approach 的注册重试冲突、Memory 未携带 research detail 文件两项问题，均增加回归测试。文字审查核对三部分 Analysis、精简注册、引用入口、研究偏好及 1800 秒等待要求；prompt／角色／示例修改按用户要求保留未提交。

更广的 workflow-state 回归在原始分支与新 worktree 均为 **23 failed, 9 passed, 40 errors**，失败 ID 和原因一致，主要受仓库既有 `workflow_rules_legacy.md` 缺失影响。新 worktree 的 7 个 staged 全流程模拟均在 bootstrap 因 manifest 所列 `.DS_Store` 未随 Git worktree 提供而停止；本次不据此声称全流程通过，也没有补写历史资产或修改现有 Run。

只读实际记录回放使用 `/home/wyr/coral-experiments/arctopk-root-20261102/.coral/public/notes/nodes/N001..N012/research.json` 的读取快照，在 `/tmp/coral-concise-replay-grkugfu6/report.json` 保存源文件哈希、体积和校验结果，细节另存同一临时目录。12 份记录的每个移出条目均可沿真实 `detail_ref` 精确还原；相同 JSON 序列化下体积下降 11.3%–77.8%，其中 N001 从 276,424 降至 61,254 字节。该回放直接作用于当时公开记录，未模拟更早的 manifest 去重写入，因此不是相对于上轮精简的净增收益；字节减少也不代表完整 Agent 会话 token 或研究质量改善。原 Run 未写入、未部署新实现；没有新增模型或 GPU 科学实验。

2026-11-05，进一步使用 **GPT-6 Luna（high）** 做一次独立会话的离线 N001 模拟，采用当前未提交 prompt、三部分 Analysis schema、精简 research.json 和固定证据／代码快照；先分析，再提出元数据追问，未提供标准答案。首轮输出通过 schema／handover 校验，13 个引用文件存在；选定候选、主要质量／timing 事实及机制与实际收益区分正确。追问中三个 checkpoint 的指定配置、步数、world size、layout 数量和 replay 限制与原记录一致；父 handover 内嵌快照可读，源文件未随历史回放提供，模型没有声称重新核验其文件哈希。

该模拟也暴露上下文控制不足：research.json 从 276,425 降为 61,255 字节，但角色与共享 prompt 增加 1,515 字节；模型仍整块输出 manifest、checkpoint 及诊断 batches 并遭截断。两段分别记录 51／45 次成功读取、约 1.91 MB／116 KB 的截断前 stdout，不能视为 token 用量或生产最少调用数。单次 instrumented reader 仅支持一个 pointer，且模型误用 JSON `--length` 读取 Python 文件，影响独立代码核验；事后按行读取成功，不能归因为源文件缺失。没有旧 prompt 模型对照，不证明整场上下文或研究质量提升。完整输入、输出、读取记录和验收在 `/home/wyr/coral-prompt-audit-20261105/luna-concise-records/report.md`；本次没有进一步修改待审 prompt、部署 Run 或运行 GPU 任务。

随后按用户授权，仅加强共享读取指引的一段（较前次待审版本增加 366 字符），以 fresh GPT-6 Luna（high）复测。569 个输入文件核对后，仅 prompt 段落及会话路径不同，证据、schema、代码和单 pointer 读取器不变。独立分析截断前 stdout 从 1,910,324 降为 487,057 B，细节追问从 116,013 降为 13,750 B；三处 checkpoint 指定字段仍全部一致，首段 schema／handover 校验通过，14 个引用文件存在。但读取次数从 51／45 增至 141／68，首次至末次读取跨度也增加；首段仍有约 85 KB 子树输出及组合结果截断。这支持该样本输出量降低，不证明总耗时、真实 token 或科学判断质量改善。模型本次实际按行读取 hook／Muon 源码；完整报告在 `/home/wyr/coral-prompt-audit-20261105/luna-bounded-reading/report.md`。输入交付回归 67 passed、1 skipped；prompt 继续未提交，没有实施用户已撤回的 section 重组，也未新增 host 科学流程或部署 Run。


2026-11-24，统一节点产物与原生精简注册：新节点注册直接保存研究起点，不再构造旧 Spec／research_intent；Researcher、Analyzer／Engineer 诊断及 Engineering 正式执行均发布到 `notes/nodes/<node>/executions/<id>/`，附件独立放在节点 `attachments/`，产物清单由共享函数生成。定向集成回归 **337 passed、3 skipped**；fresh CPU 生命周期回归 **1 passed**，包含真实可信命令入口、脚本执行、发布、退役、Analysis／Memory 和后继注册。跳过项是环境不可用的实际隔离检查。

CPU 模拟器通过已有 diagnostic_handler 接口注入真实任务 handler 与 CPU executor，确保 Engineer diagnostic 不会意外转入缺少 bubblewrap 的正式 GPU executor；生产执行器不变。Memory 的旧测试使用真实 MemoryGate，并检查独立 task file 作为许可读路径传入。Ruff 与 diff 检查通过。后续模型生产者验证记录见 [精简记录验证](autoresearch-simple-records-validation-20261124.md)。


2026-11-30，ARC 新 Run 准备：seed 清单排除两份 Git 忽略的 `.DS_Store`；准备入口将 workspace AutoResearch 与 grader CORAL／任务包绑定到当前部署源，返回私有 grader Python 的恢复命令；ARC C4 诊断资源指向真实目录。Root／seed／ARC CPU-Gloo／诊断检查 37 项通过。修正旧模拟器对 v3、独立 Spec 和 Analysis evidence 包装的假设后，ARC staged 全流程 CPU 模拟 1 项通过（49.13 秒），走当前 v5 记录和直接 Analysis。该模拟使用脚本化角色，不调用真实模型或 GPU。Ruff、diff 检查通过。

同日完成实际准备（未启动）：`/home/wyr/coral-experiments/arctopk-root-20261130` 使用独立固定部署源 `/home/wyr/coral-deployments/arctopk-20261130`（`faa2209`）。新 Root `f20d4bffbf75c184c70bed9c99f2a773139d429c` 仅登记为 pending，grader invocation 为 0，无 agent 工作目录。私有 grader Python 的 CORAL／AutoResearch／grader 导入全部指向该部署源；新 repo venv 在真实诊断命名空间中加载 PyTorch 2.4.0+cu121 成功。旧 Dense 参考按文件哈希原样复制，并通过正式参考和 monitoring 校验；复用说明保存原测量 A0、合同、代码比较与数据路径检查。相对原测量 A0，唯一 seed Python 差异是 vision 接受 group_topk，Dense none 路径不变；58 个历史数据逻辑路径及大小一致，历史记录没有内容哈希。未启动 Manager、评测 worker、模型或 GPU 作业，模型／并行度／运行范围留待启动前确定。准备说明及结果位于 Run 的 `STARTUP.md`、`startup-readiness.json` 和 `preparation.log`。
