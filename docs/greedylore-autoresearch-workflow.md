# CORAL AutoResearch 工作流与评估协议

更新：2026-11-24，依据当前仓库实现；不表示已部署到活动 Run。本文描述 GreedyLoRE/ARC-TopK 的当前分阶段流程；各 Run 保存的 Contract、配置和代码快照是其权威依据。系统分工见 [架构](greedylore-autoresearch-architecture.md)，逐项命令与请求示例见 [Researcher 命令参考](../tasks/greedylore_autoresearch/references/research_commands.md) 和 [Engineer 命令参考](../tasks/greedylore_autoresearch/references/engineer_commands.md)。

## 1. 选择 Seed 与建立 Root

启动或接续运行时使用 [starting-coral-autoresearch](../.agents/skills/starting-coral-autoresearch/SKILL.md)：先确认启动范围、各角色模型与推理强度、Node 并行度和任务并行度，已明确的选择直接沿用。该操作指南不改变各 Run 保存的 Contract、评测预算或准入条件。

在 CORAL 仓库中准备声明式 v6 Run：

```bash
.venv/bin/python tasks/greedylore_autoresearch/scripts/prepare_seed_run.py \
  --seed arctopk --output /absolute/path/to/new/arc-run

.venv/bin/python tasks/greedylore_autoresearch/scripts/prepare_seed_run.py \
  --seed greedylore --output /absolute/path/to/new/greedy-run
```

准备命令复制共享 seed，选择对应 task 和 v6 Contract，固定来源并创建 `N000` 与其待执行 Attempt；它不启动 worker 或申请 GPU。返回结果提供正式 `coral.cli resume` 命令。`prepare_seed_run.py --resume --output <existing-run>` 核验并复用已保存 Run，不重置 Root、Attempt 或预算，额外的 `--seed` 也不会改变已有 Run 的 Seed。

准备入口将 workspace 的 AutoResearch 包及 grader 的 CORAL／任务包绑定到入口所在源码目录；返回的恢复命令使用该 Run 的私有 grader Python，避免启动 Python 原有 editable 安装指向另一分支。长期 Run 应从固定部署快照准备。seed 来源清单排除 `.DS_Store` 系统元数据，不依赖被 Git 忽略的本地文件。ARC 模板的 C4 诊断目标声明使用实际目录 `/dev/shm/wyr_tmp/c4`，不使用其旧别名软链接；换机器或移动数据时核对实际目标。

正式研究启动前，按启动 skill 的[诊断环境检查](../.agents/skills/starting-coral-autoresearch/SKILL.md#诊断环境检查)验证本 Run 的配置；机器路径保存在 Run 中，已验证配置优先复用并核实。需要补齐时，可用 `--diagnostic-python /absolute/path/to/public/.venv/bin/python`，与准备或 `--resume` 一起使用。该选项在真实 CPU 诊断沙箱中加载 ML 依赖，成功后才保存运行库挂载、诊断 PATH 和 Analyzer 的本地 socket 权限，不接触 Root 评测或预算。它不验证完整托管链路；首次正式启动或环境变化时，通过正常角色入口验证最小诊断的接收、执行与归档，遵循原有诊断预算并保存证据；同环境恢复可核验后复用。Root-only 不因此启动诊断角色。活动 Run 修改环境前先停止；具体隔离边界见[运行时说明](greedylore-runtime-reliability-design-20261029.md)。

两份 v6 Contract 的 Dense reference 命名空间分别位于 `taskdata/arctopk/`、`taskdata/greedylore/`，当前随仓库交付的目录为空。解释正式成绩前需要实际建立同 Contract、同硬件协议的 Dense 参考。Root 从固定候选执行三项质量任务及正式 timing，不进行普通节点的选题、开发或候选选择；Root Analysis 与条件 Engineering 完成后才开放后续研究。

默认 `task.yaml` 同样选择 GreedyLoRE v6。v5 在 v4 固定训练和 timing 上增加 Seed 身份及方法适配；v6 增加固定 Root 通信预算并收紧质量门槛；保存的 v1–v5 Contract 保持原哈希和解释，不自动迁移或重标结果。

## 2. 选题与注册

新 staged Research 和 Engineering 的 `notes/toolkit/README.md` 提供当前 Run 的操作导航，来源是[工具包首页](../tasks/greedylore_autoresearch/toolkit.md)。命令细节、执行边界和评测规则从首页进入相应参考。评测入口聚焦 v7，v6 及更早的规则从开头的历史参考链接进入。启动和部署说明见[任务 README](../tasks/greedylore_autoresearch/README.md)。

宿主分配 Node ID。Researcher 在选题前阅读 `notes/wisdom.md`，自主结合研究方向选择一个合格的代码 Parent，以稀疏化为主要技术偏好，其他技术可辅助。选题可以从已有观察、开放问题、期望性质或机制假设出发，不必引用现成的父问题。近期多个节点沿用同一核心机制时，比较一个能解决同一问题且不依赖该机制的备选方案，在 `rationale` 中简述取舍。若一条路线多次尝试仍未带来实质性能收益或机制认识，应转向其他路线，除非新证据值得再做一次检验。Parent 选择不默认最新节点。方法参考按研究需要查阅，不构成固定研究路线。

Researcher 先通过 `autoresearch node planning acquire --wait` 获得选题锁，阅读登记方法、相关 Analysis、Wisdom 与工程经验，再提交精简注册字段及既有 `planning_token / overlap_review` 控制字段。锁租约默认 1800 秒，可续期或释放；注册原子地释放锁，不持锁等 GPU。宿主保证排他选题，不用字符串相似度代替研究者对方法重叠的判断。

注册字段为 `parent_node`、`problem_ref`、`question`、`rationale`、`approach` 和非空字符串列表 `checks`。理由、方法与检验分别承载选题依据、机制及风险、预测与判别条件，无需重复填写独立 intent。宿主将研究起点与迭代记录统一写入 version-5 `research.json`，新 Research 子节点不再发布独立 `spec.md`（Root bootstrap 保留固定 Spec）；追加设计只写 `approach / checks`。初始定义通过统一读取接口供内部消费者使用，旧 `spec.md` 与 v2/v3/v4 档案保留历史读取能力。注册中断后从宿主私有状态恢复固定起点，公开档案成功发布后清除该临时快照；问题、方法和检验不设任意字符上限，仍检查字段结构、身份、代码及执行预算。

`design`／`decision` 的 CLI 默认输出简短回执，`--full-output` 返回公开阅读视图；回执不代表训练执行。`status` 默认摘要，可用 `--full-output` 查看详细状态；完整私有执行上下文不发给 Agent。Engineer 仍使用原 `research.json` 入口和选定轮次，不增加交接层。一个 Node 使用一个代码 Parent；核心问题／假设改变另建 Node，固定自适应策略的正常动作变化不算修改设计。

## 3. Development experiments

Researcher 自行实现和提交代码，选择能判断实验是否足以回答已登记问题的检查，条件允许时采用正式测量的同一入口。使用托管训练、按需 timing 和诊断检验预测，记录 `continue / revise / stop` 的证据与理由。`decision` 记录判断，`design` 追加设计；二者都不直接训练或改代码。首次获准训练或 timing 固定该轮 SHA，修改候选需追加设计并从头训练；同 SHA 精确续跑仍属原轨迹。

| 项目 | 当前默认边界 |
| --- | --- |
| 开发轨迹与设计 | 通常不超过两条，最多三条轨迹及三份追加式设计；仅 timing 即淘汰也占设计额度 |
| 第三条轨迹 | 需要有证据支持的修复，或会影响方法选择的关键未知，训练前记录理由 |
| 可选开发 timing | 每 Node 5 次 completed／15 次总执行，跨轮次与恢复累计 |
| 托管诊断 | 10 次成功／20 次总执行，每次至多 600 秒；失败和修正重试保留记录 |
| Checkpoint | 默认每 1000 optimizer updates 保存，并在请求暂停及训练结束时补存；间隔仅由宿主配置 |

训练失败、主动停止和有意重跑消耗轨迹；pending 预留额度。基础设施恢复由宿主分类并按保存协议处理，不能靠换请求或恢复会话重置预算。开发 timing 默认复用同 SHA、同上下文最新完成记录；主动复测需理由，保留全部结果，不能只选最快值。

判断同时考虑实现是否生效、机制预测及竞争解释、质量与完整周期成本。机制解释成立不增加晋级门槛；解释被推翻但候选有效时保留实用价值，并明确认识的修正。暂停后的诊断服务于当前开发决策，不等待 Analyzer 逐轮反馈。

可恢复 checkpoint 保存模型、optimizer/scheduler、方法状态、各 rank RNG、步数与数据流等必要信息。精确续跑要求相同 SHA、兼容配置/world size/bucket 身份及支持的数据流回放；不承诺任意随机预处理或机器重启后的 tmpfs 恢复。具体恢复检查见运行时文档和命令参考。

## 4. 冻结与 Final evaluation

开发结束后，`research finish` 选择一条**已经完整完成且通过开发有效性、质量及资源检查**的轨迹，或明确没有合格候选。开发 timing 为可选，不是提名的前置条件。宿主先冻结选中轮次、SHA、设计、压缩策略和 workload 映射，再依次执行：

1. 全新的强制最终 timing；不复用开发 timing，也不占开发 timing 额度。
2. 固定语言迁移任务。
3. ResNet18/CIFAR100 最终视觉评估。

最终反馈不允许重开开发、调参或换候选。无合格候选时明确跳过最终组件，失败与未知仍进入 Analysis。每个最终组件默认最多两次基础设施重试，已完成组件仅为恢复当前冻结评估而复用；vision 重试从头训练，不声称精确续跑。所有组件终态或明确跳过后，宿主释放 Research 四卡 reservation，退休 Researcher，启动独立 Research Analysis 和质量达标时的 Engineering。

## 5. 当前固定评估任务

以下适用于当前 v6 模板，完整字段以 [v6 评估参考](../tasks/greedylore_autoresearch/references/evaluation_tasks_legacy.md)及对应 [GreedyLoRE](../tasks/greedylore_autoresearch/taskdata/greedylore/eval_contract.yaml)／[ARC-TopK](../tasks/greedylore_autoresearch/taskdata/arctopk/eval_contract.yaml) Contract 为准。

| 阶段 | 固定任务 | 质量／有效性依据 |
| --- | --- | --- |
| 开发 | Llama130M + Muon，BF16，4000 updates；保留 20000 步 schedule | 完成时 validation loss ≤ 同 Contract Dense 的 1.04 倍 |
| 最终语言迁移 | Llama60M + AdamW，BF16，5000 updates；保留 8393 步 schedule | 同上，不使用训练 loss、历史最佳 loss 或 PPL 替代 |
| 最终视觉 | ResNet18/CIFAR100 + Muon，FP32，40 epochs／14080 updates | 最终 epoch 的 validation accuracy 相对 Dense 默认最多下降 0.75 个百分点 |
| timing | Llama350M + AdamW，BF16/FP32，4 GPU，每卡 batch 1 | 两轮反向顺序重复；完整周期、事件与硬件可比性检查 |

CIFAR100 从官方训练集固定按类留出 5000 张作 validation，其余 45000 张训练；日常搜索不加载官方 test。搜索后由操作方冻结少量候选再做官方 test 确认，当前没有自动 campaign-test 阶段。最终评估用于考察开发所选方法的迁移与稳健性；被后续节点反复使用后，不再是整场研究独立的 held-out 证据。

候选通过提交的 `method_policy.py` 定义压缩设置及每任务映射，不能改固定数据、训练预算、优化器、精度或评估设置。GreedyLoRE 的 rank、prefix 和 refresh 默认值属于方法设置；ARC 初始为 `group_topk`、`r=4`、保留比例 0.2、EF14。两者共享 hook 构造入口，Dense 关闭压缩；这些 Root 设置不代表已证明最优。

视觉入口的 CLI 与应用候选策略后的 `main()` 校验共用 `VISION_COMPRESSORS`，允许 Dense、GreedyLoRE 和 ARC，避免参数解析已接受的方法在训练前被另一份过期列表拒绝。修改 seed 只影响使用新代码建立的候选；已有 Run 的冻结代码及失败记录保持原样。

语言、视觉与 timing 的宿主命令在 `torchrun` 启动参数和训练脚本之间使用 `--`，确保 ARC 的 `--r` 等方法参数传给训练脚本，不被 launcher 的参数缩写规则误解析。分隔符不改变保存的 Contract、训练设置或指标解释。

timing 默认 warmup 101 步、测量 400 步，最多 800 步，需按声明周期对齐，并保留各 rank 的实际事件。固定周期包含相互作用的维护动作；无固定周期时声明 `period_steps: null`。ARC 每压缩步采用新随机投影，使用 null，不伪造 refresh 事件。窗口外稀有动作的长期成本不由一次测量证明。正式速度使用匹配 Dense 的 BF16/FP32 几何平均 speedup；有效的速度退步仍是结果，不增加 speedup 大小晋级门槛。

测时可比性检查测量窗口、GPU 数量和型号、NCCL 设置，以及单次运行内 GPU UUID 的唯一性。满足这些条件即允许跨拓扑和 NUMA 分布比较，各运行的拓扑与 NUMA 信息保留在硬件证据中。

v6 每个 workload 的通信量最多为同 Contract Root 的 1.05 倍，不随 Parent 改变。宿主按标准 NCCL GPU collective 的操作、dtype／count 和 communicator 大小计算 collective-ring 模型字节，不宣称测量 NIC 流量。完整训练的 dense prefix、标量同步、refresh／basis 更新和自适应动作均计入；timing 按对应 Root cell 和完整窗口比较。超预算实验可用于诊断，但不能成为合格候选；缺失、不兼容或不完整计量不能证明合规。新 Contract 需要重新建立匹配 Dense／Root 证据，不能改写旧哈希复用。详见 [v6 通信预算](../tasks/greedylore_autoresearch/references/evaluation_tasks_legacy.md#root-communication-budget-v6)。

v3–v6 的辅助 utility 为 `U = S × exp(-mean(Lcandidate − LRoot))`，两项语言 loss 差等权、有符号，`S` 为相对阶段匹配 Root 的测时 speedup。Vision 单独设门槛。缺失或不兼容的证据返回 null 并说明原因。历史 v1/v2 的旧 U 语义保持不变。

### 选择 v7 固定 Root 目标

可选 v7 使用 `root-loss-bytes-timing-v1`。U 结合两项语言任务的最终 validation loss、各自首次在固定验证点达到共同 loss 目标之前的累计通信，以及固定 BF16/FP32 timing cells 的可比步时。每项语言任务以同 Contract Dense 最终 loss 的 `1.04` 倍作为最终质量上限，以对应 Root 的 `1.05` 倍作为达标通信上限。CIFAR100 仍对照 Dense，准确率最多下降 `0.75` 个百分点。质量、达标通信和可比证据齐全时才产生正式 U；U 大小不另设晋级门槛。详见[评估参考](../tasks/greedylore_autoresearch/references/evaluation_tasks.md#fixed-root-utility-opt-in-v7)。

为新 Run 复制并配置 [v7 Contract 模板](../tasks/greedylore_autoresearch/taskdata/eval_contract_v7.yaml)。在准备前为两项语言任务填写冻结的 loss 目标，通过任务配置的 `grader.private` 提供该 Contract（文件名 `eval_contract.yaml`）及相应 Dense 参考，并在同一 Contract 下建立 Root 证据。模板的验证间隔为 500 更新，首步和训练末步也验证。Root 须在开始压缩后首次达标，候选按任一计划验证点的首次达标计。旧 Root 的评估频率无法校准这套中间验证目标。额外验证的运行开销应和通信计量开销分别衡量。

## 6. Analysis、Engineering 与节点完成

独立 Analyzer 根据冻结的研究身份读取最终结果与固定代码；新 v5 按需浏览允许访问的公开记录，旧协议保留封存证据输入，区分机制与实用结论、反例、未知和后续问题。可以按需进行有界受控诊断，不重开当前节点，也不规定下一代算法。没有新增 finding 是有效结果。新 v5 发布单一 `analysis.json`，不额外派生交接文档或设置 finding／后续问题数量配额；后续选题直接读取其中的问题。修订及历史格式规则见[产物文档](greedylore-autoresearch-artifacts.md)。

Engineer 从宿主绑定的选中 Research SHA 开始，不等 Research Analysis 才工作。正式运行上限为 **4 次成功／10 次总运行**；有效计分的退步算成功，失败及获准重试算总执行，pending 预留额度。达到上限只停止评测，仍需作者提交涵盖所有候选、语义检查、归因及停止原因的最终 Analysis。质量沿用固定 Research anchor，标为 `inherited (provisional)`。

`autoresearch engineering finish --analysis-file /absolute/scratch/final.json --wait` 等待宿主校验、发布和退休。不带 `--wait` 时接受请求不表示发布完成；恢复复用相同内容。没有独立 Engineering Analyzer。

Research Analysis 已发布且 Engineering 完成或因质量失败／终态不可用明确跳过后，Node 才完成并可作 Parent。宿主随后异步更新 Summary/Wisdom，普通节点在执行与诊断排空后清理大产物，保留代码、记录和可引用的小型证据。Root baseline checkpoint 保留。

## 7. 历史兼容与验证范围

Contract 版本、研究档案版本和工作流状态版本是不同概念。旧 Contract 可读取不代表当前工作区具备运行每个旧协议的所有资产。使用旧协议时由保存的任务配置提供匹配的角色文件，离线测试显式载入历史角色快照。工作流状态 v1 不自动迁移为 v2，恢复需使用匹配的运行时和保存配置。不得通过替换哈希、改门槛或改默认 Seed 重解释历史结果。旧 assignment 和冻结 Spec 中的研究类别元数据保持原样，当前运行时忽略这些元数据及旧概率配置，新指令、Spec 和导航不再生成研究类别；恢复不重写冻结 Spec。本次源代码更新不部署活动 Run。

CPU/Gloo、脚本化工作流与隔离行为检查分别验证其覆盖的执行边界；通过这些检查不证明真实 GPU 质量、性能或算法创新。历史证据与限制集中在 [验证索引](greedylore-runtime-reliability-validation-20261029.md)。

### 已有 v5 Run 的前瞻质量策略

宿主可在 `private/prospective_policy.json` 固定既有 Node 集合，并仅对之后的新 Node 应用语言 loss 比值 ≤ 1.04、视觉准确率下降 ≤ 0.75 个百分点。原始 v5 合约文件和 hash、Dense 参照、旧 Node 的证据与门槛保持原义；新结果携带独立 `policy_hash` 与 `base_contract_hash`。该质量策略不启用通信计量、通信门槛或 Root 重跑。reconcile 发布 `notes/toolkit/evaluation_policy.json`，角色先按该 Run 的策略判断适用范围，再阅读通用 v6 文档。部署代码本身不安装策略或迁移运行中的任务。
