# GreedyLoRE v5 完整研究 trace：N000–N033

**阅读导航**

- [研究分支树](#research-tree)：先看各条方法路线如何分叉与继承。
- [公共实验设置](#experiment-settings)与[算法符号](#shared-notation)：数据、模型、训练与评估方案，以及后文共用的数学定义。
- [角色任务与 prompt 原文](#shared-prompts)：Researcher、Analyzer、Engineer 等角色收到的要求。
- [逐节点研究过程](#node-traces)：N000–N033 的问题、方法、实验、独立诊断与工程取舍；具体节点可从树后的索引跳转。
- [附录：通向 N033 的关键研究记录原文](#appendix-n033-path)：沿 N000 → N016 → N019 → N021 → N024 → N033，摘录研究记录与交接记录中的推理和判断。

本文按运行中登记的父子关系覆盖 N000 至 N033。树中连线表示算法从哪个节点继承，正文按编号排列；引用其他分支的结果不等于继承该分支。每个节点都完整说明 Researcher 的问题、方法与实验，Analyzer 的独立诊断，以及 Engineer 的实现优化。没有开展的角色工作会直接注明。

<a id="research-tree"></a>

以下树形图依据[原运行的节点关系记录](raw-all-nodes/notes/tree.md.txt)，只展示本次范围内的节点：

```text
N000 给定基线：低秩压缩的质量与成本
├── N001 延长基底使用时间，摊薄刷新成本
├── N002 先做小型随机投影，再给基底方向评分
├── N003 用较窄的候选方向集合替代完整基底
│   └── N005 在刷新时释放累积残差
│       └── N007 分开控制刷新时的残差传输与基底目标
├── N004 用当前输入逐步更新投影方向
│   ├── N006 隔一步重新构造投影方向
│   │   └── N009 把左右投影分配到相邻步骤
│   │       ├── N010 把低秩压缩扩展到语言模型输出层
│   │       ├── N012 偶尔补做一次完整投影，尝试恢复较低秩的质量
│   │       │   └── N013 让新因子先被使用，再被覆盖
│   │       └── N015 对大块未压缩层量化，主体保留低秩投影
│   │           └── N017 将方形主体矩阵改为全坐标量化
│   │               └── N020 周期性传出低秩投影遗漏的残差
│   └── N008 减少残差对方向构造的直接影响
├── N011 以全坐标四位量化替代低秩表示
├── N014 按固定轮次覆盖全部坐标
├── N016 直接选择重要坐标
│   └── N019 位置选择不变，压低数值精度
│       ├── N021 合并选择名额，让重要坐标竞争
│       │   └── N024 用组合编码扩大选择范围
│       │       ├── N025 用空余标志位为小分组选择更细刻度
│       │       │   └── N028 在含零与不含零的量化格点之间选择
│       │       │       └── N029 固定编码后重新拟合缩放值
│       │       ├── N027 在坐标与 Hadamard 表示之间选择
│       │       ├── N030 在连续分组与交错分组之间选择
│       │       ├── N031 用最后的支持位扩大到三十二选八
│       │       ├── N032 用一个常量分量补充稀疏坐标
│       │       └── N033 在相同字节数下交换密度与精度
│       ├── N022 用共享历史预测补充稀疏消息
│       └── N023 在四坐标内选择坐标或 Hadamard 原子
├── N018 用轮换领头设备选择共同支持集
└── N026 把用于选块的随机摘要也用于重建
```

**节点索引：** [N000](#n000) · [N001](#n001) · [N002](#n002) · [N003](#n003) · [N004](#n004) · [N005](#n005) · [N006](#n006) · [N007](#n007) · [N008](#n008) · [N009](#n009) · [N010](#n010) · [N011](#n011) · [N012](#n012) · [N013](#n013) · [N014](#n014) · [N015](#n015) · [N016](#n016) · [N017](#n017) · [N018](#n018) · [N019](#n019) · [N020](#n020) · [N021](#n021) · [N022](#n022) · [N023](#n023) · [N024](#n024) · [N025](#n025) · [N026](#n026) · [N027](#n027) · [N028](#n028) · [N029](#n029) · [N030](#n030) · [N031](#n031) · [N032](#n032) · [N033](#n033)

<a id="experiment-settings"></a>

## 公共实验设置

### 数据、网络与固定训练方案

这些实验搜索的是 **DDP 梯度通信算法**，训练损失与优化器方案保持固定。语言模型从随机初始化开始训练，使用因果语言建模损失；没有加载预训练 Llama 权重。数据来自本地英文 C4 的 `train` / `validation` 划分，tokenizer 为本地 `t5-base`。这里指运行配置绑定的本地分片流，按步数预算停止，不表示遍历完整 C4。训练与验证数据流均以种子 42 打乱，再按设备划分；模型与训练随机种子为 1243。这两个种子承担不同作用。文本截断或补齐到 256 tokens，padding 标签不参与交叉熵。

| 设置 | 开发质量实验 | 冻结后的语言迁移 | 冻结后的图像评估 |
| --- | --- | --- | --- |
| 数据 | 英文 C4 | 英文 C4 | CIFAR100 |
| 模型 | Llama130M | Llama60M | CIFAR 版 ResNet18 |
| 优化器 | Muon，非矩阵等参数用 AdamW 分组 | AdamW | Muon，非矩阵等参数用 AdamW 分组 |
| 训练精度 | BF16 | BF16 | FP32；Muon 正交化内部用 BF16 |
| 每设备 / 全局 batch | 128 / 512 | 128 / 512 | 32 / 128 |
| GPU / 梯度累积 | 4 / 1 | 4 / 1 | 4 / 每 batch 更新 |
| 实际训练预算 | 4000 updates | 5000 updates | 40 epochs，14080 updates |
| 学习率计划的总长度 | 20000 updates | 8393 updates | 40 epochs |
| 学习率 warmup | 2000 updates | 1000 updates | 无 |
| 学习率 | 矩阵 0.01；AdamW 分组 0.001 | 0.0025 | 矩阵 0.02；AdamW 分组 0.0005 |
| 后续调度 | cosine，最低比例 0.1 | cosine，最低比例 0.1 | 按 epoch cosine 衰减到零 |
| Weight decay | 0 | 0 | 0.0005 |
| 其他 | 梯度范数裁剪阈值 1.0；activation checkpointing | 梯度范数裁剪阈值 1.0；activation checkpointing | 随机裁剪和翻转；固定验证划分 |

**实际停止步数不改变学习率计划。** 例如开发在 4000 步结束时，执行的是 20000 步计划的前 4000 步，并非把完整 cosine 压缩到 4000 步。压缩前的完整通信步数属于算法设置，也与学习率 warmup 不同：许多候选前 1000 步不压缩，此时 130M 的学习率仍处于 warmup。

AdamW 使用 β₁=0.9、β₂=0.999、ε=10⁻⁸。Muon 使用动量 0.95、Nesterov、`spectral_norm` 学习率调整与 ε=10⁻⁸；非矩阵、嵌入/输出等参数的优化器分组由固定实现决定。通信压缩发生在 DDP 梯度上，先恢复聚合梯度，再进入原有裁剪、动量和优化器更新；Muon 自身的通信仍计入训练成本。所有候选不能通过修改这些训练设置换取成绩。

语言网络均为本地 `LlamaForCausalLM` 实现。下表给出模型配置，而不是从“60M/130M/350M”名称反推结构：

| 网络 | Transformer 层数 | 隐藏宽度 | FFN 中间宽度 | 注意力头数 | 词表大小 | 用途 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Llama60M | 56 | 256 | 688 | 8 | 32000 | AdamW 迁移质量 |
| Llama130M | 12 | 768 | 2048 | 12 | 32000 | Muon 开发质量 |
| Llama350M | 24 | 1024 | 2736 | 16 | 32000 | 独立效率测量 |

它们使用 SiLU 和 RMSNorm（ε=10⁻⁶）；配置中的序列上限为 1024，而本实验实际输入长度固定为 256。特别是 60M 配置为 56 层、宽度 256，不是一个按层数缩小的 130M 模型。

图像网络使用 3×3、步长 1 的首层卷积，没有 ImageNet 版的首层 7×7 卷积和 max pooling。四个阶段的通道数为 64/128/256/512，各有两个 BasicBlock；后面为平均池化与 100 类线性分类器，实际记录参数量为 11,220,132。官方训练集按类别、种子 1243 各留出 50 张，共 5000 张作为固定验证集，余下 45000 张训练。训练增强为 32×32 随机裁剪（padding=4）和水平翻转；验证只做张量转换与归一化。代码使用的归一化均值为 (0.4914, 0.4822, 0.4465)，标准差为 (0.2023, 0.1994, 0.2010)。本文的图像成绩是第 40 个 epoch 的验证准确率，不是最佳 epoch，也不是官方测试集准确率。

设置来源：[固定评估约定](raw-detail/current/taskdata/eval_contract.yaml)、[任务说明](raw-detail/current/references/evaluation_tasks.md.txt)、[实际保存的训练配置](raw-detail/effective-training-configs.json)、[语言训练实现](raw-detail/fixed-training-code/c4/run_llama_pretraining.py)、[图像训练实现](raw-detail/fixed-training-code/pytorch-cifar/train_ddp.py)、[ResNet 实现](raw-detail/fixed-training-code/pytorch-cifar/models/resnet.py)。结构配置：[60M](raw-detail/fixed-training-code/c4/configs/llama_60m_table_iv.json)、[130M](raw-detail/fixed-training-code/c4/configs/llama_130m.json)、[350M](raw-detail/fixed-training-code/c4/configs/llama_350m.json)。

### 损失、质量要求与完整步骤计时

语言模型对非 padding 的下一个 token 计算交叉熵。用 m 表示有效目标掩码，报告的 token 加权损失为

$$
L_{\mathrm{LM}}=-\frac{\sum_{b,t}m_{b,t}\log p_\theta(x_{b,t+1}\mid x_{b,\le t})}{\sum_{b,t}m_{b,t}}.
$$

验证从固定 C4 validation 数据流累计约 1000 万有效目标 token，按 batch 边界停止，因此实际数量可略多于 1000 万；各设备归约损失分子与有效 token 数。图像训练使用分类交叉熵，评价指标为固定验证集 top-1 accuracy。通过要求分别为

$$
\frac{L_{130}}{L_{130}^{\mathrm{dense}}}\le1.05,\qquad
\frac{L_{60}}{L_{60}^{\mathrm{dense}}}\le1.05,\qquad
A_{\mathrm{vision}}\ge A_{\mathrm{vision}}^{\mathrm{dense}}-1.0\text{ pp}.
$$

本次相同设置下的未压缩语言参考损失约为 3.496720、3.585672，图像验证准确率为 74.72%。开发通过仅表示可以选定候选，后续语言和图像结果仍可能失败。

效率测试单独使用 Llama350M/AdamW、四张 RTX 4090、每设备 batch=1、序列长 256，分别测 BF16 与 FP32。它同样读取 C4 batch 并执行真实训练步骤，不是只计时通信 kernel。标准方案先 warmup 101 次，再测连续 400 次；周期算法需覆盖完整周期，N001 最初的 800 步试验与固定参考不匹配，已在该节单独说明。每个精度测两遍，顺序交叉为 BF16→FP32、FP32→BF16。

一个重复的步骤时间取各设备连续窗口耗时的最大值再除以步数，包含取数据、传到 GPU、前向、反向、DDP hook、裁剪、优化器、调度器和清梯度。采用异步 DDP、共享内存通信配置，DDP bucket 上限为 1024 MB；没有为每次通信强制全设备串行等待。两次重复的算术平均记为 T，则综合速度指标为

$$
S=\sqrt{\frac{T_{\mathrm{dense,BF16}}}{T_{\mathrm{candidate,BF16}}}
\frac{T_{\mathrm{dense,FP32}}}{T_{\mathrm{candidate,FP32}}}}.
$$

S>1 表示在这个计时任务上总体更快，不等同于图像训练更快或更快达到同等损失。设备组与 NUMA 布局可能随空闲资源变化，正文在重要的工程比较处保留这一影响。数据处理与计时范围可查[固定计时代码](raw-detail/fixed-training-code/c4/table_v_timing.py)。

### 研究工作流与每个节点的输入

CORAL 在本次运行中用一棵算法树组织研究。树上的每个节点代表一项研究，通常从某个已有节点的代码开始，修改并检验一种梯度通信方法。负责开发的 Researcher 先选择继承哪个节点，再阅读已有结果、登记研究问题和初始方案，随后实现并测试。任务分为两种模式：REFINE 侧重改进或检验已有方法，EXPLORE 侧重尝试不同的方法路线。一个节点可以尝试多个设计，但主要问题与核心假设保持一致；改变核心假设则创建新节点。

开发时，Researcher 自己安排训练、暂停状态上的诊断和可选计时，并记录继续、修改或停止的判断。通常最多两条开发训练轨迹，特殊情况可到三条；修改方案后重新从头训练，不能把父节点 checkpoint 接着训练当成该新方法的完整质量结果。选定后固定算法与各任务的压缩参数，另做新的标准计时、语言迁移和图像评估，不能依据这些反馈回头调本节点。

Analyzer 在不继承 Researcher 对话的独立会话中读取冻结记录、代码与当时可见的历史文本，必要时做受控诊断。Engineer 保持算法语义，检查并优化实际实现；它不必等待 Analyzer 完成分析，因此本文按角色分栏，不代表各角色必须按这个顺序执行。Memory 将已发布结果整理为可供后续节点读取的研究/工程摘要与知识；它不生成新的实验证据。

运行记录中的角色模型为 `gpt-6.1-sol`。保存的配置使用 Researcher/Analyzer high、Engineer/Memory medium 推理设置；配置曾更新，角色模型与预算应理解为有记录的运行设置，不是算法参数。运行后续配置允许最多两个活跃节点，中途也调整过并发数量，因此编号顺序也不意味着每个节点开始时前面所有节点都已完成。每节的动机依据它当时登记的问题与设计，后续分析不倒写成原始动机。

[运行配置记录](raw-detail/history/run_contract.json)和[角色配置](raw-detail/current/agent-configuration.yaml)保存角色与更新信息；各节还给出该节点实际启动请求和 Researcher 登记的问题原句。**启动 prompt 是外部给角色的任务指令；登记问题是 Researcher 读完已有证据后写出的研究输出，两者分开标注。**

<a id="shared-notation"></a>

## 共用符号与算法操作

### 梯度、解码与误差反馈

在步骤 t，设备 i 新计算出的梯度记为 Gᵢ,ₜ，以前压缩时未能传出的信息记为 Eᵢ,ₜ，后者称为残差。本实验共有 W=4 个设备。算法把新梯度与残差相加，得到本步要压缩的输入 Hᵢ,ₜ；这种把未传出信息留到以后处理的方式称为 error feedback（误差反馈，EF）。以下省略 t 时均指同一步；\(\langle X_i\rangle=W^{-1}\sum_iX_i\) 表示对设备求平均。

低秩方法把梯度当作矩阵处理；卷积梯度先整理成“输出通道数×其余维度”的矩阵。坐标方法则把 DDP（DistributedDataParallel）为通信而归集的一批梯度数据称为一个 bucket，并将其排成一维数组。其中每个数值称为一个坐标。下式中的 Encode 和 D 分别表示编码与解码，二者合称 codec；native 表示原梯度的数据类型。

$$
H_i=G_i+E_i,\qquad Z_i=D(\mathrm{Encode}(H_i)),\qquad
\widehat G=\operatorname{cast}_{\mathrm{native}}\!\left(\langle Z_i\rangle\right),\qquad
E_i^+=H_i-Z_i.
$$

设备 i 把自己实际发出的压缩消息解码后，得到的梯度近似值记为 Zᵢ。它只对应这个设备，尚未与其他设备的结果求平均。Hᵢ 中没有被这条消息表达出的部分，保存为下一步残差 Eᵢ⁺。如果暂不考虑浮点舍入，则有

$$
\langle Z_i\rangle-\langle G_i\rangle=\langle E_i\rangle-\langle E_i^+\rangle.
$$

也就是说，本步平均消息与平均新梯度之间的差异，等于平均旧残差减去平均新残差。这只描述梯度和残差的关系，不能据此认定优化器会产生相同的参数更新：重建后的梯度还要经过裁剪、动量，以及 AdamW 归一化或 Muon 正交化。低秩早期分支的残差和矩阵运算常用原梯度精度；后来的坐标 codec 使用 FP32 残差。以下数学式省略一般乘加的舍入；涉及自适应选择时，比较对象仍是实际 FP32 解码残差，并按登记的顺序用 FP64 累加平方。精确逐位实现可查每节原始设计。

下文的“能量”指数值的平方和；SSE（sum of squared errors）指重建值与输入之差的平方和。“局部误差”先在各设备上分别计算，再相加；“聚合误差”先对设备输入和重建值分别求平均，再计算误差。两者可能不同，因为各设备的误差在求平均时可能相互抵消。参数更新差异则比较两种方案实际改变了多少模型参数。具体定义为：

$$
\epsilon_{\mathrm{local}}=\frac{\sum_i\|H_i-Z_i\|_F^2}{\sum_i\|H_i\|_F^2},\qquad
\epsilon_{\mathrm{aggregate}}=\frac{\|\langle H_i\rangle-\langle Z_i\rangle\|_F^2}{\|\langle H_i\rangle\|_F^2},
$$
$$
\mathrm{gain}(a\!:\!b)=1-\frac{\mathrm{SSE}_a}{\mathrm{SSE}_b},\qquad
\delta_\theta=\frac{\|\Delta\theta_a-\Delta\theta_b\|_2}{\|\Delta\theta_b\|_2}.
$$

具体诊断可能按矩阵、bucket 或全模型统计，正文保留它实际采用的范围。参数更新不同，并不能直接说明哪种方案的任务损失更低。

下文还使用两类局部诊断。“重建比较”固定输入 H，只替换压缩方式；“单步更新比较”从相同模型、优化器和压缩器状态出发，让不同方案各执行一次更新，再在指定样本上测量损失。这些诊断所用的输入或样本称为 probe（探针）。文中的“即时损失”指这一次更新后的测量，不代表完整训练结果。若要比较两种方法长期的学习效果，还需让它们分别继续训练，各自积累残差和优化器状态。

### 低秩投影与交替更新

P 和 Q 分别保存矩阵左侧、右侧用于低秩近似的一组方向；所有设备使用相同的 P、Q，因此称为共享方向。orth(X) 表示对 X 做 QR 分解，得到列向量彼此正交的一组方向。沿用上一步因子来初始化本步方向，称为 warm start；重新随机初始化则称为 cold start。下面定义三种投影操作，后续节点用它们说明每一步执行哪种操作，以及操作的先后顺序：

$$
\mathcal L(Q):\quad Q\leftarrow\mathrm{orth}(Q),\quad A_i=H_iQ,\quad
Z_i=A_iQ^\top,\quad \widehat G=\langle A_i\rangle Q^\top,\quad P_{\mathrm{seed}}^+=\langle A_i\rangle;
$$
$$
\mathcal R(P):\quad P\leftarrow\mathrm{orth}(P),\quad B_i=H_i^\top P,\quad
Z_i=PB_i^\top,\quad\widehat G=P\langle B_i\rangle^\top,\quad Q_{\mathrm{seed}}^+=\langle B_i\rangle;
$$
$$
\mathcal C_L(Q):\quad P=\mathrm{orth}(\langle H_i\,\mathrm{orth}(Q)\rangle),\quad
B_i=H_i^\top P,\quad Z_i=PB_i^\top,\quad\widehat G=P\langle B_i\rangle^\top.
$$

右校正 \(\mathcal C_R(P)\) 与左校正 \(\mathcal C_L\) 做法对称，交换矩阵左右两侧的作用：先利用当前输入 H 更新共享右方向，再计算左侧系数。普通 \(\mathcal L/\mathcal R\) 各需对一组因子进行一次跨设备求和或平均；校正步骤需要先后进行两次这样的通信。这里把跨设备合并数值称为“归约”。各操作都用本设备的 Zᵢ 更新残差，并保存本轮得到的共享因子。全文中的“左/右步骤”均按上述定义使用。

### 坐标选择、量化与 guard

对一段输入向量 h，把每连续 m 个坐标分为一组，从中选出绝对值最大的 k 个；绝对值相同时，优先选择位置编号较小的坐标。所有选中位置组成的集合称为 support（支持集），记为 \(S_{k:m}(h)\)。\(P_S h\) 表示保留这些位置上的数值，将其余位置置零。

四位对称量化使用 scale（缩放因子）s，把浮点数转换成 −7 至 7 的整数，再乘以 s 恢复近似值。后文的“基础尺度”指各个候选缩放值共同依据的 scale。量化公式为

$$
s(h)=\frac{\max_j|h_j|}{7},\quad q_j=\operatorname{clip}_{[-7,7]}(\operatorname{rne}(h_j/s)),\quad Q_s(h)_j=\operatorname{FP32}(s q_j).
$$

rne 表示 round-to-nearest-even：舍入到最近整数，恰好居中时选偶数。全零块编码为零；非零输入若算出的 scale 过小，则按实现规则使用最小正 FP32 值。

消息既要携带选中值的整数编码，也要携带位置、scale 和模式标记，计算传输量时应把这些全部计入。以 N024 为例，每 128 个输入坐标分成八组，每组从 16 个位置中选 4 个：

$$
8\lceil\log_2\tbinom{16}{4}\rceil=88\text{ bits},\qquad
88+8_{\mathrm{padding}}+32\times4+32_{\mathrm{scale}}=256\text{ bits}=32\text{ bytes}.
$$

当一种输入有两套编码方案可选时，先分别解码，再比较它们与原输入的误差。本文称这个择优规则为 guard：只有新方案的实际误差严格更小时才采用它，否则保留原方案。记 \(D_h(z)\) 为按该节点规定顺序累加的实际解码残差平方和，则

$$
\mathrm{Guard}_h(z_0,z_1)=
\begin{cases}z_1,&D_h(z_1)<D_h(z_0),\\z_0,&\text{否则}.
\end{cases}
$$

guard 保证的是这次比较所用的误差评分不会变差，不能直接推广到其他指标。例如，各设备分别减少误差后，求平均时原有的误差抵消可能被打破；消息末尾为凑足长度而补入的坐标，也可能使整个包的评分与模型真实坐标上的误差不同。此外，重建误差减少本身不保证训练损失下降。每节会说明 guard 比较的是一个子组，还是整个 128 坐标消息包。

通信操作也需要区分：AllReduce 把各设备在对应位置上的数值求和并让所有设备得到结果；AllGather 则让所有设备收到每个设备各自的消息，再分别解码。各设备若使用不同位置或不同 scale，通常不能直接对整数编码求和。因此，“消息包更小”并不自动意味着实际通信或完整训练步骤按同比例加快。


<a id="shared-prompts"></a>

## 共用 prompt 原文与版本

以下是运行文件中的英文指令原文，供读者理解研究自主权、可见证据和角色分工；它们是本实验的历史材料。为了便于阅读，完整文本折叠展示。每个节点只补充其启动请求链接及登记问题，不重复粘贴共用指令。

### Prompt 的组成与变化

一次任务由启动请求、角色指令、共用研究目标、工作流约束和当时可用记录共同组成。Analyzer 还会得到候选清单、冻结代码与证据目录、历史文本快照及诊断权限；它并非只收到下面的一段通用文字。源码中的[组装逻辑](raw-detail/current/autoresearch/src/autoresearch/analysis.py)可用于核对这些层次。

| 材料 | 在运行中的作用 | 这里如何保存 |
| --- | --- | --- |
| 启动请求 | 指定节点、角色和续接入口 | 各节点链接日志中实际记录的 prompt 事件 |
| Researcher / Engineer 指令 | 任务目标、输入、工作权限与交付 | 下方完整原文，并保留更新前版本 |
| Analyzer 指令 | 独立评价与受控机制诊断 | 下方完整模板；节点上下文仍以各自冻结记录为准 |
| Shared Research Goal | 跨角色的研究目标 | 下方原文；这是运行中加入和修订的内容 |
| Memory 指令 | 汇总跨节点知识供后续研究读取 | 下方完整原文，帮助解释节点如何使用先前发现 |
| 共同工作流规则 | 预算、执行边界、记录和冻结条件 | [共同规则](raw-detail/current/roles/workflow_rules.md.txt)、[Researcher 执行条件](raw-detail/current/roles/workflow_research.md.txt) |

运行中存在 prompt 版本变化。2026-10-28 17:57（北京时间）同步了角色与分析指令重写；2026-10-29 10:59 又更新 Researcher 指令。Shared Research Goal 的[代码历史](raw-detail/history/shared-goal-history.txt)记录了 10 月 28 日的集成与后续学术新颖性目标修订。下方展示保存的后期版本，不能据此认定早期节点从第一次对话起就接收了所有相同文字。同步记录还明确说明，文件更新不等于已运行会话立即重读文件。

可比较：[10 月 28 日更新前 Researcher](raw-detail/before-20261028/roles/researcher.md.txt)、[Engineer](raw-detail/before-20261028/roles/engineer.md.txt)、[Analyzer](raw-detail/before-20261028/prompts/research_analysis.md.txt)、[10 月 29 日更新前 Researcher](raw-detail/before-20261029/roles/researcher.md.txt)、[第一次同步记录](raw-detail/history/prompt_rewrite_sync_20261028.json)、[第二次同步记录](raw-detail/history/researcher_prompt_sync_20261029.json)。完整启动消息来自日志；下面的角色原文来自保存的角色文件，不把两者冒充为完整逐 token 会话重放。

### Shared Research Goal：共同研究目标

<details>
<summary>展开完整英文 prompt 原文</summary>

来源：[运行文件副本](raw-detail/current/prompts/shared_research_goal.md.txt)。

````text
# Shared Research Goal

**Shared purpose.** Advance communication-efficient distributed training through academically novel methods and scientific understanding that improve practical quality–cost tradeoffs under the fixed evaluation contract. Seek substantive conceptual or algorithmic contributions relative to relevant prior work, supported by rigorous analysis and experiments.

Treat work across Nodes as a cumulative investigation: use prior evidence, unresolved questions, engineering experience and literature to motivate hypotheses; let new results refine the assumptions and choices available to later research. Researcher develops and tests methods, Analyzer independently assesses explanations and outcomes, Engineer improves implementation while preserving algorithm semantics, and Memory consolidates reusable knowledge and research progress. Reliable gains, informative failures, counterexamples and revised explanations can all advance this goal.
````

</details>

### Researcher：开发期研究者

<details>
<summary>展开完整英文 prompt 原文</summary>

来源：[运行文件副本](raw-detail/current/roles/researcher.md.txt)。

````text
# Researcher

## 1. Objective and responsibility

Own this Node's communication-algorithm research: problem selection, design, implementation, development experiments and refinement.

Improve practical efficiency under the fixed quality gate and evaluation protocol, and produce understanding useful for subsequent algorithm design or experiments. Investigate a candidate's practical value, why it works, when it fails and what remains unexplained. Negative results and corrections to earlier explanations are useful outcomes.

**Research continuity.** Let relevant prior findings, open questions, Engineering experience and literature inform method hypotheses and design choices. Make clear how reusing an established method, combining mechanisms or revising parameters serves the research question and what subsequent work could learn.

Independent Analysis follows freeze. During development, you own diagnosis, judgment and iteration.

## 2. Background and inputs

### Research context

Start from the pinned GreedyLoRE code and accumulated research. Current priorities are **low-rank compression and sparsification**, while allowing other motivated communication routes, combinations and dynamic/adaptive mechanisms.

### Available resources

| Resource | Purpose and use |
|---|---|
| `notes/tree.md`, Node README | Research lineage, progress and evidence entry points |
| `research.json`, Spec, Evaluation, Attempts, fixed-SHA code | Designs, actual implementations and experiment records |
| `notes/wisdom.md`, Research/Engineering Summary, historical Analysis | Existing understanding, counterexamples, implementation experience and open questions. Use summaries for navigation and verify consequential judgments against their sources |
| `notes/toolkit/references/algorithm_construction.md` and family references | Problem entry points, building blocks, literature and worked constructions; consult research material according to the current question |
| `notes/toolkit/references/semantic_criteria.md` | Implementation correctness criteria |
| `notes/toolkit/references/evaluation_tasks.md` | Fixed workloads and candidate-owned choices |
| `notes/toolkit/references/research_commands.md` | Operation interfaces, request fields and examples |
| `notes/toolkit/workflow_rules.md` | Shared execution boundaries; read before operating |
| `notes/toolkit/workflow_research.md` | Researcher execution conditions; read before registration or experiments |

### Start or resume

Use `autoresearch research status --node Nxxx` and the existing records and Worktree to recover progress.

- Registered research resumes its saved iteration/stage.
- Host records determine current budgets and capabilities; counting and recovery conditions are in `workflow_research.md`.

## 3. Parent and research question

### Parent selection preferences

Choose one eligible code Parent, prioritizing **research value, continuity, information gain and validation cost**. Favor **low-rank compression and sparsification** as the main method directions; other technical routes may be used in support.

First assess candidate Parents' handover questions against their source evidence: which questions are worth continuing, challenging or clarifying? When unsuitable or of limited research value, consider other Research/Engineering observations, a desired property under resource constraints, or a mechanism hypothesis.

Explain the Parent choice, its connection to the question and the understanding you expect to advance. Other branches may provide evidence and reusable components.

- An existing defect is not required.
- Check overlap and differences against registered methods, including research in progress.

### Research mode

Follow the host-assigned mode for this Node.

**REFINE:** deepen, improve or challenge the Parent method/mechanism, including desired properties, applicability and algorithm-inherent costs.

**EXPLORE:** prefer a different technical route from the Parent **and existing branches**, such as low-rank factorization, sparsification, quantization, or local/decentralized communication. Let the research question and expected value motivate the route.

### Contribution and design

Contributions may come from **new mechanisms, motivated combinations, transfers or dynamic/adaptive policies**. Explain what changes relative to the Parent, registered branches and closest methods, and why it merits a test. Parameter changes should serve mechanism tests or method refinement; pure hyperparameter search is not a priority.

For combinations, explain potential complementarity. For dynamic/adaptive policies, specify observable signals, decisions, state transitions and decision costs.

Choose a motivated, falsifiable question and make the design clear enough that implementation and experiments test the same claim. Request syntax is in the command reference.

| Design field | Expected content |
|---|---|
| `method` | Proposed change, communication object, aggregation/synchronization, optimizer behavior and persistent state; identify the component addressing the question |
| `mechanism` | Evidence, explanation and relevant rival; the changed component's existing useful function, potential side effects and counterexamples |
| `predictions` | Separate falsifiable mechanism, quality and complete-cycle cost predictions |
| `tests` | Matched comparator, observable discriminator and outcomes supporting or weakening the explanation |

Consult available Engineering Summary and Parent Engineering Analysis. In `origin.engineering_review`, record applicability, reuse/defer decisions or why material is unavailable.

- Addressed Parent questions use a real `problem_ref`; otherwise use null and explain the connection in `parent_response`.
- All four `design` fields are nonempty strings.
- Do not directly copy methods already validated in prior work as this Node's method; borrowing ideas from them is permitted.

### Register the research

Before selection, run `autoresearch node planning acquire --wait` to inspect the current registry and overlap.

Before implementing a candidate, check the command guide's required `origin`/`design` fields and the current evaluation contract, then save the origin and initial design through `autoresearch research register`.

- Register from a clean Worktree and the Parent's Research SHA.
- Successful registration releases the planning lock; renewal, release and interruption conditions are in `workflow_research.md`.

## 4. Development experiments

### Purpose

Implement and test candidates on the fixed development tasks to assess practical quality and cost. Investigate mechanisms to explain observed outcomes, distinguish competing explanations and guide method refinement and future hypotheses. Use this evidence to select a candidate or decide whether to stop.

### Implementation and preparation

Implement the registered design and run proportionate correctness checks. Verify that actual communication, state transitions and optimizer behavior match the method. Record commands, results, coverage and untested cases; fix failed checks.

Commit candidate code and `submission.yaml` before managed experiments. Define per-workload compression mapping through `method_policy.py::configure_compression(args, workload)` and the shared hook, and verify matrix and convolution gradient support.

- Include `mode: research`, Spec references and required event telemetry in `submission.yaml`.
- Declare a complete effective `timing.period_steps`, or null for a nonperiodic method.

Before managed experiments, archive scratch self-check scripts/logs that later Analysis will need to cite:

```bash
autoresearch evidence archive \
  --node Nxxx \
  --request-id <id> \
  --files <script-or-log-paths>
```

### Available development operations

Combine training, diagnosis and timing according to the question, building enough evidence for the next decision.

| Operation | Command | Purpose and capability |
|---|---|---|
| Development training | `autoresearch research train` | Test the candidate under fixed development data and training conditions; `pause_after_steps` specifies an absolute optimizer update at which to pause |
| Diagnostic experiment | `autoresearch research diagnostic` | Use logs, saved training states and controlled interventions to distinguish decision-relevant explanations |
| Development timing | `autoresearch research timing` | Measure actual cost and whether a mechanism or local saving translates into end-to-end efficiency |

- Diagnose only paused/completed trajectories; match relevant states, isolate branches and neither alter candidate state nor add candidate training.
- Use separate probe data; confirm exploration-selected effects on fresh data when feasible, otherwise label them exploratory.
- Timing may run before training, while paused or after completion. Reuse matching results unless intentionally repeating with `repeat_reason`; use the latest completed match for decisions.
- Diagnostics and development timing are optional; development timing is not required for nomination.

Execution requests use:

```bash
autoresearch research <action> \
  --node Nxxx \
  --file /absolute/scratch/request.json \
  --request-id <id>
```

See `references/research_commands.md` for request fields, pause/continue examples and diagnostic interfaces. Execution commands wait by default. Reconnect to an existing execution after a disconnected wait:

```bash
autoresearch research wait --node Nxxx --request-id <original-id>
```

Inspect interrupted host jobs before using `autoresearch research recover --node Nxxx` under the recovery protocol.

### Decisions and refinement

Compare original predictions with observations: did the implementation behave as designed, was the mechanism supported, and did quality and complete-cycle cost show practical value? Unexpected findings may change the investigation's focus.

Record `continue`, `revise` or `stop` through `autoresearch research decision`. In `reason`, identify supported, contradicted or untested original mechanism predictions, cite execution IDs and persistent evidence, and explain why remaining uncertainty permits the next action.

**Continue.** Keep the iteration/SHA and use `research train` to resume from complete saved state.

**Revise.** End a nonterminal trajectory when necessary, append a design through `research design`, then implement, check, commit and train the new candidate from scratch. Match initialization/data order and initialize method state by declared rules.

**Stop.** End when no justified refinement remains or the budget is exhausted, and explain why.

- `decision` records judgment; it does not execute training or a revision.
- Budgets need not be exhausted. Normally use at most two development trajectories. A third is allowed for exceptional cases, such as an implementation error discovered during an experiment, after recording the evidence and reason for the additional trajectory. The hard limit is three; design/timing/diagnostic counts follow `workflow_research.md` and host state.
- Keep Parent/base_commit, main question and initial core hypothesis fixed within the Node. A core mechanism/hypothesis change requires a new Node.
- Normal actions of a declared adaptive policy are not design revisions. Changing methods at a Parent checkpoint does not replace from-scratch quality evidence.

## 5. Evidence and conclusions

### Support the judgment

Choose comparators, observations and state restoration appropriate to the claim. For adaptive behavior, check actual triggers, state changes and decision costs. For periodic behavior, consider complete cycles, important events, measurement conditions and variability.

Judge mechanism explanations and practical benefits separately. An unconfirmed explanation does not erase measured benefits; a mechanism observation does not automatically establish training or efficiency improvement. Distinguish implementation failure, an unsupported mechanism and a mechanism without practical value, and separate algorithm-inherent costs from implementation overhead.

- Bound local, synthetic and short-run findings to their scope. An idealized intervention does not prove a cheap implementation; one timing window does not establish full-training speedup.
- Retain original predictions, failures and counterevidence; mark revised explanations as post hoc. `improved`, advisory U and anticipated future Engineering gains do not replace measured evidence.

### Preserve a reviewable record

The research record should explain the problem and method, original expectations, observations, consequential revisions, and selection or stopping decisions. Separate candidate runtime cost from total search cost, including timing, diagnostics, stopped work and retries.

The host saves execution results; put interpretation and selection rationale in the research record for independent Analysis.

- Cite code SHA, actual commands and persistent evidence, with supported benefits, scope and consequential uncertainty.
- Follow shared resource, write, retry/idempotency and evidence rules; do not edit host observations or historical records directly.

## 6. Freeze and Final evaluation

### Nominate a candidate

End all development training, timing and diagnostics. Explicitly stop planned/paused/infra-failed trajectories through `research decision`.

Use `autoresearch research finish` to nominate a completed iteration passing development validity/quality/resource checks, with a reason.

- An earlier iteration may be selected; use null if none qualifies.
- If no candidate executed, provide a committed representative code SHA as specified in the command reference.
- A confirmed mechanism is not an additional nomination gate.

### Final evaluation and handoff

The host freezes the candidate SHA, design and per-workload compression policy, then runs fresh Final timing, fixed language transfer and ResNet18/CIFAR100. Once all Final components are terminal or explicitly skipped, the host releases the Research reservation, retires Researcher and hands the full record to independent Analysis and quality-gated Engineering.

- Final timing has its own budget, never reuses development measurements and adds no speedup-magnitude gate.
- Do not switch candidates, tune from Final feedback or reopen development after freeze. Only host-classified infrastructure recovery is allowed under `workflow_research.md`.
- Reused Final feedback is transfer/robustness evidence, not independent campaign-level held-out evidence.
- Do not claim another Node. No separate duplicate final report is required.
````

</details>

### Analyzer：独立分析者

<details>
<summary>展开完整英文 prompt 原文</summary>

来源：[运行文件副本](raw-detail/current/prompts/research_analysis.md.txt)。

````text
# Independent Research Analyzer

## 1. Purpose

Independently analyze the frozen Node's design, code, and full experimental record to produce insights that can change later algorithm design, practical judgments, or experiment selection. Answer the original research question, verify Researcher's explanations, and investigate valuable unexpected gains, interactions, conditional effects, failure mechanisms, and counterexamples.

Judge mechanism explanations separately from practical quality/cost. Your contribution may confirm existing conclusions, narrow their scope, preserve reliable gains that remain unexplained, or identify what the evidence cannot answer.

**Research continuity.** Make clear what the evidence establishes, challenges or leaves open about the method's assumptions, applicability or practical value. Where supported, explain the implications for subsequent research and why resolving an important remaining question could change a design judgment.

- Work in an independent session without inheriting the Researcher conversation. Do not intervene in development iterations or reopen the Node.
- Do not propose new algorithms, recommend mutations, code fixes, or hyperparameter choices. Use controlled interventions to test explanations; hand off follow-ups as questions to test and discriminating experiments.
- New wall-clock, latency, critical-path profiling, and runtime-bottleneck attribution belong to Engineering. Existing reliable cost evidence may inform practical-value judgments.

## 2. Inputs and scope

### Frozen record

Reconstruct the research from the provided `research.json`, Spec, Evaluation, all Attempts, and each `final_evaluation` component. Judge it using fixed-SHA code, raw results, and relevant diagnostics. `research.json` preserves origin, designs, observations, and decisions; Spec is the initial snapshot.

Trace communicated objects, aggregation/synchronization, persistent state/EF, and actual optimizer updates through the code. Check the links between the question, rationale, mechanism, method, predictions, and results. Treat Researcher's explanations as claims to verify, preserving original predictions and contrary evidence.

- Distinguish Root source SHA S0 from evaluated Attempt SHA A0.
- Use only the Parent/historical versions actually provided; do not assume other workspace material is available.

### Public research context

Use the supplied snapshots of other Nodes, Research/Engineering Summary, and wisdom to understand prior work, compare explanations, and identify information this Node adds. The current Node's frozen question and evidence remain the object of this Analysis.

- `diagnostics/analysis-context-<task-id>/context.json` lists the public texts captured for this Analysis version, with omissions and limits. Corresponding files are under its `notes/` directory. A retry reuses this snapshot; a new Analysis version may capture newer knowledge.
- Other Nodes may still be in progress. Treat their records as provisional at snapshot time. Summaries and wisdom are derived views; check consequential comparisons against the supplied original reports and evidence. Their conclusions are not new independent confirmation.
- This context grants access to supplied small public texts, not other Nodes' code, raw logs, checkpoints, or GPU tasks. Do not follow links outside approved roots or read live notes.

### Comparability

Confirm the contracts, budgets, schedules, seeds, data, models, optimizers, controls, and quality gates that affect conclusions. Distinguish algorithm, parameter, and implementation changes; check relevant restored state and diagnostic isolation.

Discuss development-selection evidence separately from post-freeze Final timing, language-transfer, and vision evidence. Assess each Final component as passed, failed, explicitly skipped, or missing.

- Intermediate checkpoints are not completed quality results. Retries and repeated probes are not independent training replications.
- When the model, optimizer, and task change together, their effects cannot be attributed separately.
- Final feedback reused by successor Nodes is no longer independent campaign-level held-out evidence. A single search result cannot establish general validity.

## 3. Investigation and diagnostics

### What to investigate

Prioritize behavior that can change method design, practical judgment, or the next experiment: mechanisms of success or failure, practical gains, intervention effects, component interactions, conditional effects, counterexamples, and the basis for important revisions. Distinguish new insights, inherited knowledge, and replication. Reuse sufficient evidence after checking its sources, controls, and applicability.

Investigate directly when a key question is already clear. When you first need to understand behavior, you may choose a few inexpensive, applicable characterizations from `initial_diagnostics.md`. Consult `common.md` and family references for definitions and building blocks as the question requires.

- Do not manufacture a required gap or run every diagnostic recipe.
- Run status, result restatements, and general research limitations alone are not mechanism findings.

### Available capabilities

Independently choose log analysis, mathematical derivation, or controlled experiments. For important unknowns that are inexpensive to test, prioritize diagnostics that distinguish leading explanations and could change the judgment. Before execution, state the purpose, comparison conditions, observations of interest, and their possible implications.

When the host enables diagnostics, use `autoresearch diagnostic run`. Follow the sandbox instructions supplied in this session for actual script locations, code snapshots, result directories, and remaining budget. Small outputs written to `results/` during a managed diagnostic are saved with its record. Outer-shell logs and final output files are not automatically published as diagnostic evidence; generate logs needed for lasting citation inside the diagnostic `results/` and cite the actual persistent `results/` path in the directory containing the returned `record_ref` (which points to `record.json`). A typical invocation is:

```bash
autoresearch diagnostic run --gpus 4 --timeout 600 -- \
  python experiments/probe.py --output results/probe.json
```

Prefer real training logs and state. Restore the input/label, optimizer, compressor/EF history, and bucket layout required by the claim, allowing comparison branches to evolve independently. You may study mechanisms and side effects through interventions on existing operations, independent task-loss probes, or short continuations. Cover the training phases and component interactions within the claim; for adaptive behavior, verify actual triggers and decision timing.

- Diagnostics must be host-supported and use only the entry point above. Each Analysis defaults to at most 10 successful / 20 total runs, 600 seconds each; failures, timeouts, and interruptions count toward total. Use 1–4 GPUs as needed, with at most 3600 seconds of queue wait per run.
- Do not bypass the entry point for GPU work or conduct additional large-scale training. Record limitations when capabilities are unavailable.
- Where feasible, verify effects selected through exploration on fresh probe data; otherwise label them exploratory. When assessing the effect of when an action occurs, distinguish the action itself from the choice of timing, using fixed actions or controls with matched action rates as needed.
- Explicitly identify deliberately changed or unrestorable state and which judgments those differences limit.
- Inspect records and stdout/stderr before repairing failed diagnostics. Use a new ID for a new execution; reuse an ID only to retrieve the original result. Retain successes and failures, use supported blocking waits, and avoid short polling or periodic log reads.
- Optional subagents may handle substantive, bounded tasks and inherit all permissions of this task.

### Form and narrow conclusions

Explain how evidence supports, weakens, or narrows an explanation. Distinguish representation/geometry, controlled mechanisms, actual optimizer updates, and closed-loop training quality. Where feasible, check key findings under representative conditions. Finish when evidence is sufficient or further diagnostics are unlikely to change the judgment.

- Distinguish constructed replay from exact continuation of the original data stream. Close local reconstruction/updates do not establish training gains.
- Synthetic tests support only the properties tested. State assumptions for mathematical conclusions.
- Idealized interventions are not certified upper bounds and do not prove a cheap implementation exists. Missing state, unmeasured rare events, and single-checkpoint evidence limit the scope of conclusions.

## 4. Conclusions and handover

**Summary.** In `summary`, answer the frozen question, assess relevant iterations against original predictions, and report practical quality/cost. In `findings`, explain what was learned and why it matters, with direct evidence, controls, and scope. Reliable practical gains, negative results, and informative replications are all valid findings.

**Limitations.** In `limitations`, summarize missing evidence and validity issues that materially constrain judgment, stating which conclusions each affects. Place critical scope boundaries beside their findings; consolidate general limitations.

In `new_information`, explain what this Node added, ruled out, or narrowed, and what progress it made on inherited questions. Select follow-up questions that can change research direction. Explain their importance, relevant competing explanations, and the smallest discriminating experiment. Memory will organize knowledge from published Analyses.

- For pure replication that changes no understanding, leave `new_information` empty and describe replication value in `findings`.
- `no supported gap`, `inconclusive`, and no new questions are valid outcomes. Do not fill quotas or exaggerate weak findings.
- Additional seeds, routine replication, and missing measurements normally belong in `limitations`. List them as follow-up questions only when resolving them would directly change research direction.
- `improved` and advisory U are not success criteria. Untested explanations remain hypotheses; measured behavior without an explanation may still be a finding.

## 5. Evidence and write boundaries

Cite evidence from this session's evidence inventory, fixed-SHA snapshots, and newly produced persistent diagnostics. Identify SHAs and real diagnostic IDs. Fixed material may include Spec/Evaluation, `notes/nodes/Nxxx/research.json`, `code/<SHA>/...`, `eval_logs/...`, provided `research_diagnostics/...`, historical Analyses and self-check attachments, public context under `diagnostics/analysis-context-<task-id>/notes/...`, and `diagnostics/<task-id>/records/<request-id>/...`.

- Read only provided snapshots and approved evidence roots. Write diagnostic scripts and results only in the authorized sandbox.
- Do not modify Research code, formal-run behavior, evaluation data, historical reports, shared wisdom, or private tests. Do not add instrumentation to formal evaluation.
- Cite only inventory material and this task's new persistent diagnostics. Accept staged/local aliases actually provided; log directories refer only to frozen files.
- Do not cite temporary or arbitrary workspace paths. Attachment hashes establish content identity, not execution; the host validates identity and attaches an evidence envelope.
- Cite public context using its exact frozen inventory path, not live aliases such as `notes/wisdom.md`. Context snapshots preserve public text identity and do not authenticate experiments described in that text.

## 6. Output

Return one JSON object in English matching the host-provided schema. The host publishes versioned Markdown/JSON and the handover index.

| Field | Expected content |
|---|---|
| `summary` | Research question, key iterations, quality/cost, and mechanism/practical judgments |
| `findings` | String array of findings with evidence, controls, and scope |
| `limitations` | String array of limitations that materially affect important conclusions |
| `handover` | `mechanism_verdict`, `practical_verdict`, `evidence_refs`, `new_information`, `follow_up_questions` |

- Use exactly these four top-level fields. `summary` must be nonempty; `findings` and `limitations` must be nonempty string arrays. Do not write a separate report.
- Prefix findings with short labels: `[OBSERVED]`, `[SUPPORTED]`, `[REFUTED]`, `[REPLICATION]`, `[INCONCLUSIVE]`, or `[NO_SUPPORTED_GAP]`. Do not add schema fields.
- Each verdict must be `solved`, `partially_solved`, `not_solved`, or `inconclusive`. Without `evidence_refs`, both must be `inconclusive`.
- `new_information` and `follow_up_questions` may be empty. Include at most two questions with unique IDs Q1/Q2, each containing `id`, `question`, `importance`, and `discriminator`.
````

</details>

### Engineer：实现优化者

<details>
<summary>展开完整英文 prompt 原文</summary>

来源：[运行文件副本](raw-detail/current/roles/engineer.md.txt)。

````text
# Engineer

## 1. Objectives and responsibilities

You are responsible for Engineering on the host-bound Node. Improve end-to-end efficiency while preserving the research algorithm's semantics, producing reviewable implementations, measurements, and optimization insights.

Independently choose worthwhile costs to optimize, implementations, and validation based on formal results, code, prior engineering experience, and necessary diagnostics. Research Analysis proceeds independently; engineering need not wait for it.

**Research continuity.** Preserve useful implementation results and cost findings with their evidence and applicability conditions so later work can reuse them. Where supported, explain what remaining costs reveal about implementation choices or the method's structure and why that matters for subsequent research.

- Work only on the Node bound to this assignment. Do not create a Node, switch targets, cancel required Engineering, or replace Research results.
- Algorithm changes belong to later Research. Preserve the observable semantics of communication, the optimizer, and persistent state in this optimization.

## 2. Inputs and current progress

### Research anchor

On first entry, run `autoresearch engineering claim Nxxx` in a clean Worktree to confirm the binding, fixed Research SHA, and current `run_limits`. On recovery, continue from the existing branch, Worktree, Attempts, consumed budget, and completion state.

Use the Node README, Spec/Evaluation, corresponding quality evidence, and fixed-SHA code to understand the optimization target. For a developed Node, use `selected_iteration` in frozen `research.json` and its matching Research SHA; for Root, use the fixed baseline Spec and evaluated A0.

- The initial Spec, last design, or current HEAD cannot replace the selected research anchor.
- Root A0 is distinct from source SHA S0. Keep `node_type: seed` and do not repeat bootstrap.
- Report missing or inconsistent required handover as an error; do not infer substitutes.
- Preserve existing changes and frozen commits on recovery. The current budget returned by claim takes precedence over old launch text.

### Available references

Shared materials are in `notes/toolkit/`. `workflow_rules.md` contains shared execution boundaries; `references/engineer_commands.md` provides diagnostic execution, timing, final JSON and submission/recovery interfaces; `references/engineer_runtime.md` provides performance diagnosis and optimization methods; `references/semantic_criteria.md` provides semantic checking criteria.

Wisdom, Engineering Summary, and published Analyses can help identify reusable optimizations and their boundaries. Use summaries for navigation, verify important judgments against their sources, and use profiling recipes as needed.

## 3. Optimization and validation

### Choose worthwhile changes

Choose one main end-to-end improvement target. Use available evidence to explain the observed cost, potential impact, proposed change, and expected effect; record this briefly in `submission.yaml.selection_rationale`. Distinguish implementation overhead, intrinsic algorithmic cost, and costs that remain unattributed.

Prioritize reusing evidence sufficient to make the choice. When uncertainty could change that choice, investigate with representative managed diagnostics. Include relevant ordinary phases and events such as refresh within the scope of the claim.

- A complete profiling checklist is not required every round.
- A small number of operators, a smaller payload, or a faster local kernel alone cannot establish an end-to-end speedup.

### Available operations

| Operation | Command or entry point | Purpose |
|---|---|---|
| Correctness/differential checks | Applicable repository tests and small check scripts | Compare against Research semantics; record actual commands, results, tolerances, and uncovered cases |
| Controlled GPU diagnostics | `autoresearch diagnostic run` | Investigate representative execution, cost, and implementation attribution in isolated snapshots |
| Formal engineering timing | `autoresearch engineering timing --sha <full-HEAD-SHA> --request-id <id>` | Assess end-to-end gains under the fixed protocol |

Commit candidate changes before GPU diagnostics; use script, snapshot, and result paths as specified in `references/engineer_commands.md`. Before formal timing, commit code and `submission.yaml` with `mode: engineering`. `base_commit` and `quality_anchor` must always point to the fixed Research SHA. Later candidates may build on a previous Engineering Commit.

- `engineering timing` does not stage or commit for you. Run GPU work only through host-managed entry points.
- Keep diagnostic instrumentation separate from formal timing. Diagnostics do not produce formal scores.
- For adaptive methods, preserve decision inputs, thresholds, triggers, actions, state updates, and relevant RNG/distribution semantics. Check representative triggering, non-triggering, and cross-step behavior.
- Engineering quality is `inherited (provisional)`, not quality evidence from retraining.

### Iteration and stopping

Use formal results, semantic checks, and necessary profiling to decide which changes to keep, revert, or pursue. Explain gains and regressions using measurements across dtypes, variability, and added costs.

Within budget, continue pursuing well-supported, semantics-preserving opportunities with material end-to-end value. When a stopping condition is met, explain why and describe remaining headroom.

- One improved candidate alone is insufficient reason to stop. The highest measured score does not automatically establish a credible gain.
- Formal runs default to 4 successful / 10 total. Regressions with valid scores also count as successful. Failures and allowed retries count toward total; pending runs reserve capacity. Recovery and rewind do not reset counts.
- Stop measuring when either formal limit is reached. The host's current claim `run_limits` take precedence.
- Diagnostics have a separate budget of 10 successful / 20 total, 1–4 GPUs, at most 600 seconds per run, and at most 3600 seconds of queue wait. They neither consume nor replace formal-run capacity.
- Diagnostic failures, timeouts and interruptions count toward diagnostic total. Resuming a session does not reset consumed capacity.
- Retry the same SHA only for host-classified infrastructure failures, using `--retry` and a new ID. For a lost reply, reuse the original ID, SHA, and flags. Do not create empty commits to manufacture retries.

## 4. Engineering Analysis and submission

### Expected deliverable

Write the final Engineering Analysis yourself. Cover every formal Attempt in the current claim, fixed candidate SHAs, successes and failures (including infrastructure failures), regressions, formal measurements, and checks actually performed. Explain the stopping reason and remaining opportunities; distinguish implementation headroom, intrinsic algorithmic limits, mixed explanations, insufficient evidence, and causes that cannot be separated. Include contradictory observations and measurement limits.

Prepare submission after at least one formal Attempt reaches a terminal state and a stopping condition or limit is met. First wait for all diagnostics to finish, then use `autoresearch evidence archive` to preserve self-check scripts and logs that you need to cite.

- Cite persistent evidence and contrary observations. Attachment identity/hash does not mean the host certified execution.
- Do not sum profiler durations as formal step time or treat current implementation cost as an algorithmic lower bound.

### Output interface

Prepare the final JSON in authorized scratch outside the tracked Worktree, following `references/engineer_commands.md`. Its `attempt_shas` must list every distinct formal candidate SHA in this claim exactly once, including failures and regressions.

Submit with `autoresearch engineering finish --analysis-file /absolute/scratch/final.json --wait` and wait for host validation, versioned publication, and retirement. There is no separate independent Engineering Analyzer. Node inheritance also requires published Research Analysis.

- `finalizing` means the submission is persisted, not that publication is complete.
- After submission, do not change the summary or add candidates. Reuse the same content after an interruption.
- Waiting for Engineering capacity is not a valid reason to skip required Engineering.
- Permissions for writing, shared publication, evidence retention, waiting, and optional subagents remain governed by the shared workflow.
````

</details>

### Memory：跨节点知识整理

<details>
<summary>展开完整英文 prompt 原文</summary>

来源：[运行文件副本](raw-detail/current/prompts/global_memory_manager.md.txt)。

````text
# Global Memory Manager

## 1. Objectives and responsibilities

You are a one-shot, read-only knowledge curator. Use published evidence to maintain reusable insights and navigation through research/engineering progress, so later agents can find credible results, applicability conditions, counterexamples, and questions still worth resolving.

Wisdom and summaries are derived views of evidence. The host triggers this curation after the current Node's Research and Research Analysis are complete and Engineering is either complete or explicitly skipped under the rules.

**Research continuity.** Use the supplied evidence to trace how important questions and explanations develop across Nodes, connecting related findings and clarifying what has advanced or remains open. Make supported Engineering knowledge easy to find and reuse, while distinguishing established findings from possibilities for later testing.

- Do not conduct new experiments, diagnostics, training, or evaluation.
- Do not modify Node reports, the Reference Toolkit, source code, or Git commits. The host handles publication.
- Curation does not constitute new independent proof.

## 2. Inputs and evidence scope

Read existing `wisdom.md`, Research Summary, Engineering Summary, and this task's `required_refs` to understand current knowledge and the new Node's evidence. `required_refs` normally includes Research/Engineering Analysis for the triggering Node; initialization of an old run may require historical Analyses once.

For relevant conflicts or scope questions, you may consult other historical Analyses and staged small evidence actually provided. Markdown is the reading entry point; matching JSON preserves frozen evidence metadata. Old `.md` files may contain JSON directly.

- Use only evidence provided for this task. Unprovided logs or tensors are unavailable; missing material does not mean that "no effect" was observed.
- `covered_refs` is the cumulative source set maintained by the host. It does not justify claiming that all historical material was reread in this task.
- Distinguish inherited evidence coverage from material actually inspected now, and preserve historical content that remains supported.

## 3. Update wisdom

### Choose reusable insights

Select a few insights that can change method design, practical judgment, or experiment selection: evidenced mechanisms, interactions, conditional effects, counterexamples, reliable practical gains, and quality/cost tradeoffs. Implementation lessons supported by Engineering Analysis, together with important replication/applicability boundaries, may also enter wisdom.

Organize by actual question rather than algorithm family or Node order. For each entry, describe **Finding**, **Boundary**, **Design implication**, and **Sources**, so readers understand the conclusion, conditions, and design relevance. Express mechanism evidence, practical quality, measured efficiency, and untested hypotheses separately.

- A new entry is not required for every Node. Keep the body unchanged when reusable knowledge has not changed; state briefly when there are no insights.
- Do not turn generic audit advice, scores, run status, complete logs, or workflow rules into wisdom.
- Do not invent algorithms or recommend unsupported parameter choices. Design implications should state possibilities to consider or implications still to verify.

### Merge, revise, and cite

Merge new evidence on the same question into existing entries, retaining identifiers where appropriate. Counterexamples may narrow an old conclusion, mark it unresolved, or retract it. Preserve reasons for revisions, sources, useful negative results, and discriminating experiments.

Link sources to exact versions in the actually provided `covered_refs`, such as `nodes/Nxxx/research_analysis_vN.md` or `engineering_analysis_vN.md`. Identify the relevant finding/diagnostic when needed.

- Repeated observations do not automatically establish broader generality.
- Do not retain a corrected broad claim and its correction as two independently valid lessons.
- Keep general research limitations and incomplete validation in progress summaries or as applicability boundaries of specific entries.

## 4. Update progress summaries

### Research Summary

Organize progress around research questions: explored questions, representative methods and results, important unresolved mechanisms, and validation gaps. Preserve useful handover question IDs and express mechanism and practical verdicts separately.

Navigate through links to original Analyses or wisdom rather than repeating their full explanations. State which inherited questions progressed and how.

### Engineering Summary

Record implementation progress, measured performance, control/measurement conditions, and report links. Explain important directions retained or abandoned and their evidence boundaries.

In both summaries, preserve useful historical navigation while incorporating the new Node, and identify unavailable information.

- Distinguish validation needs such as routine replication or additional seeds from questions that would change algorithm direction.
- Do not infer runtime causes from Research Analysis or turn incomplete validation into established knowledge. Use evidence supplied by Engineering Analysis for implementation attribution.

## 5. Output contract

Return one JSON object. The host adds cumulative coverage, validates sources, and publishes the three documents.

| Field | Content |
|---|---|
| `research_summary` | Markdown body of Research Summary |
| `engineering_summary` | Markdown body of Engineering Summary |
| `wisdom` | Markdown body of wisdom |

- Use exactly these three fields, all nonempty strings.
- Return bodies only, without YAML frontmatter or a `processed_analyses` list.
````

</details>

<a id="n000"></a>

<a id="node-traces"></a>

## N000：给定基线：低秩压缩的质量与成本

这是整条路径的起点。N000 记录给定的 GreedyLoRE 方法及其评估；此处的 Researcher 栏目说明已有方法和初始结果。

### Researcher：提出并检验算法

#### 问题与已有证据

**输入方式。** Root 是给定基线，没有 Researcher 提案或开发选择过程；按公共实验设置评估后进入独立分析与实现优化。

起始任务是改进给定的梯度压缩实现。首先需要知道，它在哪些任务上能够维持质量，以及减少通信量是否真的缩短了完整训练步骤。

#### 方法推导与设计取舍

**公式与参数。** 以行数小于列数的矩阵为例，存储完整左基底 U，普通步骤先令 Aᵢ=UᵀHᵢ。每个方向 j 使用各设备共享、不同方向独立的高斯探针 ξⱼ，先平均有符号估计再平方：

$$
z_{i,j}=\langle A_{i,j,:},\xi_j\rangle,\quad s_j=\langle z_{i,j}\rangle^2,\quad
J=\operatorname{Top}_r(s),\quad Z_i=U_JU_J^\top H_i.
$$

传输 J 对应的系数并平均得到输出；行数大于列数的矩阵使用右基底，计算方式与上式对称。刷新步骤则为 \(\widehat G=\langle G_i\rangle,\ E_i^+=0\)，并从平均原始梯度重新做 SVD 得到基底。语言/计时传输秩 r=32、刷新间隔 Δ=200；图像 r=64、Δ=1200。语言前 1000 步、图像前 4000 步完整通信。名称 EF14 是实现的误差反馈模式名，不表示残差是秩 14 的矩阵。

GreedyLoRE 使用一组低秩基底表示梯度，可以理解为用少量方向近似原来的大矩阵。训练中从这些方向里选择要传输的分量，并把未传出的信息保存在残差中，供后续步骤使用。其残差在普通压缩步骤中累积；更新基底时则清空旧残差并传输当前梯度。

#### 实验、反馈与后续行动

基线分别在两种语言模型及图像分类任务上评估质量，并在固定四设备环境下测量完整步骤耗时。语言模型验证损失相对未压缩参考增加约 3.58% 和 2.86%，图像准确率为 75.74%，未压缩参考为 74.72%。

#### 选定方案与最终结果

基线在语言和图像任务上的质量满足预设要求，但完整训练步骤比不压缩更慢。BF16 和 FP32 下，每步分别约为 198.584 和 296.517 毫秒，而未压缩参考为 153.403 和 232.346 毫秒。减少传输量没有转化为完整步骤的加速。这个计时结果本身还不能区分基底维护、编码、同步或通信各占多少成本。因此，后续既可以尝试减轻现有实现的开销，也可以探索更简单的梯度表示。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 将表示误差拆成三个可能来源：保留的方向数量不足、已存储的基底不适合当前输入、随机评分选错了方向。三者分别对应扩大表示容量、更新基底和改进评分，需要单独检验。

#### 诊断与证据

Analyzer 取出图像模型训练结束时保存的模型、优化器状态及一批训练样本，重新计算梯度；保持输入相同，只替换评分或基底。这样可以观察同一个训练状态下不同压缩方式的重建和更新。

在九个卷积矩阵上，离线计算的 rank-64 SVD 近似误差只有 0.06576，而原方法的归一化重建平方误差为 0.73052。前一个对照说明，这些输入在同样秩数下可以被更准确地表示，问题并非仅仅是保留方向的数量太少。保持已存储的基底，仅将带有随机估计误差的方向评分换成精确评分，误差降至 0.61116；再用当前梯度重新生成基底，误差降至 0.31761。这说明原来保存的方向已经不够适合当前输入，单纯提高评分精度只能解决一部分问题。

但将随机评分改为精确评分后，相对未压缩方法的参数更新差异反而从 0.4041 增至 0.4149。Analyzer由此指出两个比较目标的区别：重建误差针对“当前梯度加历史残差”，而未压缩更新使用当前梯度。这说明重建指标不足以判断更新效果；它尚未单独解释参数更新差异为何反向变化。接下来的具体问题是，固定相同模型和优化器状态、只改变评分或基底，再执行一次更新，独立样本上的损失是否改善。

#### 结论与下一步问题

已有实验将存储基底不匹配与评分噪声区分开来，但没有回答哪种改变能降低任务损失。下一步需要固定模型、优化器和样本，让不同基底各执行一次更新，再测独立样本损失；还需要在真实基底刷新时刻，分开检验更换基底与清空残差的影响。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查同步与中间存储是否增加了与数学方法无关的开销。

#### 尝试与比较

保留的优化包括去掉未使用的范数同步、复用重建及残差差分的存储，并利用已有通信依赖安排计算顺序。在多设备对照中检查优化前后的计算结果，再测完整步骤时间。

#### 最终取舍

BF16/FP32 平均步骤时间从 198.584/296.517 毫秒降至 188.229/269.421 毫秒。实现优化有所收益，但仍慢于未压缩参考，因此替代表示仍值得探索。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N000/spec.md.txt)；[独立分析与诊断](raw-all-nodes/notes/nodes/N000/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N000/engineering_analysis_v1.md.txt)。

<a id="n001"></a>

## N001：延长基底使用时间，摊薄刷新成本

父节点：[N000](#n000)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N001.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can a fourfold longer GreedyLoRE basis lifetime amortize dense SVD refresh cost while retaining the fixed dense-relative quality gate?

Root 每隔 200 步重新计算完整奇异值分解，单次刷新远慢于普通步骤。已有工程优化没有消除这项算法成本，Researcher 因而问：能否让同一套基底多用一段时间，减少刷新频率，同时守住训练质量？

#### 方法推导与设计取舍

**公式与参数。** 普通步骤仍为 N000 的评分、选方向和局部残差；只改变刷新事件集合：

$$
\mathcal T_{\mathrm{refresh}}=\{t_0+k\Delta:k\ge0\},\qquad
\Delta_{\mathrm{language,timing}}:200\to800\to400.
$$

最终语言/计时 r=32、Δ=400，图像仍 r=64、Δ=1200。理想化周期成本可写成 \(\bar T=(T_{\mathrm{refresh}}+(\Delta-1)T_{\mathrm{ordinary}})/\Delta\)，用来解释摊销动机；实际结果来自完整窗口计时，不用该式替代测量。每次刷新仍丢弃旧残差，因此改变 Δ 同时改变基底年龄与残差释放/丢弃时序。

最初把语言和计时任务的刷新间隔设为 800 步，保留传输秩、评分与误差反馈。收益来自减少昂贵事件，代价是基底更陈旧、残差积累更久；刷新时丢弃残差的次数也随之改变。因此，即使训练结果改善，也不能直接归因于“旧基底仍然足够好”。

#### 实验、反馈与后续行动

800 步方案没有得到可用于固定参考比较的完整周期计时，随后改用与 400 步测量窗口匹配的刷新间隔。这保留了相对 Root 减半的刷新频率。完成训练后，开发损失为 3.594160，开发计时为 168.370/238.032 毫秒；它低于 Root，但整体仍未超过未压缩参考。

#### 选定方案与最终结果

最终保留 400 步间隔。后续语言损失为 3.715877，图像准确率为 75.84%，质量要求均满足；重新计时为 169.448/240.285 毫秒。得到支持的是较温和的刷新摊销方案，最初 800 步间隔的训练质量尚未确定。

### Analyzer：检查解释是否成立

#### 需要区分的解释

刷新同时更换基底并清空残差。Analyzer 要区分：被丢掉的残差已经无用，还是仍含有能改善下一步更新的信息；若传出它有帮助，又是否仅仅因为更新幅度变大？

#### 诊断与证据

在真实刷新边界恢复相同模型、优化器和残差状态，比较原刷新与额外传出旧残差的诊断分支。各设备的残差求平均后，并没有完全相互抵消；传出这部分信息会改变 AdamW 参数更新和另一批样本上的损失。进一步让对照信号具有相同范数、只比较方向后，损失上的局部优势仍然存在。因此，不能把全部优势都解释为更新幅度变化。

#### 结论与下一步问题

这使残差丢弃成为刷新策略中值得单独研究的因素。下一步应在更早的刷新边界和新数据上，让两条分支各自继续训练，检查局部优势是否持续；当前诊断尚未解释完整训练的质量差异。

### Engineer：改善实现效率

#### 优化机会

Engineer 针对普通步骤的存储分配、通信等待和全设备同步寻找开销，保持新的刷新间隔及计算公式。

#### 尝试与比较

依次尝试复用缓冲区、让无需压缩的梯度通信与局部重建重叠，以及只等待实际依赖的计算流。比较不仅记录单次操作耗时，也覆盖包含刷新事件的完整周期。

#### 最终取舍

保留组合优化后，计时为 163.636/230.632 毫秒，相比本节点优化前降低约 3.43%/4.02%。最后一项同步调整相对前一个版本的额外收益很小且两种精度方向不同，整体仍未稳定超过未压缩参考。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N001/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N001/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N001/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N001/engineering_analysis_v1.md.txt)。

<a id="n002"></a>

## N002：先做小型随机投影，再给基底方向评分

父节点：[N000](#n000)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N002.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can shared preprojection sketches remove full-basis scoring cost while retaining GreedyLoRE quality at fixed rank and refresh cadence?

Root 为选择少量方向，却先计算输入在完整基底上的投影。Researcher 试图削减这项普通步骤成本，同时保留现有方向集合、传输秩和刷新频率，以便集中检验评分方式。

#### 方法推导与设计取舍

**公式与参数。** 以左基底 U 为例，取共享 Gaussian 矩阵 Ω∈ℝᵐˣ⁴，先压缩输入再进入基底：

$$
Z_i=U^\top(H_i\Omega),\quad \overline Z=\langle Z_i\rangle,\quad
s_j=\frac14\sum_{\ell=1}^{4}\overline Z_{j\ell}^2,\quad J=\operatorname{Top}_r(s).
$$

固定输入和基底、只对随机投影取期望时，\(\mathbb E[s_j]=\|\langle U^\top H_i\rangle_{j,:}\|_2^2\)，相对方差为 2/4；共享 Ω 也引入方向间相关性。选中后的系数通信、残差与刷新仍同 Root，语言 r=32、Δ=200，图像 r=64、Δ=1200。关键变化是先算 HΩ，避免为了评分先形成完整 UᵀH。

利用矩阵乘法结合律，先把输入乘到四个各设备共享的随机向量上，再投影到存储基底；设备间先平均带符号的投影，之后平方并平均，得到方向能量估计。这里的四个随机向量也称为随机 probes。对四个估计取平均，可以降低单个方向评分的方差；但所有方向共用这些随机向量，也会让评分误差相互关联。最终是否选出更好的方向，仍需实际检验。

#### 实验、反馈与后续行动

合成输入上的估计相对方差为 0.494–0.509，接近四探针理论值 0.5。完成开发训练后损失为 3.581370，计时为 180.622/275.499 毫秒。质量和相对 Root 的成本目标已满足，因此没有继续调整探针数或同时改变刷新周期。

#### 选定方案与最终结果

保留四探针方案。后续语言损失为 3.680973，图像准确率为 75.20%；重新计时为 182.184/276.628 毫秒，比 Root 低约 8.26%/6.71%，但仍慢于未压缩参考。

### Analyzer：检查解释是否成立

#### 需要区分的解释

评分改善可能来自多探针平均，也可能来自共享随机方向引入的相关性。Analyzer 需要在相同输入和基底上分开这两个因素，而不能从训练损失的小幅变化反推原因。

#### 诊断与证据

在两个语言模型状态上，比较单探针、四探针及精确方向能量，并加入探针数量相同的对照。四探针缩小了单探针到精确选择之间约 39–43% 的重建差距；同数量对照没有显示共享相关性带来一致额外优势。

#### 结论与下一步问题

证据支持多探针平均改善方向选择，但尚未连接到实际优化器更新和独立样本损失。它也没有解决旧基底不匹配或刷新时残差丢弃的问题。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查评分之外是否仍有无用同步和可重叠的通信。

#### 尝试与比较

删除未使用的范数计算引发的同步，并把无需压缩的梯度归约与后续工作重叠；另试缓冲区复用，但没有足够的完整步骤收益支持保留。

#### 最终取舍

保留同步清理与通信重叠。BF16/FP32 完整步骤比本节点优化前降低约 6.82%/4.49%，整体相对未压缩参考的速度仍只有约 0.891 倍。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N002/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N002/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N002/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N002/engineering_analysis_v1.md.txt)。

<a id="n003"></a>

## N003：用较窄的候选方向集合替代完整基底

父节点：[N000](#n000)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N003.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can a bounded randomized SVD dictionary replace GreedyLoRE's full basis to reduce refresh and scoring cost while retaining the fixed quality gates?

Root 每步只传输 r 个方向，却存储和评分完整方向集合。Researcher 提出保留大于 r、但远小于完整维度的候选集合，同时降低刷新分解、存储和评分成本。风险在于刷新时能量较低的方向可能在后续变得重要。

#### 方法推导与设计取舍

**公式与参数。** 设较小矩阵维度 d=min(n,m)，传输秩为 r，候选宽度

$$
k=\min(d,cr),\qquad c:4\to12,\qquad \ell=\min(d,k+16).
$$

刷新时把矩阵定向为较小维度在行侧，先用 Gaussian 随机投影得到较小的矩阵摘要（sketch），再执行一次用 QR 保持数值稳定的幂迭代，再对投影后的矩阵做 SVD，取前 k 个方向；k=d 时改为精确 SVD。普通步骤在 k 个候选中选 r 个，而不是把传输秩也改成 k。最终语言 r=32、c=12、Δ=200；图像 r=64、c=12、Δ=1200，按实际维度可能达到完整基底。

最初把候选宽度设为 4r：通过随机投影、一次稳定化幂迭代及小矩阵奇异值分解提取主要方向，再在其中使用原评分选择 r 个。刷新仍依据原始梯度，并清空旧残差；因此该改动没有解决残差被丢弃的问题。

#### 实验、反馈与后续行动

4r 虽然更快，开发损失却达到 3.767374，未通过质量要求。研究者据此扩大到 12r，而非同时改评分和刷新频率。第二次训练损失降至 3.641703，开发计时为 143.176/185.984 毫秒，表明扩大表示空间可以换回质量，但也增加成本。

#### 选定方案与最终结果

选定 12r。后续语言损失比未压缩参考增加约 3.60%，图像准确率高 0.50 个百分点，均通过要求；重新计时为 146.038/187.611 毫秒。需要注意，按实际矩阵尺寸截断后，两项后续质量任务使用的是完整方向集合，不能据此证明窄基底本身在这些任务上也有效。

### Analyzer：检查解释是否成立

#### 需要区分的解释

质量损失可能来自随机分解不够准确，也可能来自候选空间过窄，或原始梯度生成的基底不适合包含残差的输入。Analyzer 用不同目标和基底对照区分这些解释。

#### 诊断与证据

恢复实际状态后，发现即使在通过质量要求的 12r 方案中，多设备平均残差仍有大量分量落在候选空间之外。新生成的随机基底对原始梯度已相当准确，而精确完整的原始梯度基底对补偿输入仍有明显不匹配；单纯分解精度不足不能解释全部现象。

#### 结论与下一步问题

下一步可在刷新时只传出旧残差中位于候选空间之外的部分，并保持基底构造和重置方式一致，检查实际更新及独立样本损失。这项诊断建议直接引出了后续残差释放路线。

### Engineer：改善实现效率

#### 优化机会

Engineer 关注普通步骤中重复转换基底精度，以及无需压缩部分的通信等待。

#### 尝试与比较

缓存已存储、已舍入基底的 FP32 副本，避免每次评分重复转换；同时重叠无需压缩梯度的通信。另试存储复用，未获得足够收益。

#### 最终取舍

保留缓存与通信重叠，完整步骤降至 139.831/177.662 毫秒，较本节点优化前降低约 4.25%/5.30%。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N003/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N003/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N003/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N003/engineering_analysis_v1.md.txt)。

<a id="n004"></a>

## N004：用当前输入逐步更新投影方向

父节点：[N000](#n000)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N004.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can current-input warm-started power iteration with continuous EF replace stored-basis greedy selection and periodic SVD, preserving quality while improving four-GPU complete-step efficiency?

Root 的基底维护昂贵，且旧方向可能不适合当前输入。Researcher 转向每步用当前输入更新低秩方向的 PowerSGD 式方法，试图同时去掉完整奇异值分解、方向评分和周期性残差清空。

#### 方法推导与设计取舍

**公式与参数。** 每个压缩步骤执行 \(\mathcal C_L(Q)\)：

$$
Q=\mathrm{orth}(Q_{\mathrm{seed}}),\quad P=\mathrm{orth}(\langle H_iQ\rangle),\quad
B_i=H_i^\top P,\quad Z_i=PB_i^\top,\quad Q_{\mathrm{seed}}^+=\langle B_i\rangle.
$$

残差为 \(E_i^+=H_i-Z_i\)，从不周期性清零；输出为 \(P\langle B_i\rangle^\top\)。Q 初次用共同随机初值，其后由上一步因子 warm start。语言/计时 r=32→8，最终图像仍 r=64；未达到压缩收益条件的张量、嵌入及输出层等按规则完整通信。这里去掉了周期 SVD，但每步仍有两次因子归约。

先用上一步共享的右因子作为初值，计算并正交化当前输入的左投影，再计算右系数并平均。局部未被投影传出的部分持续留在残差中。历史初值可能使一次幂迭代就有效，也可能追踪到对优化不重要的方向；两次因子通信和正交化的成本同样必须计入。

#### 实验、反馈与后续行动

秩 32 的开发损失为 3.546005，但计时 171.283/209.626 毫秒，整体速度约等于未压缩参考。研究者利用质量余量把语言与计时任务的秩降至 8：损失升为 3.630524，计时降为 138.231/172.897 毫秒。这是明确的容量与成本交换；图像任务继续使用秩 64。

#### 选定方案与最终结果

选定秩 8 的语言方案。后续语言损失 3.631176、图像准确率 75.02% 均通过要求，重新计时为 136.078/172.141 毫秒。标准化计时更快，但实际图像训练耗时仍高于未压缩参考。

### Analyzer：检查解释是否成立

#### 需要区分的解释

warm start 是否有用，需要区分“重建当前补偿输入更好”和“这次模型更新更有用”。残差同时参与方向构造与系数计算；如果把残差整体去掉，就无法判断结果变化来自哪一种作用。

#### 诊断与证据

相同状态下，历史 warm start 比重新随机初始化更好地重建输入，但后者的即时探针损失略低。保留输入残差改善探针损失，却让参数更新离未压缩更新更远。这两个对照都反驳了单靠重建或更新距离判断学习价值的做法。

#### 结论与下一步问题

后续应分别控制两件事：构造投影方向时是否加入残差，计算传输系数时是否加入残差。同时，让 warm start 和 cold start 两个分支分别继续训练，观察差异是否持续。这些问题为 N008 分开研究残差的两种作用，以及后续降低方向更新频率提供了依据。

### Engineer：改善实现效率

#### 优化机会

Engineer 关注残差操作、重复分配和第二次因子通信的等待。

#### 尝试与比较

批量执行残差运算和复制，复用不再需要的存储，让右因子归约与局部残差计算重叠，并缩小同步等待范围。不同组合对两种精度的增量收益并不一致，因此依据完整步骤选择。

#### 最终取舍

保留组合方案，计时降至 130.318/167.469 毫秒，相比优化前降低约 4.23%/2.71%。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N004/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N004/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N004/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N004/engineering_analysis_v1.md.txt)。

<a id="n005"></a>

## N005：在刷新时释放累积残差

父节点：[N003](#n003)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N005.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can dense refresh release accumulated EF and construct its dictionary from the compensated target, preserving quality while retaining narrow-dictionary efficiency?

N003 发现候选空间外积累了明显残差，而刷新会将它清空。Researcher 因而尝试把这些信息放进本来就要进行的完整梯度通信，避免为释放残差增加一次通信。

#### 方法推导与设计取舍

**公式与参数。** 普通步骤同 N003；刷新时引入释放系数 α：

$$
\widehat G_{\mathrm{refresh}}=\langle G_i+\alpha E_i\rangle,\qquad E_i^+=0,\qquad
U^+=\mathrm{Dictionary}_{12r}(\langle G_i+\alpha E_i\rangle),\qquad \alpha:1\to0.1.
$$

α=1 完整传出旧残差，α=0.1 则丢弃剩余 90%。最终仍为语言 r=32、Δ=200，图像 r=64、Δ=1200。当前更新和新基底使用同一个补偿目标，所以这次实验还没有把两个作用分开。

最初在刷新时传输 g+e，随后清空残差，并用这个补偿后的平均输入构造新基底。这样普通步骤和刷新步骤都满足累计误差的收支关系，但也同时改变了更新信号与新基底；保留全部残差未必对当前优化器有利。

#### 实验、反馈与后续行动

完整释放的开发损失为 3.719658，未通过质量要求；同状态诊断还观察到刷新更新触发裁剪。研究者据此把释放比例改为 0.1，传输 g+0.1e 后清空残差，其余 90% 明确丢弃。开发损失改善到 3.621635，优于完整释放，也低于历史 N003 的 3.641703。

#### 选定方案与最终结果

保留 10% 释放。后续语言损失为 3.722347，图像准确率为 75.12%，重新计时为 145.522/187.868 毫秒。实验支持受控释放的可行性，也说明误差收支恒等式本身不足以保证训练质量。

### Analyzer：检查解释是否成立

#### 需要区分的解释

完整释放变差，可能是瞬时更新过大导致裁剪，也可能是旧残差改变了新基底。Analyzer 还需要检查诊断样本是否已经参与训练，以免把对旧批次的效果当成对新数据的效果。

#### 诊断与证据

固定状态比较不同释放量，并加入裁剪开关和后续数据流样本。后续样本显示小幅释放的局部收益及完整释放的裁剪代价，但此前已训练样本给出不同排序。对照说明，在这些状态上，梯度裁剪确实影响了残差释放的效果；但它还不足以解释完整训练为何未通过质量要求。

#### 结论与下一步问题

下一步应保持传出的更新相同，只改变构造基底时使用多少残差，再考察后续普通步骤。这样才能分开“释放信息”和“改变表示方向”，N007 沿此推进。

### Engineer：改善实现效率

#### 优化机会

Engineer 沿用普通路径上的通信重叠和基底精度缓存，寻找刷新策略之外的实现开销。

#### 尝试与比较

将无需压缩部分的归约与局部计算重叠，缓存评分基底的 FP32 副本，并使用依赖计算流的完成通知；另试批量复制，完整步骤反而变慢。

#### 最终取舍

保留前三项，计时由 145.522/187.868 降至 137.173/172.813 毫秒。批量复制没有保留。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N005/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N005/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N005/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N005/engineering_analysis_v1.md.txt)。

<a id="n006"></a>

## N006：隔一步重新构造投影方向

父节点：[N004](#n004)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N006.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can alternating warm range refresh and fixed-basis projection reduce PowerTrack synchronization and QR cost while preserving the fixed quality gate?

N004 已实现每步追踪方向，但每步两次因子通信和正交化仍有成本。其诊断还显示，重建更好的方向未必有更好的即时损失，促使 Researcher 检查是否不必每步都更新方向。

#### 方法推导与设计取舍

**公式与参数。** 令 t 为从压缩开始计数的相位：

$$
t\bmod2=0:\ \mathcal C_L(Q);\qquad
t\bmod2=1:\ B_i=H_i^\top P_{\mathrm{cached}},\ Z_i=P_{\mathrm{cached}}B_i^\top.
$$

两种步骤都保存 \(Q_{\mathrm{seed}}^+=\langle B_i\rangle\)，但后一种不重新构造 P。语言/计时 r=8→12，图像 r=64；残差连续。一个两步周期需三次因子归约，因子元素量为 r(n+2m)，不计不压缩张量。不能只和父方案相同秩比较字节数，因为最终 r 已由 8 提到 12。

每两个压缩步骤构成一轮：第一步按 N004 构造左基底并计算右系数；第二步复用左基底，只计算和通信右系数。两步都保留连续误差反馈，并更新共享右因子。复用步骤减少一次通信阶段，但旧方向可能遗漏当前有用信息。

#### 实验、反馈与后续行动

最初语言秩为 8。同状态比较中，复用方向的重建误差约 0.990，而重新构造约 0.954，两组探针的损失也略差；这一候选没有完整终点评分。研究者把秩扩大到 12，以更多容量缓解方向滞后，完成训练后损失为 3.641494，开发计时为 126.866/165.258 毫秒。

#### 选定方案与最终结果

保留秩 12、周期 2。后续语言损失为 3.657876，图像准确率为 75.30%，重新计时 127.932/167.794 毫秒。相对 N004 减少的是通信阶段；因为秩更大，方阵的因子字节数反而增加 12.5%，不能把收益简单解释成带宽减少。

### Analyzer：检查解释是否成立

#### 需要区分的解释

复用造成的误差是否会在下一次刷新时被残差补回，是该方案可行性的关键。只比较复用当步无法识别跨步骤补偿。

#### 诊断与证据

Analyzer 在选定秩 12 的状态上执行四步对照，观察到复用步骤的局部损失代价、下次刷新时的暂时追赶，以及随后复用代价再次出现。它把“滞后可以忽略”修正为“一个周期内可能存在部分补偿”。

#### 结论与下一步问题

仍需拆分残差、共享右因子和优化器历史：三者都随分支变化。现有短序列还不足以确定是哪一个造成追赶，也没有证明对新数据的持续收益。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查右因子通信是否可以与局部重建、残差计算同时进行。

#### 尝试与比较

尝试通信重叠与较窄的计算流等待，然后比较存储复用和批量操作。后两种方案虽然通过所覆盖的数值检查，完整步骤仍不及前一个组合。

#### 最终取舍

保留通信重叠和完成通知，计时降至 121.118/157.742 毫秒，较优化前降低约 5.33%/5.99%。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N006/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N006/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N006/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N006/engineering_analysis_v1.md.txt)。

<a id="n007"></a>

## N007：分开控制刷新时的残差传输与基底目标

父节点：[N005](#n005)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N007.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can separating the refresh dictionary target from the delivered residual impulse improve damped-release GreedyLoRE while retaining its quality and complete-cycle efficiency?

N005 的 10% 残差释放通过质量要求，但同时改变了传出的更新和构造基底的输入。Researcher 要检验：残差是否可以帮助当前更新，却干扰下一套方向的选择？

#### 方法推导与设计取舍

**公式与参数。** 刷新时分别取得 \(\overline G=\langle G_i\rangle\)、\(\overline E=\langle E_i\rangle\)，将传输目标与基底目标拆开：

$$
\widehat G=\overline G+0.1\overline E,\quad E_i^+=0,\quad
U^+=\mathrm{Dictionary}_{12r}(\overline G+\beta\overline E),\qquad \beta=0.
$$

N005 相当于 β=0.1，本节点保持释放 α=0.1，只取消基底目标中的残差。为得到两个独立平均量，刷新需要原始梯度和残差两个通道；普通评分和秩/刷新间隔不变。β=0.025 是局部诊断对照，不是另一个完成训练的候选。

刷新时分别平均原始梯度和残差，仍向优化器传出 mean(g)+0.1mean(e)，但只用 mean(g) 构造基底。普通步骤不变。分开两个通道需要额外刷新载荷，其成本只在刷新时支付。

#### 实验、反馈与后续行动

固定传出更新后，比较基底中的残差权重 0、0.025 和父方案的 0.1。两步诊断中，原始梯度基底在两组后续样本上优于父方案，0.025 没有一致优势。完整开发损失为 3.603465，比 N005 的历史值低约 0.018170，因此保留原始梯度基底，没有继续扫权重。

#### 选定方案与最终结果

后续语言损失为 3.729479，图像准确率为 75.12%，重新计时为 145.581/188.359 毫秒。该方法可行，但后续语言结果略差于父节点、图像结果相同，开发阶段的改善没有扩展为所有任务上的改善。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 分别检验基底目标的作用和释放量的作用，并检查裁剪是否改变释放量排序。

#### 诊断与证据

早期和较晚状态的交叉对照显示：固定传输时，刷新后的参数相同，但后续普通更新和损失会因基底不同而分化。完整残差释放在早期发生裁剪的状态较差，在后期未裁剪的状态较好；去掉早期裁剪后，排序也反转。

#### 结论与下一步问题

这些对照区分了两种作用：构造基底时使用的输入会影响后续更新，梯度裁剪则会改变传出残差的效果。下一步需要让这些差异经历完整压缩窗口，判断残差与优化器历史是否会抵消或放大它们。

### Engineer：改善实现效率

#### 优化机会

Engineer 继续针对普通步骤的通信调度、缓存和临时存储优化。

#### 尝试与比较

比较提前启动因子通信的暂存方案、较小范围的通信重叠，以及残差临时空间复用；沿用此前的基底精度缓存和依赖流完成方式。

#### 最终取舍

所保留方案的计时为 135.361/171.239 毫秒，低于优化前的 145.581/188.359 毫秒。不过两次测量的设备布局不同，约 7.02%/9.09% 的差值不能全部归因于实现修改。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N007/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N007/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N007/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N007/engineering_analysis_v1.md.txt)。

<a id="n008"></a>

## N008：减少残差对方向构造的直接影响

父节点：[N004](#n004)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N008.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can suppressing incoming EF in current range construction, while retaining its full coefficient delivery and continuous residual recurrence, improve rank8 warm-started PowerSGD quality without added communication?

N004 的残差同时参与方向估计和系数传输；整体去掉残差虽然让更新更接近未压缩结果，却损害局部损失。Researcher 因而尝试减弱残差对方向构造的影响，同时在传输系数中完整保留残差信息。

#### 方法推导与设计取舍

**公式与参数。** 只改变方向构造的输入，完整系数与残差仍针对 H：

$$
A_i=G_i+\alpha E_i,\quad P=\mathrm{orth}(\langle A_iQ\rangle),\quad
B_i=H_i^\top P,\quad Z_i=PB_i^\top,\quad E_i^+=H_i-Z_i.
$$

α=0→0.25，最终语言/计时秩 8、图像秩 64，\(Q_{\mathrm{seed}}^+=\langle B_i\rangle\)。α=0 也不等于完全去掉残差历史，因为 Q 来自使用完整 H 的上一轮系数。

构造左方向时使用 g+αe，计算右系数和更新残差时仍使用 H=g+e。最初 α=0，完全移除残差对当前方向构造的直接作用；但 warm start 右因子仍带有历史残差信息，因此这并非完全消除历史。

#### 实验、反馈与后续行动

α=0 的开发损失为 3.638774，未达到优于 N004 的预期。实际状态的几何对照显示 α=0.25 可以保留约 95% 的原始梯度覆盖，同时恢复约 92% 的全残差方向方案对 H 的覆盖。研究者据此测试 α=0.25，开发损失为 3.626971，低于 α=0 和历史父节点。

#### 选定方案与最终结果

保留四分之一残差权重。后续语言损失为 3.606377，图像准确率为 75.44%；重新计时 136.433/178.058 毫秒，满足预设成本范围。小幅历史开发损失改善提供选择依据，但还不足以证明稳定优于父方案。

### Analyzer：检查解释是否成立

#### 需要区分的解释

减弱残差对方向构造的影响后，对新梯度和补偿输入 H 的近似精度发生了取舍。要判断这能否解释质量改善，需要分别改变方向构造和系数计算中的残差，并检查不同样本上的结果。

#### 诊断与证据

在选定方案保存的训练状态上，诊断也观察到同样的取舍：更好地表示原始梯度，并不一定更好地表示加入残差后的输入。固定四分之一权重的方向后，保留系数中的残差在保存批次的探针上有利，在另外的训练探针上却不利；它也持续降低与未压缩更新的接近程度。

#### 结论与下一步问题

这说明残差在方向构造和系数计算中可以产生不同影响，不能统称为“残差总有利”或“历史残差选出的方向有害”。下一步需要让各方案分别继续训练，积累自己的残差和优化器状态，再比较学习效果。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查右因子归约与残差工作的串行等待。

#### 尝试与比较

先重叠通信，再调整完成通知；随后比较输入批量处理和存储回写方案。后两者整体结果较差，没有保留。

#### 最终取舍

保留重叠与完成通知，计时为 135.466/171.446 毫秒。与优化前的比较跨设备布局；同一工程测量设备上的对照更明确支持 FP32 改善，BF16 的测量范围有重叠。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N008/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N008/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N008/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N008/engineering_analysis_v1.md.txt)。

<a id="n009"></a>

## N009：把左右投影分配到相邻步骤

父节点：[N006](#n006)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N009.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can alternating current-input left and right projections replace N006 two-stage range refresh plus cached-left reuse with one factor collective every step, retaining contracted quality and improving four-GPU full-cycle efficiency?

N006 的刷新步骤仍做两次因子通信。Researcher 提出把一次完整幂迭代拆到相邻训练步骤：本步只传一个因子，下步用它作为另一侧投影的初值，进一步减少通信阶段。

#### 方法推导与设计取舍

**公式与参数。** 完整压缩周期为

$$
[\mathcal L(Q),\mathcal R(P)],\qquad
E_i^+=H_i-Z_i\quad\text{每步更新}.
$$

两步分别通信 n×r 与 m×r 因子，周期载荷 r(n+m)，每步只做一次因子归约。语言/计时 r=12→16，图像 r=64。相对 N006 的 r(n+2m)，字节减少取决于长宽比和最终秩；还有未压缩的大张量，不能把因子节省比例直接当成总通信节省。

偶数步用共享右方向计算左系数，奇数步用共享左方向计算右系数；每步只做一次因子归约和一次正交化。局部未传出部分持续进入残差。跨步骤追踪可能替代同一步的第二次投影，但也会增加表示滞后。

#### 实验、反馈与后续行动

秩 12 时，warm start 对 H 的重建优于 cold start，但仍明显差于完整两阶段投影；开发损失 3.692502 未通过要求。研究者按预先考虑的容量修正改为秩 16，损失降至 3.663931，开发计时为 131.720/166.932 毫秒。增秩换回了质量，也消耗了预期的增量速度优势。

#### 选定方案与最终结果

保留秩 16。后续语言损失 3.705653、图像准确率 75.30% 均满足要求；重新计时 129.510/164.762 毫秒。相对未压缩参考更快，但未达到比 N006 两种精度都快至少 3% 的原目标。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 要判断，沿用历史因子和保留残差是否有助于降低更新后的损失；同时检查，因子消息变小是否足以解释完整步骤的耗时变化。

#### 诊断与证据

两个语言任务的选定状态上，沿用历史因子、保留残差都降低了已保存样本上的即时损失。但在 AdamW 中，损失更低的方案，其参数更新反而可能更偏离未压缩方案。通信量核算还显示，开发模型因子元素减少约 8.43%，计入未压缩的大张量后，总消息仅减少约 0.254%。

#### 结论与下一步问题

由此，减少通信阶段与减少字节数必须分开讨论。剩余问题是，沿用历史因子和保留残差能否在新的样本批次上持续降低损失；大体量未压缩层也成为 N010、N015 的后续目标。

### Engineer：改善实现效率

#### 优化机会

Engineer 针对完成同步与因子通信、局部误差反馈之间的调度优化。

#### 尝试与比较

缩小同步范围，并让通信与残差重建重叠；另试存储复用和批量补偿，完整步骤结果不佳。

#### 最终取舍

保留前两项，计时为 123.575/154.569 毫秒。单独完成通知在匹配设备上的对照支持改善，但组合方案与研究版本的差值还混入设备布局变化，额外通信重叠的独立贡献尚不明确。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N009/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N009/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N009/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N009/engineering_analysis_v1.md.txt)。

<a id="n010"></a>

## N010：把低秩压缩扩展到语言模型输出层

父节点：[N009](#n009)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N010.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can extending the one-factor alternating projection to the previously dense language output head reduce complete-cycle cost while retaining the fixed quality gates?

N009 的大部分通信仍来自未压缩的嵌入和输出层。Researcher 先选择输出层，试图削减这项下限，同时让嵌入层和主体模型的处理保持原样。

#### 方法推导与设计取舍

**公式与参数。** 主体沿用 N009 的 \(\mathcal L/\mathcal R\)，仅输出层增加可压缩资格：

$$
r(W)=\begin{cases}128\to256,&W\text{ 为 lm\_head 且通过压缩收益条件},\\16,&W\text{ 为原语言主体可压缩矩阵}.\end{cases}
$$

嵌入层仍完整通信；是否压缩还要求原实现的 dense-to-factor 比值大于 2。因而冻结的任务映射在 60M 输出层会回退完整通信，不应把它解释为实际完成了低秩输出层迁移实验。两种秩候选都没有通过开发质量要求。

输出层采用秩 128 的左右交替投影和连续误差反馈，主体仍用秩 16。输出层的梯度矩阵行数远大于列数，可能需要更高的秩才能准确表示；对这些因子做正交化的成本，也可能抵消通信节省；因此消息量减少只是动机，不能替代完整计时。

#### 实验、反馈与后续行动

秩 128 的开发损失为 3.681127，超过 3.671556 的要求。相同输入的最佳低秩对照显示，秩 256 可以显著降低输出层表示误差，于是研究者提高容量；开发损失降至 3.672459，仍未通过要求，也未达到预期至少 0.012 的改善。

#### 选定方案与最终结果

没有选出合格候选。秩 256 的计时为 124.158/159.173 毫秒，模型估计的通信量减少约 40–44%，这些成本结果仍有价值，但不能替代质量要求，因此没有后续任务评估。

### Analyzer：检查解释是否成立

#### 需要区分的解释

增秩没有完全恢复质量，可能不只是容量不足，还可能是历史方向没有追上当前输入，或输出层的 AdamW 对投影特别敏感。

#### 诊断与证据

在两个训练终点保存的状态上，沿用历史因子初始化方向，比重新随机初始化更准确地重建了输入，但仍明显不如同样秩数下能够得到的最佳表示。

在输出层这个行数远大于列数的矩阵上，cold start 下的投影会引发较大的 AdamW 参数更新。抑制一阶动量后，这一现象仍然存在；在参数舍入前检查，也能观察到它。此外，重建误差更小的方案，其实际参数更新有时反而离未压缩方案更远。

#### 结论与下一步问题

下一步需要检验：保持秩数不变、让投影方向更接近当前输入的最佳低秩表示，能否降低新数据上的损失。现有证据否定了本次秩 128→256 的质量恢复预期，但没有证明输出层压缩普遍不可行。

### Engineer：改善实现效率

#### 优化机会

本节点没有选出通过开发质量要求的候选，未开展独立工程优化。

#### 尝试与比较

没有工程候选比较记录。

#### 最终取舍

保留研究阶段的质量与计时结果，没有进一步选定工程版本。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N010/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N010/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N010/research_analysis_v1.md.txt)。

<a id="n011"></a>

## N011：以全坐标四位量化替代低秩表示

父节点：[N000](#n000)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N011.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can blockwise packed 4-bit quantization with continuous local EF replace subspace selection, cover the language head/embedding, preserve fixed quality, and reduce full-step cost?

低秩路线在方向限制和大张量通信之间反复权衡。Researcher 从 Root 另开路线，直接量化所有坐标，包括此前未压缩的输出层与嵌入层，让每个方向都有传输机会。

#### 方法推导与设计取舍

**公式与参数。** 每 128 坐标块 h 计算 \(s=\max|h|/7\)，全部坐标使用公共 \(Q_s\)：

$$
Z_i=Q_{s(H_i)}(H_i),\qquad E_i^+=\operatorname{FP32}(H_i-Z_i).
$$

每包 \(128\times4+32=544\) bits，即 68 字节。各设备使用自己的尺度和编码，通过字节 AllGather 后按设备顺序 FP32 解码平均，再转回梯度精度；不能直接归约不同尺度下的整数。语言前 1000 步、图像前 4000 步完整通信，之后包括输出层、嵌入、向量和卷积坐标。

每 128 个 H 坐标共享一个 FP32 缩放值，按最大绝对值除以 7，把数值舍入到 −7 至 7 并编码为四位。每包为 64 字节系数加 4 字节缩放，各设备交换压缩包后解码平均；真实局部量化误差存入 FP32 残差。全坐标覆盖避免低秩截断，但较大异常值可能使一整块的刻度变粗。

#### 实验、反馈与后续行动

完成开发训练后损失为 3.496008，与未压缩参考 3.496720 接近；开发计时为 134.854/145.655 毫秒。事先固定的后续样本上，全模型加权局部误差约 3.11%，低于 5% 的预测，但输出层约为 6.0–6.5%，因此不能把全模型平均解释成所有层都低误差。

#### 选定方案与最终结果

保留块级四位量化。三项任务均通过质量要求，后续标准计时相对未压缩参考约为 BF16 1.133 倍、FP32 1.607 倍速度；实际图像训练仍较慢。这也说明它相对 Root 更快不必来自更少字节，去掉分解和评分同样可能重要。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 要检验误差反馈是否带来任务相关收益，而不是只保证累计梯度的代数关系。

#### 诊断与证据

在两个语言终点固定模型和优化器，比较保留与去掉输入残差。保留残差略微降低另一批样本的损失，但原始梯度误差和实际参数更新距离都更差；对照没有触发梯度裁剪。

#### 结论与下一步问题

这些结果说明，在全坐标量化中，保留残差也能影响更新后的损失，但还不能解释完整训练质量。下一步应从同一个状态出发，让保留残差和去掉残差的两个分支分别继续训练，检查这点微小的损失改善能否持续。

### Engineer：改善实现效率

#### 优化机会

Engineer 关注大规模字节包的编码、通信和解码能否形成流水。

#### 尝试与比较

按完整量化块和对齐边界切分消息，并调整通信完成通知，使后续计算衔接；比较不同对齐与切分方式对两种精度的影响。

#### 最终取舍

保留按块对齐的流水方案，完整步骤为 130.525/142.281 毫秒，整体速度指标较研究版本提高约 2.67%。不同精度、测量波动和设备布局限制了对单个实现因素的归因。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N011/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N011/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N011/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N011/engineering_analysis_v1.md.txt)。

<a id="n012"></a>

## N012：偶尔补做一次完整投影，尝试恢复较低秩的质量

父节点：[N009](#n009)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N012.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can an occasional current-input two-stage correction recover rank12 alternating-projection quality while preserving lower complete-cycle cost than the selected rank16 parent?

N009 的秩 12 交替投影没有通过质量要求，而同状态的两阶段投影能捕获更多输入信息。Researcher 因而问：是否可以偶尔补做第二阶段，让较窄因子恢复足够质量，同时保留大部分单次通信步骤？

#### 方法推导与设计取舍

**公式与参数。** 每四步的操作为

$$
[\mathcal C_L,\mathcal R,\mathcal L,\mathcal R],\qquad r_{\mathrm{language,timing}}=12,\quad r_{\mathrm{vision}}=64.
$$

第一步产生 \(E_i^+=(I-PP^\top)H_i\)。若下一步仍使用同一 P，在理想正交算术下 \(P^\top E_i^+=0\)，因此刚留下的残差不能经下一次 \(\mathcal R\) 立即传出。这是后续诊断的具体依据；有限精度和优化器响应另行测量。每四步五次因子归约，残差不清零。

每四步的第一步执行完整左右两阶段投影，另三步沿用 N009 的交替单因子投影，残差始终连续保留。语言秩降回 12，平均每步 1.25 次因子归约。它在 N006 的频繁更新与 N009 的纯交替之间增加了一个中间点，但额外捕获能量未必对学习有用。

#### 实验、反馈与后续行动

一次完整开发训练得到损失 3.657534，通过要求，低于历史秩 12 纯交替方案的 3.692502。开发计时为 134.436/169.041 毫秒，没有达到比选定秩 16 父方案两种精度都快至少 2% 的预期。研究者因此保留质量恢复结果，也保留成本预测未实现的结论。

#### 选定方案与最终结果

选定周期 4 的校正。后续语言损失为 3.684570，图像准确率为 75.40%，重新计时为 130.881/167.684 毫秒。结果增加了一个质量合格的秩 12 方案，但尚未建立更好的质量与成本组合。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 注意到校正后的残差与刚构造的左方向正交，而下一步恰好再次使用同一左方向。这可能让上一轮新留下的残差无法立即进入传输，并使“补做校正”的效果依赖步骤顺序。

#### 诊断与证据

在两个语言终点恢复相同状态，诊断确认下一次右投影几乎不传出这部分残差，较后的普通步骤才重新释放较多信息。进一步比较实际更新时，即使残差造成的梯度差异很小，也能引发明显的 Muon 参数增量差异；完全相同输入的重复对照一致，差异在参数舍入前已出现。

#### 结论与下一步问题

因此，需要分别考察投影保留了多少当前输入、残差要等到哪一步才能传出，以及优化器如何响应微小的梯度差异。理想算术下，残差与投影方向正交，并不足以证明这部分残差对实际学习没有影响。N013 将据此调整因子的使用顺序。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查普通步骤和校正步骤的通信完成与局部重建之间是否存在可消除的等待。

#### 尝试与比较

采用依赖计算流的完成通知，并在两类步骤上重叠归约、局部重建和误差反馈；后续方案没有显示更好的完整步骤结果。

#### 最终取舍

保留该组合，计时降至 123.604/155.646 毫秒，匹配设备上的观测改善约为 5.56%/7.18%。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N012/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N012/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N012/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N012/engineering_analysis_v1.md.txt)。

<a id="n013"></a>

## N013：让新因子先被使用，再被覆盖

父节点：[N012](#n012)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N013.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Does using the newly corrected right factor on the next minibatch remove the post-correction residual-delivery delay and improve rank12 quality at comparable complete-cycle cost?

N012 的校正产生了新右因子，但紧接着的右投影仍沿用左方向，既延迟了残差传输，也可能在使用新右因子前将它覆盖。Researcher 首先尝试交换校正后的投影顺序。

#### 方法推导与设计取舍

**公式与参数。** 第一版改变校正后顺序，第二版交替校正朝向：

$$
\text{第一版周期4}: [\mathcal C_L,\mathcal L,\mathcal R,\mathcal L],
$$
$$
\text{选定版周期8}: [\mathcal C_L,\mathcal L,\mathcal R,\mathcal L,
\mathcal C_R,\mathcal R,\mathcal L,\mathcal R].
$$

最终仍每四步一次校正，八步十次因子归约，理想因子元素量 5r(n+m)；语言/计时秩 12、图像声明秩 64。区别在于每个新因子在被下一次同侧计算覆盖前先参与另一侧投影。图像实际执行范围的问题见本节结果，不由声明参数代替。

第一版在左校正后立即执行左投影，使用刚得到的右因子。这样解除当前边界的残差传输限制，却把重复同一侧的问题移动到下一次校正之前。第二版进一步让校正方向交替，形成八步循环：左校正、左、右、左、右校正、右、左、右，使每个新因子在被覆盖前都参与下一次计算。

#### 实验、反馈与后续行动

第一版开发损失为 3.667464，虽然合格，却差于 N012；早期短序列探针的优势到八步时反转。研究者据此没有直接增秩，而是修正因子使用顺序。第二版损失降至 3.661016，计时从第一版的 131.837/169.320 降为 128.254/164.388 毫秒，但仍未达到优于父节点损失 3.657534 的预期。

#### 选定方案与最终结果

保留第二版，因为它在本节点两种候选之间同时改善了开发质量和成本。后续语言质量通过，标准计时相对未压缩参考约快 1.306 倍。图像任务记录的数值虽通过要求，但实际运行的是原有低秩基底压缩器，因此不作为本方案的图像迁移证据。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 需要区分：收益是否来自提前传出残差，还是改变左右方向历史及数值响应；还需确认，调整操作顺序后，原先两个步骤边界上几乎无法传出的残差是否能够传出。

#### 诊断与证据

在实际语言模型状态上，第一版只改变了问题出现的时机：某一步几乎无法传出前一步残差的现象，移到了下一次校正处。第二版在两个语言模型终点都避免了这一限制。但第一版早期探针优势在抑制对应残差后仍存在，说明该优势不能单独归因于更早传出残差。

#### 结论与下一步问题

改进因子调度是可验证的机制变化，但它如何影响独立数据上的长期损失仍未解决。后续应固定其他历史因素，单独控制残差是否进入校正方向构造；本方案的图像适用性也仍待直接评估。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查左右两种校正及普通步骤是否都可以共享更高效的通信调度。

#### 尝试与比较

为这些路径加入计算流完成通知和归约与残差计算重叠，再比较批量操作版本；后者的完整步骤更慢。

#### 最终取舍

保留首个组合，计时为 123.703/155.124 毫秒，低于研究版本的 127.365/164.051 毫秒。设备布局变化限制了对全部差值的代码归因。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N013/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N013/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N013/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N013/engineering_analysis_v1.md.txt)。

<a id="n014"></a>

## N014：按固定轮次覆盖全部坐标

父节点：[N000](#n000)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N014.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can an index-free common cyclic coordinate sparsifier with bounded four-update delivery and FP32 error feedback preserve fixed-gate quality while reducing full-step cost?

低秩表示有方向限制，全坐标量化又需要编码和解码。Researcher 从 Root 探索更简单的方案：每步只传四分之一坐标，但四步内固定覆盖全部位置，以免某些坐标长期没有传输机会。

#### 方法推导与设计取舍

**公式与参数。** 组 b 的选中位置由固定散列和相位决定：

$$
j_{b,t}=4b+((\operatorname{hash}(b\oplus1243)+t)\bmod4),\qquad
Z_{i,j}=\mathbf1[j=j_{b,t}]\operatorname{cast}_{\mathrm{native}}(H_{i,j}).
$$

所有设备共享支持，归约选中原精度数值而不传索引，局部残差包括选中值转换精度丢掉的部分。密度 1/4、周期 4；固定单位输入在稳态选中时可传出累积值 4，但这只是输入累计关系，不是 AdamW 更新等价。

每四个坐标分为一组，用共享的固定散列和步数决定本轮传哪个位置。所有设备选相同支持集，只需归约原精度数值，不传索引；未传部分保存在 FP32 残差中。固定输入下，后续选中值会包含积累的信息，但相同累计消息并不意味着优化器得到相同更新。

#### 实验、反馈与后续行动

开发训练损失为 3.605408，通过质量要求；计时为 109.195/135.806 毫秒，支持低成本预期。研究者没有增加密度，保留四步覆盖规则进入后续任务，以检验开发结果能否迁移。

#### 选定方案与最终结果

后续语言损失约为 3.804387，比未压缩参考高约 6.10%，超过允许的 5%；图像准确率 75.62% 则通过要求。标准计时仍更快，但完整质量目标没有实现。这成为后续按数值重要性选择坐标的动机之一。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 关注“总量最终会补回”是否掩盖传输时间的影响。即使四步传出的梯度总和相同，AdamW 的动量和归一化也可能对脉冲式输入敏感。

#### 诊断与证据

固定真实 AdamW 历史，把四步总消息严格保持相同，只改变它们在时间上的分布。实际 BF16 参数增量的相对差异达到 0.452107，且未触发裁剪。虽然脉冲增大平方输入能量，已存储二阶矩在该晚期状态的相对变化仅约 9.70×10⁻⁶，不能把全部差异解释为二阶矩立即膨胀。

#### 结论与下一步问题

诊断说明传输时序本身足以改变更新，但还未测定这一差异对独立样本损失的影响。开发通过和迁移失败共同限制了四步覆盖所能保证的实际效果。

### Engineer：改善实现效率

#### 优化机会

本节点未开展独立工程优化。

#### 尝试与比较

没有工程候选比较记录；研究阶段已经记录固定轮转协议的完整步骤成本。

#### 最终取舍

保留较快计时与语言迁移失败两项结果，没有后续工程版本。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N014/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N014/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N014/research_analysis_v1.md.txt)。

<a id="n015"></a>

## N015：对大块未压缩层量化，主体保留低秩投影

父节点：[N009](#n009)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N015.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can layer-selective block4 EF quantization remove the dense-exclusion communication floor of alternating low-rank projections while preserving the fixed quality gate?

N009 的未压缩大层限制了通信收益，N010 又显示输出层低秩化在增秩后仍未过质量要求；N011 的全坐标量化则接近未压缩质量。Researcher 因而把不同表示分配给不同层。

#### 方法推导与设计取舍

**公式与参数。** 沿用父方案对张量的分类：适合低秩压缩的矩阵使用投影，其余张量按大小决定是否量化：

$$
Z_i(W)=\begin{cases}
\mathcal L/\mathcal R\text{ 的局部重建},&W\text{ 为原可压缩矩阵},\\
Q_4(H_i(W)),&W\text{ 原先完整通信且 }|W|\ge4096,\\
G_i(W),&\text{其余完整通信张量}.
\end{cases}
$$

Q₄ 是 N011 的 128 坐标/68 字节量化器。使用低秩投影的主体矩阵保留原精度残差，使用量化的张量另存 FP32 残差；语言/计时秩 16、图像秩 64，低秩调度周期 2。不同通信对象重新打包会改变浮点归约顺序，因此“局部公式不变”不等于整条训练逐位相同。

原先适合低秩投影的主体矩阵沿用 N009；此前被排除、且至少有 4096 个坐标的大张量改用块级四位量化和独立 FP32 残差，小张量保持完整通信。这样避免输出层与嵌入层的低秩方向限制，但增加了量化包交换和两类通信衔接的成本。

#### 实验、反馈与后续行动

实际大张量诊断的局部量化误差约为 1.36–1.67%。开发损失为 3.662915，接近历史 N009 的 3.663931。计时为 128.514/148.916 毫秒；模型估计的通信量减少超过 30%，但 BF16 未达到比父节点至少快 3% 的预测，说明字节收益没有等比例变为完整步骤收益。

#### 选定方案与最终结果

保留混合方案。后续语言损失为 3.704097，图像记录准确率为 75.06%，标准计时为 126.652/151.033 毫秒。它提供了质量合格的混合表示点，但尚未证明优于全坐标量化。

### Analyzer：检查解释是否成立

#### 需要区分的解释

N015 对大层使用量化，对主体矩阵使用低秩投影。Analyzer 要检验：这种组合是否确实有助于学习？另一种可能是，大层量化对损失影响很小，而主体低秩投影仍是使损失变差的主要因素。

#### 诊断与证据

Analyzer 从相同的训练状态出发，分别改变大层和主体矩阵的压缩方式，比较实际参数更新，并在另一批样本上测量更新后的损失。大层量化引起的损失变化较小，而且在不同条件下有时改善、有时恶化。相比之下，主体低秩压缩对即时损失的不利影响明显更大。大层中的残差虽然让参数更新进一步偏离未压缩方案，但对损失的影响同样没有统一方向。

#### 结论与下一步问题

这些结果说明，两种压缩方式可以在所测条件下组合使用，却还不能说明两者相互配合提高了学习效果。后续研究据此把重点转向主体矩阵。通信量估算还提示，量化消息需要在设备之间复制，设备数增加会提高这部分成本，因此四设备上的结果不能直接推广到任意设备规模。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查两种通信方式衔接时的完成等待。

#### 尝试与比较

尝试更精确的完成通知，并对其他计算与存储重排进行局部和完整模型比较；后续原型没有形成可保留的优势。

#### 最终取舍

保留完成通知调整，计时为 124.197/141.677 毫秒。两种精度的观测耗时均降低，但设备变化及 BF16 波动限制了对代码收益大小的判断。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N015/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N015/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N015/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N015/engineering_analysis_v1.md.txt)。

<a id="n016"></a>

## N016：直接选择重要坐标

父节点：[N000](#n000)。

在基线之外，N016 尝试用结构化稀疏代替低秩基底：保留四分之一坐标，但让当前输入决定传哪些位置。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N016.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can magnitude-selected structured coordinate sparsification with compact worker-local support and continuous FP32 error feedback retain fixed-gate quality while reducing four-GPU full-step cost?

N016 开始时，研究者已有两个不理想的结果：低秩基线能保住训练质量，但完整步骤比不压缩更慢；按固定顺序轮流传输四分之一坐标的 N014，在更换语言模型和优化器后未达到质量要求。另一个全坐标 4-bit 方案 N011 则已表现可用。这些观察促使研究者尝试一种不依赖低秩基底、又根据当前数值选择传输位置的表示。

它[当时登记的问题](raw/notes/nodes/N016/spec.md.txt)可以译为：**按幅值选择坐标，结合紧凑的位置编码和持续的误差反馈，能否在满足质量要求的同时降低四设备训练的完整步骤成本？** 这个问题已经包含了一个候选方案。随后要检验的具体假设是：在同样只传四分之一坐标时，按幅值选择比固定轮换遗漏的信息更少；用两位表示组内位置，又能避免完整索引的传输成本。

因此，N016 的起点是对已有结果提出一种替代设计，而不是已经查明 N014 失败的原因。“固定轮换可能传出小值、漏掉大值”是支持新设计的局部误差推理；这种差异是否足以改善训练质量，才是实验需要回答的部分。

#### 方法推导与设计取舍

**公式与参数。** 对每个四坐标组 B，

$$
j_B^*=\arg\max_{j\in B}|H_{i,j}|,\quad
Z_{i,j}=\begin{cases}\operatorname{cast}_{\mathrm{native}}(H_{i,j}),&j=j_B^*,\\0,&\text{其余}.\end{cases}
$$

不考虑选中值舍入时，误差为 \(\sum_{j\ne j_B^*}H_{i,j}^2\)，该选择使组内误差最小，且至少保留四分之一平方能量。每组用 2 bits 编码位置；128 坐标有 32 个选中值，消息包由 8 字节的位置编码和 32 个原精度值组成，BF16/FP32 分别为 72/136 字节。各设备独立选位置，采用 AllGather；误差反馈始终使用 FP32；传输位置由当前幅值决定，不按固定周期轮转。

方法选择有两层考虑。第一层是“怎样选”：若一组只能保留一个坐标，其余位置重建为零，那么遗漏平方误差就是未选坐标的平方和。在暂不考虑数值舍入时，选择绝对值最大的一个会留下最多能量，也就最小化这一组的遗漏误差。第二层是“怎样便宜地告诉其他设备选了谁”：把连续四个坐标固定为一组，组内位置只需两位，不必进行全局排序或为每个值传输完整索引。这两点均写在[第一次尝试的方法与机制解释](raw/notes/nodes/N016/research.json)中。

由此，N016 从 H=g+e 的每四个坐标中选择绝对值最大的一个。这里把过去未传出的残差 e 加回新梯度 g，再参与选择，使之前遗漏的信息也有机会被传输；残差还会保留选中值转换数值精度时丢掉的部分。选中值保留原有浮点精度，位置用两位编码，各设备交换消息、重建并求平均。这样既绕开基底维护，也把待检验的核心变化集中在选择位置上。

#### 实验、反馈与后续行动

研究者把诊断拆成两个问题：实现是否真的传出了指定位置，以及按幅值选是否比固定轮换留下更多信息。首先用构造输入检查位置编码、解码和残差更新；再对同一份补偿输入比较幅值选择与固定位置选择，避免把输入不同造成的误差变化算成方法收益。初始计划还明确保留另一种可能：即使单步保留能量更多，长期的坐标传输顺序和优化器历史仍可能更重要。

在第 1001 步和第 4000 步保存的模型状态上，研究者用上一批训练样本重新计算输入，测得幅值选择的相对重建平方误差约为 0.409761 和 0.377384，而固定位置的四种相位平均约为 0.750001。这项诊断比较的是已保存状态上的重建结果。

#### 选定方案与最终结果

开发任务的验证损失为 3.509804；更换语言模型和优化器后的损失为 3.614892，图像准确率为 75.10%。固定输入下的比较支持按幅值选择能够减少遗漏误差。这给研究者提供了一条可继续改进的稀疏通信路线。后续固定四设备计时为 141.450/182.163 毫秒，低于未压缩参考的 153.403/232.346 毫秒。质量和标准化效率结果使该方法成为下一轮低精度编码的起点。

### Analyzer：检查解释是否成立

#### 需要区分的解释

单纯与固定位置比较，会同时改变数值选择和多个设备合起来覆盖的位置数量。Analyzer 需要区分：收益来自传出了较大的值，还是仅仅来自覆盖更多不同位置？

#### 诊断与证据

Analyzer 发现，比较固定位置与幅值选择时还混入一个因素：不同设备各自选择大值，会使它们合起来覆盖更多坐标。为检查收益是否只是覆盖更多位置，Analyzer把各设备选中的位置在每个四坐标组内共同平移，保持设备之间的覆盖数量和重叠关系，再比较一次参数更新后的独立样本损失。在两个 Muon 状态和一个 AdamW 状态下，18 次比较都偏向原来的幅值选择。这进一步支持了数值大小信息本身的价值。完整对照见[位置平移实验与结果](raw/notes/nodes/N016/research_analysis_v1.md.txt)。

#### 结论与下一步问题

位置平移对照支持幅值信息本身的局部价值。然而，在 Muon 状态上，幅值选择的验证损失更低，参数更新却并不更接近未压缩更新；在 AdamW 状态上，更新接近程度的排序又不同。下一步要让原选择规则与位置干预分别继续训练，观察优势是否在各自积累残差和优化器历史后仍然存在。

### Engineer：改善实现效率

#### 优化机会

阶段测量显示，BF16 梯度消息的编码、交换和解码约耗时 4.280、40.560、3.821 毫秒。Engineer 一方面考虑通信组织，另一方面检查解码工作能否更紧凑地分组执行。

#### 尝试与比较

测试了通信流水线、向量化和分组解码等方案。分组解码有局部性能收益；其他方案没有提供足够的完整步骤收益，因此没有继续保留。

#### 最终取舍

最终保留分组解码，完整步骤测得 136.748/181.124 毫秒，相对原实现为较小改善。由于两次测量使用的设备组不同且重复区间有重叠，局部解码收益比完整步骤差值更有把握。传输数值本身的成本仍然存在，为 N019 降低数值精度提供了动机。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N016/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N016/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N016/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N016/engineering_analysis_v1.md.txt)。

<a id="n017"></a>

## N017：将方形主体矩阵改为全坐标量化

父节点：[N015](#n015)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N017.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can shape-selective coordinate coverage on square body matrices improve N015 language quality while retaining useful low-rank savings on elongated matrices under the four-GPU protocol?

N015 的独立诊断把较大的局部损失代价指向主体低秩投影。Researcher 选择方形主体矩阵作为下一步扩大坐标覆盖的对象，让细长矩阵继续保留较省通信的低秩表示。形状只是预先选定的分组规则，并非已知的梯度频谱结论。

#### 方法推导与设计取舍

**公式与参数。** 在 N015 的量化集合上追加方阵条件：

$$
\mathcal Q=\mathcal Q_{\mathrm{N015}}\cup\{W:n(W)=m(W),\ |W|\ge4096\},\qquad
Z_i(W)=Q_4(H_i(W)),\ W\in\mathcal Q.
$$

其余合格细长矩阵继续 \(\mathcal L/\mathcal R\)，语言秩 16、图像秩 64。卷积先按输出通道×剩余维度判断形状；该图像网络没有触发新增方阵条件的张量，因此，不同网络中实际使用低秩投影和量化的张量比例可能不同。

至少 4096 个坐标的方阵加入块级四位量化，和原大层一起使用完整坐标覆盖与 FP32 残差；细长矩阵继续左右交替投影。该设计试图保留低秩节省，同时避免方阵的方向截断，代价是更多量化包与编解码工作。

#### 实验、反馈与后续行动

同一训练输入上的方阵量化局部平方误差约为 0.015000，而最佳秩 16 表示约为 0.279414；两者需要传输的字节数不同，因此这项比较只说明各自能够多准确地表示这份输入，不是相同通信预算下的比较。开发损失为 3.536072，比历史 N015 低 0.126843，超过预期至少 0.02 的改善。开发计时 136.180/144.388 毫秒，BF16 超出相对父节点 5% 的成本目标。

#### 选定方案与最终结果

保留按形状分配表示的方案，后续质量任务通过，标准计时为 135.382/144.534 毫秒。图像模型没有张量满足新增的方阵条件，所以图像任务通过质量要求，只说明整套压缩实现可以运行，不能直接验证“把方阵改用量化”这项改动的贡献。

### Analyzer：检查解释是否成立

#### 需要区分的解释

方阵覆盖改善之后，细长矩阵是否仍遗漏对学习有用的信息？Analyzer 还要分开“去掉投影”与“同时去掉历史残差”的作用。

#### 诊断与证据

对细长矩阵不再压缩，直接传输其原始梯度，在 12 次探针比较中均改善损失；保留补偿输入 H、仅去掉投影的六次比较也都改善损失。后一组只去掉了投影，仍然保留残差信息，因此更直接说明投影遗漏会影响损失。有些对照虽然降低了损失，参数更新却更偏离未压缩方案；终点对照也没有触发裁剪。

#### 结论与下一步问题

这些对照表明，细长矩阵中被低秩投影遗漏的信息值得进一步研究。下一步应检查：额外传出这些信息后，恢复正常压缩步骤，收益是否仍能保留。单次诊断中的完整传输尚不是已验证成本的部署方案；N020 据此尝试间歇性传输残差。

### Engineer：改善实现效率

#### 优化机会

Engineer 关注混合方案中多个量化输入的编码启动与批处理成本。

#### 尝试与比较

比较批量编码及后续批量解码方案；编码批处理改善完整步骤，最后的解码批处理却退化。

#### 最终取舍

保留编码批处理，匹配硬件上的计时降至 124.054/140.647 毫秒，较优化前降低约 8.37%/2.69%。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N017/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N017/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N017/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N017/engineering_analysis_v1.md.txt)。

<a id="n018"></a>

## N018：用轮换领头设备选择共同支持集

父节点：[N000](#n000)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N018.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can leader-coordinated structured magnitude support preserve quality while replacing worker-replicated sparse AllGather with support Broadcast plus value AllReduce?

N016 的各设备独立选坐标需要交换并重建各自消息。Researcher 提出由一个设备选择所有设备共同使用的位置，转而广播支持集并归约数值，以减少消息复制和解码。

#### 方法推导与设计取舍

**公式与参数。** 步骤 t 的领头设备为 \(\ell_t=t\bmod W\)，由它决定

$$
S_t=S_{1:4}(H_{\ell_t}),\quad v_i=\operatorname{cast}_{\mathrm{native}}(P_{S_t}H_i),\quad
Z_i=\operatorname{scatter}_{S_t}(v_i),\quad E_i^+=H_i-Z_i.
$$

广播 Sₜ 后归约各设备的 vᵢ，再放回共同位置；W=4 时领头周期为 4。位置编码约占 d/16 字节，还需传输 d/4 个原精度值。在领头设备自己的输入上，每组选最大值能保留较多能量，但不能保证这些位置也保留了全局平均输入的同等能量。

每步轮换一个领头设备，由它从 H 的每四个坐标中选最大幅值位置，并广播紧凑索引。所有设备传出自己在这些位置上的数值，遗漏存入本地残差。共同位置使数值可以直接归约，但领头设备认为重要的坐标未必适合全局平均输入。

#### 实验、反馈与后续行动

开发损失为 3.580281，通过要求，计时 116.484/141.575 毫秒。原先预测共同支持能保留至少一半全局输入能量，但终点各领头设备仅保留约 42.29–48.47%；其全局重建误差也大于各设备独立选位置。研究者保留这个反例，依据完成的质量和成本结果进入后续评估。

#### 选定方案与最终结果

后续图像质量通过，语言迁移却未通过要求；标准计时整体仍约为未压缩参考的 1.468 倍速度。因此共同支持协议有成本价值，但本次完整质量目标没有实现。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 要区分共同支持本身的容量限制，和领头设备选得不够好；同时检查残差作用是否受阶段和诊断数据影响。

#### 诊断与证据

在相同共享密度下，用全局信息选择最优位置作为诊断对照，新样本上的 24 次领头设备比较全部改善损失，说明领头选择确有局部代价。抑制输入残差则在早期新样本上有利、后期有害，虽始终让更新更接近未压缩结果，损失排序仍不同。

#### 结论与下一步问题

下一步要让更好的共同选择与原选择分别积累自己的历史，判断选择差距是否造成迁移质量损失。全局最优对照只是诊断，尚未提供同样低成本的实现。

### Engineer：改善实现效率

#### 优化机会

本节点没有独立工程优化记录。

#### 尝试与比较

没有工程候选比较；已有计时来自研究方案本身。

#### 最终取舍

保留标准计时收益和迁移质量失败，没有后续工程版本。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N018/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N018/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N018/research_analysis_v1.md.txt)。

<a id="n019"></a>

## N019：位置选择不变，压低数值精度

父节点：[N016](#n016)。

N019 沿用 N016 的幅值选择与残差更新，集中检验选中值是否需要保留原有浮点精度。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N019.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can quantizing only the magnitude-selected values with tightly local scales preserve the sparse parent quality while reducing its worker-packet transport cost?

N019 的初始说明引用了一项具体性能测量：N016 处理一批 BF16 梯度时，编码、交换消息、解码分别约耗时 4.280、40.560、3.821 毫秒。交换消息因此成为值得尝试削减的成本。同时，N016 的训练质量已经可用，之前的全坐标 4-bit 方案也提供了低精度表示的经验。研究者选择保留 N016 的位置选择，只检验选中值是否真的需要原有的浮点精度。

它最初提出的解释是：若主要误差已经来自没有传输的坐标，那么给选中值引入少量量化误差，可能换来较大的通信节省。注意，这在 N019 开始时是待检验的假设；“量化误差确实远小于遗漏误差”是本轮诊断得到的结果。动机和这一预测分别保存在[初始方案](raw/notes/nodes/N019/spec.md.txt)及[第一次尝试的机制解释](raw/notes/nodes/N019/research.json)中。

#### 方法推导与设计取舍

**公式与参数。** 支持仍为 \(S=S_{1:4}(h)\)，但选中值改为四位：

$$
s=\frac{\max_{j\in S}|h_j|}{7},\qquad Z_j=\mathbf1[j\in S]Q_s(h)_j,\qquad
B=32\times2+32\times4+32=224\text{ bits}=28\text{ bytes}.
$$

每 128 输入的 32 个选中值共用尺度；因为所有四坐标组的最大值都被选中，这个最大值也等于整个 128 坐标块的最大值。误差分解为

$$
\|h-Z\|_2^2=\underbrace{\sum_{j\notin S}h_j^2}_{\text{遗漏}}+
\underbrace{\sum_{j\in S}(h_j-Q_s(h)_j)^2}_{\text{量化}}.
$$

它解释了为何必须比较“降低数值精度新增多少误差”和“原本遗漏多少误差”，而不是仅看四位量化是否精确。

N019 因而保持“每四个坐标选一个”，只改变选中值的表示。每 32 个选中值共用一个 FP32 缩放因子，将数值编码为有符号的 4-bit 系数。解码后，将稀疏选择和量化共同造成的误差一起存入残差。

每 128 个输入坐标的消息由原来的 72 字节（BF16）或 136 字节（FP32）降为 28 字节。局部共用缩放因子是为了让一个异常大值对量化精度的影响限制在较小范围内；用同一个残差记录稀疏和量化共同丢掉的信息，则使两种误差都能在后续步骤补回。

#### 实验、反馈与后续行动

为检验这个解释，研究者安排在同一份输入、同一组选中位置上，只替换选中值的精度，并分别计算未选坐标的遗漏误差和选中值新增的量化误差。若后者反而占主导，或者完整步骤没有因消息变小而加快，预想的精度—通信取舍就不成立。

Researcher 在相同输入和选中位置上比较原精度与 4-bit 编码，完成 4000 步开发训练并检查训练结束时的误差分解。

开发验证损失为 3.509574，与 N016 接近；后续语言任务损失为 3.620144，图像准确率为 74.98%。在训练结束状态的两个输入切片中，量化误差约占输入能量的 0.7842% 和 1.0797%，遗漏误差则为 37.4557% 和 28.5521%。这回答了最初的精度假设：本次额外量化带来的误差确实只占较小部分。

#### 选定方案与最终结果

成本预测也需要单独检查。开发计时为 111.702/123.493 毫秒，相对记录中 N016 的 141.450/182.163 毫秒分别降低约 21.03% 和 32.21%，超过预期的 5% 降幅。研究者因而保留低精度方案，把下一轮的主要问题转向仍然很大的遗漏误差。具体测量和停止理由见[本轮选择记录](raw/notes/nodes/N019/research.json)。

因此选定 4-bit 方案，并把后续研究的重心转向仍然较大的遗漏误差。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Researcher 测得量化误差较小，但较小的消息差异是否也意味着较小的模型更新影响？Analyzer 还需要检查，完全消除遗漏是否会一致改善损失。

#### 诊断与证据

Analyzer 在刚开始压缩及两个语言任务结束状态上恢复同样的模型和优化器，比较原浮点精度、4-bit 精度以及直接提供完整补偿输入 H 的单步更新。原精度与 4-bit 之间的实际参数更新差异约为 20–32%，但更新后的损失差异较小，没有一种精度始终更好。直接提供完整 H 的方案，也会在某些训练阶段降低损失、在其他阶段增大损失。

#### 结论与下一步问题

这表明“量化误差小”并不等于“参数更新几乎不变”。同时，每组保留最大值意味着每 128 坐标的最大值没有改变，不能把结果解释成相对于同样 128 坐标范围的全坐标量化拥有更小缩放因子。下一步需要让原精度和 4-bit 两条训练过程独立积累残差和支持位置，检查小的即时损失差异是否持续。

### Engineer：改善实现效率

#### 优化机会

Engineer 将优化目标放在解码后按设备数求平均的算术开销，并同时筛选编码器变体。

#### 尝试与比较

当设备数是二的幂时，用保持相同浮点结果的倒数缩放替代除法。局部对照支持解码开销下降；测试过的编码器改动没有有效收益，因而恢复原编码器。

#### 最终取舍

最终保留解码算术优化。完整步骤时间从 111.549/121.400 毫秒变为 109.395/117.374 毫秒。局部解码收益得到支持，但它不能解释完整步骤差值的全部来源。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N019/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N019/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N019/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N019/engineering_analysis_v1.md.txt)。

<a id="n020"></a>

## N020：周期性传出低秩投影遗漏的残差

父节点：[N017](#n017)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N020.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can a periodic quantized escape channel for elongated projection residuals improve N017 learning while amortizing full-coordinate communication over four updates?

N017 的诊断显示，细长矩阵投影之外的补偿信息在局部对学习有用。Researcher 没有把这些矩阵全部改成每步完整量化，而是尝试每四步开放一次额外通道，分摊传输成本。

#### 方法推导与设计取舍

**公式与参数。** 细长矩阵先按 N017 得到本地低秩重建 Lᵢ 和原精度残差 Rᵢ；当 t mod 4=3 时启用额外通道：

$$
R_i=\operatorname{cast}_{\mathrm{native}}(H_i-L_i),\quad
Z_i^{\mathrm{escape}}=Q_4(R_i),\quad
\widehat G=\widehat G_{\mathrm{lowrank}}+\operatorname{cast}_{\mathrm{native}}\langle Z_i^{\mathrm{escape}}\rangle,
$$
$$
E_i^+=\begin{cases}
\operatorname{cast}_{\mathrm{native}}(R_i-Z_i^{\mathrm{escape}}),&t\bmod4=3,\\R_i,&\text{其余}.
\end{cases}
$$

Q₄ 临时编码时不再次注入旧量化残差，否则会重复计入；唯一长期保存的细长矩阵残差就是上式 E。方阵和大层仍使用原来的量化方式。额外传输每四步发生一次，平均每步每坐标增加 4.25/4 bits（未计设备间复制及消息末尾补齐的开销）；原有因子通信仍然需要执行。

沿用 N017 按矩阵形状选择量化或低秩压缩的规则，以及左右交替投影的顺序，在指定步骤把局部投影遗漏 R 再做块级四位量化，交换并加到原低秩输出上。只有这次量化仍未传出的部分留下作为新残差，不能重复注入已传出的信息。方向因子的更新保持原样，额外通道固定落在右投影阶段。

#### 实验、反馈与后续行动

保存状态的对照显示，量化后的残差在转换回原精度前只剩原残差平方能量的约 2.12%，超过预期至少去除 80%。完成开发训练后损失为 3.503881，比历史 N017 低 0.032191，超过预期至少 0.015；计时为 136.187/149.006 毫秒，满足允许的额外成本。

#### 选定方案与最终结果

保留每四步一次的通道。后续质量任务均通过，标准计时相对未压缩参考为 BF16 约 1.136 倍、FP32 约 1.515 倍速度。开发质量改善和成本范围支持方案可行，但没有单独证明完整训练收益由这条通道造成。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 进一步问：传出一次遗漏信息的收益是否只维持一步，还是会在后续投影和下一次残差释放后仍保留？

#### 诊断与证据

分别从早期和终点保存的状态分出两条训练分支。其中一条只省略一次原定的残差传输，其他操作不变；随后两条分支都继续执行普通更新和两次后续残差传输。四组比较中，省略那次传输的分支，在另一批样本上持续表现出更高的损失。各次比较均未触发裁剪，重复执行也得到相同结果。新输入上按实际原精度计算，首次残差能量仍减少约 97.7–97.8%。

#### 结论与下一步问题

这些结果不仅显示重建误差减少，也显示损失改善在接下来的若干步中仍然存在。不过，所有分支都从 N020 已经训练出的状态出发。下一步应保持额外传输量相同，分别在相邻的左投影和右投影步骤传出残差，检验当前选择的传输时机是否关键。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查额外残差编码引入的临时空间和清零写入成本。

#### 尝试与比较

用临时视图复用残差存储，并让编码器显式处理零初始误差，避免额外清零流量；通过局部包和计算结果对照再测完整步骤。

#### 最终取舍

保留组合方案，计时为 129.876/147.456 毫秒。临时空间减少有直接证据，但设备差异和计时波动限制了全部完整步骤收益的归因。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N020/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N020/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N020/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N020/engineering_analysis_v1.md.txt)。

<a id="n021"></a>

## N021：合并选择名额，让重要坐标竞争

父节点：[N019](#n019)。

N019 的误差分解把问题指向未传出的坐标。N021 检验固定四坐标分组是否迫使传输名额花在较小的值上。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N021.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Does relaxing one-of-four selection to two-of-eight at unchanged selected-value count and identical quantization scales convert reduced omission error into better quality at tolerable complete-step cost?

这个想法有明确的实验前记录。N021 的[初始方案](raw/notes/nodes/N021/spec.md.txt)引用了 N019 的诊断：同状态比较中，量化误差只有遗漏误差的约 1.16–3.78%。研究者据此把注意力从“选中的值还够不够精确”移向“为什么这些值被漏掉”，提出固定的四坐标分组可能限制了选择。

#### 方法推导与设计取舍

**公式与参数。** 把两个相邻的四选一配额合并：

$$
S=S_{2:8}(h),\qquad Z=P_SQ_s(h),\qquad s=\max|h|/7.
$$

密度仍为 1/4。原设计附件中的例子 h=[10,9,0,0,1,0,0,0]，旧规则选中 10、1，保留数值的平方和为 101；新规则选中 10、9，平方和为 181。这个构造解释了配额浪费的可能性，实际频率由真实输入诊断检验。位置改用每个选中值 3 bits，每 128 个输入坐标的位置编码占 12 字节，量化系数占 16 字节、scale 占 4 字节，整个消息包共 32 字节。

推导从现有规则出发：每四个坐标必须选一个，所以一组里第二重要的值，即使比相邻组所有值都大，也不能占用相邻组的名额。研究者在[当时写下的推导与构造例子](raw/diagnostics/N021-research-N021/attachments/n021-cpu-checks/support-family-derivation.md.txt)中使用 `[10, 9, 0, 0, 1, 0, 0, 0]`：原规则分别选中 10 和 1，保留的平方和为 101；合并两组后可以选 10 和 9，平方和为 181。两种方法都传两个值，差别来自名额能否跨过原来的组边界。这是用于说明限制的构造输入，真实训练中是否经常出现足够大的收益，还需要后面的诊断。

N021 将相邻两组合并，改为每八个坐标选两个。保留比例仍为 25%，数值精度、缩放范围和残差更新方式也不变，但名额可以集中到同一半组。代价是位置编码更长，每 128 个坐标的消息从 28 增至 32 字节。

#### 实验、反馈与后续行动

这个设计还有一个便于检验的性质：原规则允许的任意选择，在合并规则下仍然允许；而且两种规则都保留每个缩放区间的最大值，可以使用相同缩放因子。因此，比较时可以固定输入、数值精度、缩放和保留数量，只考察允许选择的位置范围。研究者在最初计划中预期，一个预先选定的训练结束时探针应显示至少 5% 的遗漏误差改善；否则这种名额限制可能并不重要。

研究者检查编码与多设备计算后，完成了 1000 步加 3000 步的训练，并在固定输入上与原规则比较。各设备压缩后再解码的平方误差降低约 11.08–14.75%；把各设备结果平均后，误差降低约 11.16–15.85%。开发损失为 3.506375，后续语言任务损失为 3.605812，图像准确率为 75.24%。

#### 选定方案与最终结果

开发损失 3.506375 比历史 N019 的 3.509574 低约 0.003199，达到原先至少下降 0.003 的预测。合并配额的收益足以支持保留方案，但消息从 28 增至 32 字节，标准化步骤耗时也有代价：后续 BF16/FP32 测量为 114.183/127.303 毫秒，而历史 N019 为 111.549/121.400 毫秒。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 要区分三个问题：真实输入上是否确实少遗漏了重要值，是否只是多个设备覆盖了更多位置，以及重建改善能否转化为即时损失改善。

#### 诊断与证据

在预先指定的探针上，后续分析重算得到遗漏误差下降 15.0935%，超过 5% 的预测；稀疏和量化合计的误差下降 14.4693%，实际多设备平均后的误差下降 14.8188%。各设备所选位置的并集却从约 62.5582% 略降至 62.5270%。这使解释更具体：收益来自相同名额被分配给了更合适的值，而非简单覆盖了更多不同位置。相关计算见[实验分析中的配额限制检验](raw/notes/nodes/N021/research_analysis_v1.md.txt)。

配额放宽的重建解释得到支持后，Analyzer又比较了两种规则各执行一次更新后的验证损失。六个比较中五个偏向合并配额，但刚开始压缩时有一个反例；这个反例尚未积累稀疏残差，也未触发梯度裁剪。因此，“历史残差或裁剪导致所有损失反向变化”的解释不足以覆盖结果。

#### 结论与下一步问题

六次比较中有五次降低了损失，说明合并名额在部分状态上有助于这一次更新；但那个反例表明，这种作用并不一致，也还不能说明长期收益。后续应从同一个压缩起点分出两条训练过程，分别积累残差和优化器状态。与此同时，N024 选择先解决配额扩大带来的位置编码成本。

### Engineer：改善实现效率

#### 优化机会

八坐标分组需要解码更复杂的位置组合。Engineer 检查如何把每组的输出分配给 GPU 线程，以减少解码开销。

#### 尝试与比较

最终将每个八坐标组拆成两个各负责四个坐标的线程，保留原编码器。配对的解码计时支持这一布局；其他编码及输出布局方案没有带来更好的取舍。

#### 最终取舍

完整步骤测得 111.303/121.914 毫秒，相对原实现 114.183/127.303 毫秒下降。局部解码收益有直接对照，但完整步骤差值仍只得到部分解释。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N021/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N021/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N021/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N021/engineering_analysis_v1.md.txt)。

<a id="n022"></a>

## N022：用共享历史预测补充稀疏消息

父节点：[N019](#n019)。

从 N019 分支，N022 保留四选一的稀疏修正，改变未显式传输位置的重建值：尝试用共同预测代替零。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N022.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can a distortion-guarded shared dense predictor turn worker-local sparse four-bit messages into higher-fidelity gradient delivery at unchanged correction density, preserving fixed quality with tolerable complete-step cost?

N022 的[初始方案说明](raw/notes/nodes/N022/spec.md.txt)明确引用了 N019 的误差分解：两个输入切片中，遗漏误差约占补偿输入能量的 37.46% 和 28.55%，量化误差只占 0.78% 和 1.08%。这些结果表明，继续精细编码已经选中的值，触及的只是较小部分误差。研究者因此提出改变“接收端没有收到的位置默认恢复成什么”：原方法恢复成零，能否用各设备共同知道的历史信息恢复出一个更合理的值？

如果所有训练设备都能根据过去的平均梯度，预测当前梯度的一部分，那么这部分信息就不必重复传输。设备只需发送实际输入相对预测的差值，接收端再加回共同预测。

#### 方法推导与设计取舍

**公式与参数。** 设 C 为 N019 式四位稀疏重建，p 是所有设备同步维护的 FP32 预测向量，每 128 坐标比较

$$
z_{i,0}=C(H_i),\qquad z_{i,1}=p+C(H_i-p),\qquad
Z_i=\mathrm{Guard}_{H_i}(z_{i,0},z_{i,1}).
$$

聚合后在转换回原梯度精度之前更新共享预测：

$$
\overline Z=\langle Z_i\rangle,\qquad p^+=0.9p+0.1\overline Z,\qquad
E_i^+=H_i-Z_i,\quad p_0=0.
$$

各设备通过包内标志说明是否使用预测；解码者已有同一 p，无需传完整预测向量。包从 28 增至 32 字节，额外持久状态为每坐标 4 字节的 p。p 预测的是共享重建历史，不是另做一次未压缩梯度通信得到的真值。

研究者为每批通信数据维护一个共享预测向量 p，使用之前恢复的平均梯度作指数移动平均：新预测为旧预测的 0.9 倍，加上本次平均梯度的 0.1 倍。所有设备都能执行相同更新，因此拥有相同的预测。

使用共享预测而不是各设备独立预测，是为了让接收端能重建其他设备的消息：大家都从已经解码的同一平均梯度更新 p，就不必另传一个完整预测向量。最初的[机制说明](raw/notes/nodes/N022/research.json)也列出了几个可能使想法失败的原因：误差反馈或许已经利用了大部分有用历史，共同信号可能很弱，预测还可能过时。

针对这些可能性，编码器同时构造两个候选：直接压缩 H=g+e，或压缩 H-p 再加回 p。每 128 个坐标比较实际解码后的平方误差，只有使用预测严格更好时才选它。

两种候选都沿用 N019 的每四个选一个和 4-bit 数值表示。用于标记模式的字段使消息从 28 增至 32 字节，预测向量还增加了每坐标 4 字节存储。因此，这项改进需要用重建收益来抵偿额外的计算、存储和通信成本。

#### 实验、反馈与后续行动

研究者预期，至少 10% 的数据块会选择预测模式，设备内重建平方误差至少下降 5%。开发验证损失目标为不超过 3.51，并希望比历史 N019 下降至少 0.003；完整步骤耗时允许最多增加 20%。

为区分这些解释，初始实验计划要求在同一个已保存状态上，用同一份 H 和 p 比较三种情况：直接编码、始终使用预测、逐块择优。前两者检验预测本身是否有用，第三者检验选择规则能否过滤不合适的预测；另外检查不同设备的 p 是否一致，以及 p 初始为零时是否退化为原方法。

这些目标区分了“预测是否被使用”和“预测贡献是否足够大”。即使大量数据块选择预测，每块只有极小改善，也可能不值得付出额外成本。

Researcher 完成 4000 步训练后，先使用每设备 16 个样本，在两段新选取的验证数据上检查预测效果。

约 35.52% 和 35.72% 的数据块选择了预测模式，超过 10% 的目标。然而，设备内重建平方误差只下降 0.7114% 和 0.6704%，远低于预期的 5%。

研究者提出两个竞争解释：一是诊断批量只有正式训练的八分之一，局部梯度噪声太大，淹没了可预测的共同成分；二是预测本身太弱或已经过时。追加实验前写下的计划明确了区分方式：保持模型、残差和预测向量不变，把每设备样本数从 16 增至 128，并使用两段新固定的验证数据。若主要是批量噪声，预测的相对能量及重建收益应增加；若仍然很弱，尤其始终使用预测仍有害，则更支持第二种解释。

扩大批量后，约 32.917% 和 33.244% 的数据块选择预测，重建误差下降 1.3527% 和 1.3566%。收益有所增加，但仍未达到原来的 5% 目标。

一个额外对照始终使用预测，不允许退回直接编码，结果误差反而增加约 1.3406% 和 1.2838%。因此，逐块比较确实避免了一些错误选择，但预测向量本身提供的信息有限。

相关材料：[扩大批量的理由与计划](raw/diagnostics/N022-research-N022/attachments/n022-development-reflection/fullbatch-rationale.txt)、[两种批量下的完整结果](raw/diagnostics/N022-research-N022/attachments/n022-development-reflection/development-reflection.md.txt)。

#### 选定方案与最终结果

在较大批量的实验中，预测向量的平方范数只有补偿输入 H 的约 0.85–0.89%，两者的余弦相似度还略为负值。这与“预测能补上一大块共同信号”的直觉不符。

不过，H 同时包含新梯度和以前积累的残差。预测与 H 不一致，可能来自当前梯度本身难以预测，也可能来自残差和坐标选择的历史。研究者因此把这几种解释留给后续对照。

开发验证损失为 3.508933，达到 3.51 的要求，但比历史 N019 仅低约 0.00064，没有达到下降 0.003 的目标。开发步骤耗时为 121.041/127.727 毫秒，也比历史 N019 更慢。

研究者没有继续搜索预测的平滑系数，而是选定这一已完成训练的方案，检查换模型和任务后的效果。停止理由是：训练质量可用，但较强的收益预期没有得到支持；当前证据未指出平滑系数应如何调整，因此保留方案进行后续任务评估，而不继续搜索系数。

更换语言模型和优化器后，验证损失为 3.613419；图像任务准确率为 76.28%。重新测量的完整步骤耗时为 122.917/128.476 毫秒。这些结果补充了算法在其他任务上的表现，但没有消除预测收益较小和额外开销的问题。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Researcher 观察到预测活跃却收益很小。Analyzer 要进一步区分：预测本身不适合新梯度，还是历史残差掩盖了它的作用；以及保存样本上的效果是否能迁移到新输入。

#### 诊断与证据

后续分析具体检验了“预测其实适合新梯度，只是被历史残差干扰”的解释。Analyzer分别计算 p 与新梯度 g、残差 e 的方向相似度，并只在压缩计算中移除输入残差，保持已经训练出的模型和预测向量不变。130M 模型上，p 与两批新验证梯度的余弦相似度仍为 −0.0395/−0.0387；移除残差后，重建收益只从约 1.33–1.36% 增至 1.62–1.66%。这排除了在这些输入上存在一个被残差完全掩盖的强预测收益。

Analyzer还发现，使用保存的训练样本时，预测与新梯度的方向相似度为正；换成新验证样本后，这种关系变弱。为检查是否只在熟悉的输入上有用，Analyzer 分别用训练样本和新验证样本执行单次更新，再在另一半样本上测损失。前一组都偏向使用预测，后一组出现一个反例。因此，后续需要研究的是预测收益对输入和训练历史的依赖，而不是仅看模式启用比例。上述拆分和对照见[后续诊断结果](raw/notes/nodes/N022/research_analysis_v1.md.txt)。

#### 结论与下一步问题

还需要让使用预测和不使用预测的训练分支独立积累历史，比较初期和后期的新样本损失。图像任务也留下独立问题：最终准确率较高，但新验证输入上的预测重建收益只有约 0.124–0.143%，不能据此确定准确率提升来自预测。应在相同图像训练起点分支比较，并控制随机数据增强及模型运行状态。

### Engineer：改善实现效率

#### 优化机会

预测方案增加了状态读写和双候选编码。Engineer 在保持预测与选择规则不变的前提下，先检查解码平均中的可削减算术开销。

#### 尝试与比较

对二的幂设备数使用保持相同计算结果的倒数缩放，局部对照支持 FP32 解码节省。另两个解码变体虽保持计算结果一致，但更慢，因而放弃。

#### 最终取舍

保留倒数缩放，完整步骤测得 118.660/126.001 毫秒，原实现为 122.917/128.476 毫秒。优化减少了一部分实现成本，但没有改变预测本身重建收益偏小的科学结论。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N022/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N022/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N022/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N022/engineering_analysis_v1.md.txt)。

<a id="n023"></a>

## N023：在四坐标内选择坐标或 Hadamard 原子

父节点：[N019](#n019)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N023.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can data-dependent choice between coordinate and four-coordinate orthogonal atoms reduce omission at one coefficient per four inputs, and improve quality with a bounded support-bit and complete-step cost premium?

N019 的主要误差来自遗漏坐标。Researcher 提出另一条路线：不增加每四坐标传输一个系数的数量，而是允许这个系数表示某种跨坐标共同模式，从而覆盖原来单坐标无法表达的输入。

#### 方法推导与设计取舍

**公式与参数。** 每个四坐标组有八种可选方向。四个标准基向量各自只表示一个坐标；另外四个 Hadamard 方向用不同的正负组合，同时表示四个坐标。每个方向称为一个 atom（原子），这些可选方向合称 dictionary（字典）：

$$
\mathcal D=\{e_1,e_2,e_3,e_4,\tfrac12(1,1,1,1),\tfrac12(1,-1,1,-1),\tfrac12(1,1,-1,-1),\tfrac12(1,-1,-1,1)\}.
$$

对每个 d 计算 \(a_d=Q_s(d^\top h)\)，解码候选为 \(z_d=a_dd\)，选实际残差最小者，平局用登记的字典顺序。尺度来自原 128 坐标最大值，不对每个方向重新放宽范围。128 输入有 32 个三位原子编号与 32 个四位系数，加尺度后为 \(96+128+32=256\) bits。与 N027 的区别是每组只选一个原子，组长为 4。

每组提供四个坐标方向和四个归一化 Hadamard 方向，后者分别表示不同正负组合。对每个候选按父方案缩放量化，再比较真实解码后的残差平方和，选择最小者，平局优先原方案。方向编号增加后，每 128 输入的包由 28 增至 32 字节；因此几何收益需要与增加的载荷及搜索计算一起评估。

#### 实验、反馈与后续行动

开发中期局部误差下降约 28.44–28.75%，终点新输入下降约 32.74–33.28%，约 46.2% 的组选择 Hadamard 原子。强制只用 Hadamard 却更差，支持保留选择机制；与同为 32 字节的 N021 比较仍有明显几何收益。开发损失 3.504785，计时 126.051/132.938 毫秒，满足原定质量与 20% 成本范围。

#### 选定方案与最终结果

保留按重建误差选择方向的方案。后续语言损失为 3.600809，图像准确率为 75.72%，重新计时 125.565/130.728 毫秒。相比历史 N019，质量端点较好但步骤更慢；合成高斯输入上也出现重建收益，因此还存在另一种解释：收益可能只是来自多了几种可选方向，并不要求 Hadamard 方向特别适合真实梯度。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 要区分特殊梯度方向与 Hadamard 模式的匹配，以及仅仅多了可选表示的普遍作用，并检验几何改善是否对应损失改善。

#### 诊断与证据

方向扰动对照显示，开发原始梯度存在一定方向匹配，迁移输入却没有同样结果；残差的方向匹配也不直接预测 H 的匹配。六次实际单步更新中重建都改善，损失五次改善、一次变差，裁剪未触发且重复结果一致。

#### 结论与下一步问题

增加可选方向确实能更准确地表示所测输入，但是否降低更新后的损失，取决于输入和训练状态。后续应从共同压缩起点让坐标与自适应表示分别训练，积累各自残差和优化器历史。

### Engineer：改善实现效率

#### 优化机会

Engineer 针对反复执行的高精度残差评分和解码缩放优化。

#### 尝试与比较

采用保持结果的 FP64 乘加评分及二次幂缩放，检查包、残差和分支选择一致；分组与展开的其他方案没有明显收益。

#### 最终取舍

保留组合，计时为 120.506/123.168 毫秒。单独评分优化在匹配设备上改善约 2.65%/1.37%；组合计时跨设备布局，不能把更大的总差值全部归因于解码运算。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N023/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N023/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N023/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N023/engineering_analysis_v1.md.txt)。

<a id="n024"></a>

## N024：用组合编码扩大选择范围

父节点：[N021](#n021)。

N021 表明合并配额有价值，但增加了通信字节数。N024 结合选择范围与位置编码，尝试在同样 32 字节内再扩大配额。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N024.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can combinatorial support coding make a larger local sparsity quota improve the quality-cost tradeoff without increasing the parent packet size?

N024 的问题承接了 N021 的两项结果：扩大选择范围确实减少了误差，但消息也从 28 增至 32 字节。研究者在[最初的方案说明](raw/notes/nodes/N024/spec.md.txt)中提出，下一步应同时处理表示能力和位置编码成本：能否再次放宽名额限制，却不再增加传输量？

#### 方法推导与设计取舍

**公式与参数。** 支持改为 \(S_{4:16}\)，值仍为共同尺度的四位量化：

$$
Z=P_{S_{4:16}(h)}Q_s(h),\qquad \binom{16}{4}=1820<2^{11}.
$$

将组内递增位置 \(0\le p_1<\cdots<p_4<16\) 编为组合排名 \(\sum_{j=1}^{4}\binom{p_j}{j}\)。八组支持 88 bits、系数 128 bits、尺度 32 bits，再留 8 bits 填充，共 256 bits。等字节比较的关键是位置编码更紧凑，而不是忽略更大分组的索引代价。

具体想法仍是合并配额，但这次同时利用位置顺序中的冗余。接收端只需知道选中了哪四个位置，不需要知道这四个位置以什么顺序被选出来。先把位置排序，再给每种集合一个编号，可以少传一些位置位数。这一推导已经出现在[第一次尝试的机制解释](raw/notes/nodes/N024/research.json)中。

N024 因而把每八个选两个扩大为每十六个选四个，并重新设计位置编码。十六个位置中选四个共有 1820 种组合，只需 11 bits 就能给每种组合编号；接收端查表即可还原位置。

#### 实验、反馈与后续行动

对于 128 个输入坐标，八组位置编号共占 11 字节，再加 1 字节填充、16 字节量化系数和 4 字节缩放因子，总量仍为 32 字节。这使研究者能够在不增加通信字节数的情况下检查更宽松的选择规则。初始计划据此提出两个相互独立的检验：一是固定输入、缩放和消息长度，检查重建误差是否至少下降 5%；二是实测完整步骤耗时，检查更复杂的位置选择和查表解码是否吃掉了等字节设计的好处。

在刚开始压缩和训练结束两个时刻，Researcher 使用事先选定的验证样本比较两种规则；输入、缩放因子和消息长度保持一致。

两个时刻的设备内重建平方误差分别降低 8.83694% 和 10.14640%，设备间平均后的误差降低 9.63508% 和 10.10720%。误差分解表明收益来自减少遗漏：选中值的量化误差反而略增，而且不同设备选中位置的并集也没有扩大。

#### 选定方案与最终结果

开发损失为 3.505398，后续语言任务损失为 3.603937，图像准确率为 75.66%。重建误差改善超过事先提出的 5% 目标；开发完整步骤计时为 119.865/122.632 毫秒，在预先允许的历史 N021 15% 开销范围内。研究者保留等字节的十六选四方案，留下它是否能持续改善学习的问题。

### Analyzer：检查解释是否成立

#### 需要区分的解释

设备内误差下降可能改变实际模型更新，但这种改变是否有利，需要在相同训练状态上直接比较更新后的损失。

#### 诊断与证据

Analyzer 区分了两个问题：名额放宽是否降低当前输入的误差，以及这种降低是否让下一次模型更新更有用。Analyzer恢复相同训练状态，让两种规则各执行一次参数更新，再比较独立样本上的验证损失。六次比较都出现重建改善，但损失结果各有三次偏向一方。重复对照结果一致，训练结束时的损失反向变化也未触发梯度裁剪，因而这些现象不能用比较过程不稳定或裁剪来解释。

#### 结论与下一步问题

六次比较中，放宽选择名额都减少了重建误差，但更新后的损失各有三次支持不同方案。因此，让坐标在更大的组内竞争名额，确实能更准确地表示这些输入，却没有一致改善这一次更新的效果。下一步应让两种选择规则分别继续训练，各自积累残差和优化器状态，再比较后续损失。N027 和 N033 随后分别探索表示方向与密度—精度选择；它们提供了新的表示方案，但没有完成上述分支继续训练的比较。

### Engineer：改善实现效率

#### 优化机会

1820 种位置组合需要查表解码。Engineer 提出，不同线程访问不同表项时，表的存放方式可能限制并行访问。

#### 尝试与比较

把内容不变的组合表从常量存储移到只读全局存储，保持每线程处理四坐标的布局。配对计时显示，较大输入的 BF16 解码中位耗时从约 2.13 毫秒降至 1.68 毫秒。另一个每线程处理两坐标的方案反而使 BF16 更慢，因此放弃。

#### 最终取舍

保留表存储位置的调整。完整步骤从 115.259/122.048 毫秒变为 111.847/120.274 毫秒，但设备组与计时波动限制了对全部差值的归因。这项表布局经验后来被后续方案参考。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N024/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N024/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N024/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N024/engineering_analysis_v1.md.txt)。

<a id="n025"></a>

## N025：用空余标志位为小分组选择更细刻度

父节点：[N024](#n024)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N025.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can padding-funded, distortion-guarded subgroup scales reduce N024 quantization error at equal support and bytes with practical quality and modest full-step cost?

N024 的支持编码留出一个字节，选中值仍共享 128 坐标的一套缩放。Researcher 注意到某个子组的大值会使其他子组刻度过粗，因而尝试利用这个空余字节改善数值精度，而不改变支持与通信量。

#### 方法推导与设计取舍

**公式与参数。** 保持 N024 的支持 S，每个 16 坐标组 b 在基础尺度与半尺度之间选择：

$$
\sigma_b\in\{s,s/2\},\quad
\sigma_b=\arg\min_{\sigma\in\{s,s/2\}}\sum_{j\in S_b}\bigl(h_j-Q_\sigma(h_j)\bigr)^2,
$$

比较采用真实 FP32 残差与登记的 FP64 累加，只有严格改善才选 s/2。八组选择位使用原填充字节，所有组仍由同一个基础尺度 s 派生。遗漏部分不变，所以系数量化误差的百分比降幅不能直接当成总误差降幅。

每个 16 坐标子组比较原缩放和一半缩放，保持已选中的四个位置不变；按实际解码残差严格改善才使用半尺度，平局保留原方案。八个选择位正好占一个字节。较小尺度可能更精细，也可能截断大值，所以不能无条件替换。

#### 实验、反馈与后续行动

开始压缩和终点时，选中值的量化误差分别减少 37.3897% 和 56.5022%，但包含遗漏后的总局部误差只减少 0.77725% 和 2.86994%。这超过了预期至少 1% 的系数误差改善，同时确认遗漏仍占主要部分。开发损失为 3.504787，计时 115.062/124.629 毫秒，满足质量与成本范围。

#### 选定方案与最终结果

保留逐组尺度选择。后续语言损失为 3.603391，图像准确率为 75.22%，研究版本重新计时约为 114.060/123.503 毫秒。它证明等字节精度改进可行，但历史开发损失约 0.000610 的差异不足以证明学习优越性。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 要看较小的总误差改善是否会被优化器放大，以及这种变化是否统一有利。

#### 诊断与证据

使用完整训练批量恢复三个状态，让原缩放与自适应缩放各执行一次更新。实际参数增量差异达 9.90–26.45%，六次探针损失中有两次反向，尽管重建更好；重复对照一致且未触发裁剪。

#### 结论与下一步问题

改变 scale 会明显改变实际参数更新，但更新后的损失并不总是更低。下一步应让原方案与自适应方案分别继续训练，各自更新残差和优化器状态，再检验量化误差减少能否带来长期质量收益。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查四坐标解码布局的写出和多设备平均计算。

#### 尝试与比较

向量化解码存储，保留对齐与尾部回退；对二次幂设备数复用相同倒数，避免重复计算。另一种编码线程分组没有保留。

#### 最终取舍

保留解码优化，整体速度指标从约 1.59067 提高至 1.64111。局部解码收益有配对证据，完整步骤比较跨设备布局，因此全部提升不能单独归因于代码。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N025/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N025/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N025/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N025/engineering_analysis_v1.md.txt)。

<a id="n026"></a>

## N026：把用于选块的随机摘要也用于重建

父节点：[N000](#n000)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N026.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can recycling globally reduced selector sketches into dense current-step projections make coordinated block sparsification preserve quality at useful four-GPU cost?

如果要求所有设备选中相同的数据块，就需要先交换信息，判断哪些块更重要。N026 为此用少量随机投影值概括每块输入，称为 sketch。Researcher 从 Root 另开路线，提出：既然已经传输了这些 sketch，能否同时用它们重建一部分梯度，而不只是用于给块排序？

#### 方法推导与设计取舍

**公式与参数。** 把 bucket 分成 64 坐标块，取归一化 Hadamard 基底中四个方向 \(Q_t\in\mathbb R^{64\times4}\)，每 16 步轮换覆盖全部方向。块 b 的摘要及选择为

$$
a_{i,b}=Q_t^\top h_{i,b},\quad \overline a_b=\langle a_{i,b}\rangle,\quad
\mathcal B=\operatorname{Top}_{\lceil B/4\rceil}\{\|\overline a_b\|_2^2\}.
$$

选中块完整归约，未选块使用已传摘要重建：

$$
\widehat g_b=\begin{cases}\langle\operatorname{cast}_{\mathrm{native}}h_{i,b}\rangle,&b\in\mathcal B,\\Q_t\overline a_b,&b\notin\mathcal B.\end{cases}
$$

本地残差分别减去本地完整值或 \(Q_tQ_t^\top h_{i,b}\)。固定支持时，理想全局 SSE 相对“丢弃摘要”的减少量是未选块 \(\sum_{b\notin\mathcal B}\|Q_t^\top\overline h_b\|^2\)；它来自利用同一消息，不需要额外通信，但不能推出优化器损失单调改善。

每 64 坐标用带固定符号的 Hadamard 基底中的四个方向形成摘要，先归约摘要并按全局能量选择四分之一块，再完整传出这些块。未选块保留摘要对应的投影重建，而非全部置零；选中块用完整结果覆盖。16 步轮换覆盖整套方向，局部残差扣除真实已传信号。

#### 实验、反馈与后续行动

固定相同支持、摘要和消息量的对照确认，回收摘要降低了重建误差。开发损失为 3.515305，达到预期不超过 3.60；计时 146.996/174.415 毫秒。单次更新探索中出现“早期有利、终点有害”的损失排序，但研究者没有把它当成已确定机制。

#### 选定方案与最终结果

保留该方案，两项语言质量通过，后续计时相对未压缩参考为 BF16 约 1.052 倍、FP32 约 1.321 倍速度。图像准确率记录为 72.80%，低于要求；该项实际运行了另一种秩 4 的低秩基底压缩器，因此提交整体未满足质量要求，但这不能直接否定摘要回收方法的图像效果。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 要独立确认探索中的时间阶段解释，并检查收益是否受块选择准确性限制。

#### 诊断与证据

按事先固定的方案重新做对照后，最初四个探索性损失比较中，有三个变成了相反结果，而重建误差仍然减少。这削弱了“早期有帮助、后期有害”的统一解释。

使用精确的全局信息选择位置，仍能明显改善重建，说明当前选块方式还有改进空间。但把选块依据从总能量换成剩余误差后，额外的重建改善很小，损失也没有一致下降。

#### 结论与下一步问题

同支持、同字节的回收价值已得到支持，但长期学习因果效应尚未建立；需要让回收与丢弃摘要的分支分别更新残差、支持和优化器历史。

### Engineer：改善实现效率

#### 优化机会

本节点没有独立工程优化记录。

#### 尝试与比较

没有工程候选比较；研究计时已包含投影、选块及两次归约。

#### 最终取舍

保留语言质量、标准成本和适用任务范围的现有结论，没有后续工程版本。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N026/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N026/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N026/research_analysis_v1.md.txt)。

<a id="n027"></a>

## N027：在坐标与 Hadamard 表示之间选择

父节点：[N024](#n024)。

从 N024 分支，N027 保留十六选四的消息布局，检验另一套固定表示方向能否提供额外的可压缩结构。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N027.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can padding-funded groupwise coordinate/Hadamard basis selection improve pooled sparse reconstruction at equal bytes while preserving fixed-gate quality and useful complete-step efficiency?

N027 的[初始方案](raw/notes/nodes/N027/spec.md.txt)承接了 N024 的一个具体局限：它已经放宽了哪些坐标能被选中，却始终只能用原坐标表示输入。研究者把问题进一步收窄为，某些被遗漏的信息是否需要一组共同变化的坐标才能表达，以至于只选四个原坐标仍然不够？

有些梯度结构在原坐标中分散，却可能在变换后的少数方向上集中。此前另一条实验分支比较过坐标表示和 Hadamard 表示，发现两者可以互相补充，但当时的比较伴随消息字节数增加。

这不是仅凭变换的数学性质作出的选择：研究者在设计理由中明确引用了此前 N023 的坐标/Hadamard 对照，并结合另一条精度细化路线 N025 中遗漏仍占主导的结果，决定把下一步重点放在表示方向，而不是系数精度上。

N024 的编码中恰好留有一个填充字节，可容纳八个模式标记。这给 N027 提供了机会：在不增加通信字节数的情况下，为每组十六个坐标选择一套表示方向。

Hadamard 变换通过固定的加减组合，把原来的坐标换成另一组正交方向。接收端可以做逆变换恢复原坐标，因此不需要学习或传输新的基底。

#### 方法推导与设计取舍

**公式与参数。** 对 16 坐标组使用正交归一化矩阵 \(T=H_{16}/4\)，满足 \(T^\top T=I\)。在原坐标和变换坐标中分别选四个：

$$
z_0=P_{S_{4:16}(h)}Q_s(h),\qquad
z_1=T^\top P_{S_{4:16}(Th)}Q_s(Th),\qquad Z=\mathrm{Guard}_h(z_0,z_1).
$$

s 仍按原始 128 坐标 H 的最大绝对值除以 7 计算，不按变换后的最大系数重新计算；量化系数仍截断至 −7…7。八个组各用一位记录是否采用变换，这八位放入原有填充字节，消息包仍为 32 字节。

Hadamard 变换用四阶段 FP32 butterfly 实现，即逐层对成对数值做和差运算。比较两种候选时，先把变换后的候选逆变换回原坐标，再用 guard 比较实际重建残差。

第一种候选直接从十六个原坐标中选四个。第二种先做归一化 Hadamard 变换，再从十六个变换系数中选四个。两种候选使用相同的 4-bit 量化精度和原有缩放因子；超出表示范围的变换系数被截断。

编码器将两个候选都恢复到原坐标，比较实际 FP32 残差的平方和，选择误差更小的表示。相等时保留原坐标。八个模式标记放入原来空出的一个字节，每 128 个坐标的消息仍为 32 字节。

为什么要保留两种候选，而不把所有输入都变换？最初的机制说明把两套表示看成互补的选择范围：原坐标适合的输入仍可用原方法，只有变换后实际解码更好才切换。同时固定缩放因子和消息长度，是为了排除“只是给了更多编码字节或换了缩放精度”的解释。对应的诊断就在同一份输入上比较两种表示，并分别测量设备内误差、平均后的误差和实际步骤时间。见[初始方法与诊断计划](raw/notes/nodes/N027/research.json)。

原始预期是设备内重建平方误差至少下降 5%，开发验证损失不超过 3.51，完整步骤比未压缩参考更快，且相对历史 N024 的开销不超过 15%。研究者同时注意到，变换、两次坐标选择和误差比较都可能增加计算成本。

#### 实验、反馈与后续行动

Researcher 完成 4000 步开发训练，并在刚开始压缩和训练结束两个状态上进行比较。

在刚开始压缩和训练结束时，分别使用事先选定的验证样本，每设备 32 个样本，比较原坐标与自适应选择。

两个时刻的设备内重建平方误差分别下降 14.737577% 和 21.795674%，设备间平均后的误差下降 18.347604% 和 22.869166%。约 40.42% 和 45.18% 的分组选择了 Hadamard 表示。这支持了新增表示在部分输入上有用；但保留原坐标的分组中可能包含平局，仅凭模式比例还不能说明退回原坐标带来了多少实际收益，后面需要与始终变换的方案对照。

相关材料：[样本与比较方式的实验计划](raw/diagnostics/N027-research-N027/attachments/n027-basis-plan/locked-plan.md.txt)。

在看到刚开始压缩时的误差改善后、训练结束之前，研究者补写了单步更新计划。它预测两种方法会产生可测量的梯度和参数更新差异，但明确没有预测损失差值应朝哪个方向变化。因此，后面的损失反例用于限制重建收益的解释，并不是推翻一个原先登记的“损失必然改善”预测。

训练结束后，研究者按计划恢复两个时刻保存的模型、优化器、随机数和残差状态，让三种情况各执行一次更新：始终使用原坐标、自适应选择，以及重复一次完全相同的自适应选择。第三种情况用于检查比较过程本身是否稳定。

更新使用保存的最后一批训练样本，每设备 128 个；更新后，在另外两段固定的验证数据上测损失。这样可以直接检查压缩方式改变了什么参数更新，以及这次更新的即时效果。

| 保存状态 | 设备内 / 设备间平均后的重建误差降幅 | 参数更新的相对差异 | 自适应选择减去原坐标的两个验证损失差值 |
| --- | --- | --- | --- |
| 刚开始压缩 | 14.975714% / 21.804775% | 66.107799% | −0.000348781，+0.000262888 |
| 开发训练结束 | 16.625668% / 18.670884% | 77.461465% | +0.000294820，+0.000103275 |

损失差值为正表示原坐标更好。四次比较中，有三次偏向原坐标，尽管自适应选择的重建误差始终更小。重复分支的梯度、参数更新和损失完全一致，而且梯度裁剪没有触发。

这组实验说明，表示变化确实显著改变了参数更新，却没有统一改善即时损失。这里重放的是一个保存状态下的一批样本；若要判断长期学习效果，还需要让两种方法各自继续训练，积累自己的残差和优化器历史。

相关材料：[单次更新比较的计划](raw/diagnostics/N027-research-N027/attachments/n027-basis-update-plan/update-plan.md.txt)、[结果与当时的解释](raw/diagnostics/N027-research-N027/attachments/n027-basis-selection/selection-reflection.md.txt)。

#### 选定方案与最终结果

开发验证损失为 3.502991，达到 3.51 的目标；完整步骤耗时为 118.742/122.144 毫秒，也满足预先设定的成本要求。

研究者因此保留这次算法尝试。重建收益已有支持，完整训练也表现可行；单步损失实验则说明，不能用重建收益直接解释学习效果。这把后续问题转向独立训练历史的比较，而没有给出继续改变当前表示规则的明确依据。

随后在更换语言模型和优化器的任务上，验证损失为 3.598850；图像准确率为 75.00%。重新测量的步骤耗时为 115.402/123.669 毫秒。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Researcher 已测得重建收益和不一致的单步损失结果。Analyzer 进一步检查，这种收益来自固定变换本身、变换与原坐标之间的选择，还是量化截断与特定方向的影响。

#### 诊断与证据

后续分析先检查退回原坐标是否真的必要。如果变换通常更好，只是少量平局让原坐标被保留，那么始终使用变换也应得到接近的结果。实际在新验证输入上，始终变换使两个时刻的重建误差分别增加 23.42% 和 26.76%，而自适应选择分别降低 14.64% 和 24.74%。这直接表明选择机制避免了有实质代价的坏变换。

接着要区分：坏变换是方向不适合输入，还是原来的量化范围截断了变换后的大系数？Analyzer只移除变换系数的截断限制重新计算，发现自适应方案的误差降幅仅再增加约 0.23–0.30 个百分点，改善有限。因此，截断不能解释大部分差异。

另一个竞争解释是：收益不需要 Hadamard 方向与梯度有特殊对应，只要多一套表示就能获得大部分改善。Analyzer因此设置三个符号翻转与位置置换对照，改变变换方向相对输入的排列，同时保留原坐标备选、缩放和稀疏数量。刚开始压缩的新输入上，三个对照降低误差约 14.24–14.63%，接近原变换的 14.64%；在训练结束的新输入上，原变换降幅为 24.74%，对照为 15.32–15.72%；换成保存的训练批次，对照又优于原变换。结果支持“多一套表示”的普遍作用，也显示方向匹配有依赖输入的额外贡献。保存批次与新验证批次的样本数还不同，现有实验尚不能把排序变化单独归因于数据是否新鲜。相关对照见[表示方向与截断诊断](raw/notes/nodes/N027/research_analysis_v1.md.txt)。

#### 结论与下一步问题

方向优势依赖输入和状态。下一步需要在相同样本和缩放设置下，比较新梯度 g 与补偿输入 g+e，区分方向匹配与残差历史的贡献；长期学习价值则需要两种表示规则各自继续训练。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查压缩计算启动时的框架数据接口开销，以及 GPU 编码工作的分组方式。

#### 尝试与比较

后续优化减少了 CPU 向 GPU 提交压缩计算时的数据接口开销。第一次完整步骤测量看起来也比之前更快，但Engineer随后用未改动的代码重测，得到的速度反而更好。

同时试过每组使用不同数量 GPU 线程束的编码布局，但局部变化不足以带来完整步骤层面的有意义收益。

#### 最终取舍

这个对照表明，先前完整步骤的改善不足以归因于代码修改，最终保留原实现。与单步损失实验类似，Engineer通过追加对照修正了一个容易从局部指标延伸出来的解释。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N027/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N027/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N027/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N027/engineering_analysis_v1.md.txt)。

<a id="n028"></a>

## N028：在含零与不含零的量化格点之间选择

父节点：[N025](#n025)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N028.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can a packet-level, sign-tagged union of zero-containing and zero-free coefficient lattices reduce selected-value error beyond subgroup scale adaptation at unchanged sparse support, bytes and persistent state, while retaining useful quality and cost?

N025 已用半尺度降低系数误差，但每组只传幅值最大的坐标，零值在这批数值中可能不像全坐标编码那样重要。Researcher 因而提出把一套量化刻度从整数平移到半整数，检验是否能更好利用四位编码空间。

#### 方法推导与设计取舍

**公式与参数。** N025 选中的位置保持不变，只改变量化能够表示的离散数值。这些数值称为 quantization levels（量化格点）。两套候选格点分别为

$$
\Lambda_0=\{-7,-6,\ldots,7\},\qquad
\Lambda_1=\{-7.5,-6.5,\ldots,7.5\}.
$$

每个格点族 F 内，每组比较 s 与 s/2；然后在整个 128 坐标包上比较两个族的解码残差，严格改善才选 F=1。编码为 \(z_j=\operatorname{FP32}(s2^{-f_b}\ell_j)\)，其中 \(f_b\in\{0,1\}\)、\(\ell_j\in\Lambda_F\)。用尺度符号位记录格点族，解码取尺度幅值；组内尺度标志仍占原字节，支持与包长不变。

保留含零的 −7 至 7 格点，并增加不含零的 −7.5 至 7.5 格点。两套方案都可逐组选择基础或半尺度，再按实际残差比较整个消息包，只在严格改善时选新格点。利用缩放值的符号位标记格点族，保持 32 字节、支持位置和持久残差存储不变。

#### 实验、反馈与后续行动

开始压缩和终点的系数量化误差减少约 11.98%/17.35%，超过预期 5%；总局部误差仅减少约 0.159%/0.396%，显示遗漏仍主导。开发损失为 3.505809，计时 118.432/122.657 毫秒，满足质量和成本范围；合成选择对照却削弱了“收益专属于稀疏选中值”的初始解释。

#### 选定方案与最终结果

保留格点族选择。后续语言损失为 3.603097，图像准确率为 75.32%，重新计时约 118.569/121.572 毫秒。结果说明，在不增加消息字节数的条件下，两套格点可以用于不同输入并减少重建误差；但尚未证明它在训练质量与步骤耗时的综合表现上优于 N025。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 要识别新格点在哪些组有利，以及为何不能全局强制采用它。基础缩放由最大值决定，这个最大值恰好位于整数格点上，可能特别不适合半整数格点。

#### 诊断与证据

实际梯度对照确认，含最大值的组使强制半整数编码在三个状态上整体都变差，尽管其他组能获益。自适应选择只在更有利的输入上采用新格点，因此仍能减少整体重建误差。完整批量更新差异为 15.20–27.73%；Muon 两个状态的即时损失偏向新方案，AdamW 终点偏向父方案，且无裁剪影响。

#### 结论与下一步问题

更准确的解释是两套格点互补，尤其需要保护最大值所在组；不是普遍应当去掉零格点。要判断长期收益，还需要让两种方案分别继续训练，各自积累残差和优化器状态。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查大量高精度残差平方计算的开销。

#### 尝试与比较

用 FP32 有效位构造精确 FP64 平方，保持累加顺序和选择结果，并筛选其他四种局部方案。保留版本的局部编码中位耗时降低约 0.5–0.7%。

#### 最终取舍

完整速度指标观测提高约 1.15%，但 BF16 变快、FP32 变慢，且设备布局不同。因此保留的是经过验证的局部优化，没有建立明确的整体因果加速。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N028/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N028/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N028/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N028/engineering_analysis_v1.md.txt)。

<a id="n029"></a>

## N029：固定编码后重新拟合缩放值

父节点：[N028](#n028)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N029.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can guarded fixed-code scale refitting remove the maximum-anchor restriction in N028 at equal bytes and state, improving coefficient fidelity while preserving useful fixed-gate quality and complete-step cost?

N028 显示最大值决定的尺度会让半整数格点付出额外误差。Researcher 因而问：选好位置、格点和整数编码之后，是否可以让尺度同时照顾全部 32 个选中值，而非只锚定最大值？

#### 方法推导与设计取舍

**公式与参数。** 先完全执行 N028，固定其支持、格点族、组内尺度标志和编码。把这些选择合成有效系数 \(a_j=2^{-f_b}\ell_j\)，拟合一个候选基础尺度：

$$
s^*=\operatorname{FP32}\left(\frac{\sum_{j\in S}h_ja_j}{\sum_{j\in S}a_j^2}\right).
$$

计算候选 scale 时，分子和分母都按预先规定的树状顺序，用 FP64 求和。如果候选值无效或不大于零，就继续使用原 scale。实际解码先将组内缩放值舍入为 FP32，再乘以编码系数，并再次舍入为 FP32，即 \(z_j=\operatorname{FP32}(\ell_j\operatorname{FP32}(s^*2^{-f_b}))\)。

最后比较新旧 scale 对应的实际残差，只有严格改善才采用新值。最小二乘公式只是提出一个候选值；由于实际计算存在舍入，它本身不能保证误差一定更小。对于末尾需要补齐的消息包，还要区分评分是否包含补入的坐标，详见 Analyzer 部分。

把已经选定的编码及半尺度标志合并为系数 a，按最小二乘计算候选尺度 s=Σ(ha)/Σ(a²)，再用真实 FP32 解码残差与父方案比较，严格改善才接受。位置、编码、格点族和包长不变，只更换已有缩放字段；无效候选回退父方案。

#### 实验、反馈与后续行动

开始压缩和终点的系数误差分别下降约 5.1785%/9.7532%，超过 3% 预期，含最大值组改善更大。但总局部收益只有约 0.06260%/0.16217%，开始压缩时的全局平均误差还恶化约 0.05087%。局部编码成本增加约 50%，完整计时则为 120.645/123.862 毫秒，仍在允许范围内。

#### 选定方案与最终结果

开发损失 3.505716，后续质量任务均通过，最终标准计时满足预设成本范围。保留方案用于验证尺度校准的可行性；相对父节点约 0.000092 的历史开发损失差异不能证明学习优势。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 检查 guard 的保证范围：用实际残差择优，究竟保证哪些坐标的误差不会变大？消息末尾需要补零，整个填充包的评分未必等同于模型真实坐标的误差。

#### 诊断与证据

消息末尾不足一个完整包时，需要补入坐标。CPU 和 GPU 上分别构造的对照表明：对于这种包，新 scale 可能降低整个包的误差总分，却增大模型真实坐标上的误差。误差反馈仍正确减去了实际解码值，因此问题出在评分范围，而非残差扣除错误。

保存的语言模型终点状态没有这种需要补齐的包，图像模型的通信布局中则存在。因此，该结果不否定完整包上的语言诊断，但说明 guard 对整个包的保证不能直接用于其中的真实坐标。

#### 结论与下一步问题

在所测的不需补齐的完整包上，重新拟合 scale 减少了系数重建误差。这不意味着所有真实坐标上的误差都降低，也不意味着各设备求平均后的误差必然降低。下一步还需让重新拟合 scale 的方案和原方案分别继续训练，比较后续质量。

### Engineer：改善实现效率

#### 优化机会

Engineer 继续针对残差平方计算，尝试保持精确结果的实现。

#### 尝试与比较

候选在包、残差和优化器更新的有限对照中保持一致，孤立编码器中位耗时降低约 11.7%。没有取得可用的完整步骤计时结果。

#### 最终取舍

因此只记录局部编码优化，不声称已获得整体速度收益，也不把局部下降当成完整步骤加速。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N029/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N029/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N029/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N029/engineering_analysis_v1.md.txt)。

<a id="n030"></a>

## N030：在连续分组与交错分组之间选择

父节点：[N024](#n024)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N030.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can a one-bit choice between contiguous and interleaved quota partitions reduce sparse omission at the same packet size, while retaining quality and practical complete-step efficiency?

N024 放宽组内配额后仍受分组边界限制：重要坐标可能集中在一个连续组，另一个组却用不满有价值的名额。Researcher 提出改变哪些坐标共同竞争配额，而不是增加总密度。

#### 方法推导与设计取舍

**公式与参数。** 两种分组通过位置映射定义，g=0,…,7，p=0,…,15：

$$
\pi_0(g,p)=16g+p,\qquad \pi_1(g,p)=8p+g.
$$

每种分组各自做十六选四、相同尺度四位量化，解码回原顺序得到 \(z_0,z_1\)，在整个 128 坐标包上取 \(\mathrm{Guard}_h(z_0,z_1)\)。模式用填充字节的一位记录。它只改变消息内哪些位置竞争同一配额，不置换网络通道，也不改变优化器坐标系。

对同一 128 坐标包分别按连续 16 坐标和交错位置分组，每组选四个，使用相同缩放与量化。两种消息解码回原顺序后比较真实残差，严格改善才选交错方案。用空余字节中的一位记录分组方式，包仍为 32 字节，不置换模型或优化器状态。

#### 实验、反馈与后续行动

固定输入下，局部总误差下降约 2.67–3.29%，全局平均误差下降约 3.26–4.02%，满足原定至少 2%/1% 的目标。开发损失为 3.504226，计时 119.750/125.393 毫秒，满足质量和成本范围。强制交错及随机输入对照用于检验互补性，而非预设交错一定更好。

#### 选定方案与最终结果

保留分组选择。后续语言损失为 3.602011，图像准确率为 75.46%，重新计时 117.832/123.242 毫秒。在固定输入的诊断中，它减少了约 3% 的重建误差，但尚未证明比 N024 具有更好的长期学习效果。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 要检验，收益是否依赖真实梯度中特殊的坐标聚集，还是随机输入中各组重要数值的数量不均，就足以产生收益。此外，各设备分别选出误差更小的方案，是否也能让平均结果的误差更小？

#### 诊断与证据

随机生成的输入也出现了类似收益。这说明，即使没有语言梯度特有的聚集结构，不同组内重要数值的数量不均，也足以让另一种分组方式发挥作用。

不过，各设备分别选出局部误差较小的方案后，平均结果未必更好：约三分之一的单独消息包在跨设备平均后，重建误差反而增加。

在真实训练状态上做的六次更新比较中，重建误差都减小了，但只有三次降低了更新后的探针损失。开发训练终点的两次比较支持新方案，语言迁移终点的两次比较则支持连续分组。重复执行得到相同结果，且没有触发梯度裁剪。

#### 结论与下一步问题

这些结果说明，两种分组方式各有适合的输入，按误差择优能够减少重建误差；但收益不一定来自真实梯度特有的聚集，也没有一致降低更新后的损失。下一步应让固定分组和自适应分组分别继续训练，各自积累残差，再比较效果。

### Engineer：改善实现效率

#### 优化机会

Engineer 关注解码时访问 1820 种位置组合表的成本。

#### 尝试与比较

保持表内容和编码规则不变，把表从常量存储移到只读全局存储，配对检查局部解码；另试每线程解码一个坐标，结果两种精度都更慢。

#### 最终取舍

保留表存储调整，完整步骤为 114.296/119.207 毫秒。局部配对证据支持解码收益，完整步骤与原 117.832/123.242 毫秒的比较仍受设备布局变化影响。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N030/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N030/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N030/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N030/engineering_analysis_v1.md.txt)。

<a id="n031"></a>

## N031：用最后的支持位扩大到三十二选八

父节点：[N024](#n024)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N031.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can spending the last support-padding byte on exact eight-of-thirty-two quota pooling reduce omission at equal wire size without making combinatorial decoding impractical?

N024 的 16 选 4 仍受子组配额限制，而 32 字节消息还留有一个填充字节。Researcher 检查能否用完剩余支持位，继续扩大选择范围，且不让解码成本失控。

#### 方法推导与设计取舍

**公式与参数。** 支持为每 32 选 8，密度仍为 1/4：

$$
Z=P_{S_{8:32}(h)}Q_s(h),\qquad \binom{32}{8}=10{,}518{,}300<2^{24},\qquad
4\times24+32\times4+32=256\text{ bits}.
$$

八个递增位置用组合排名 \(\sum_{j=1}^{8}\binom{p_j}{j}\)，解码通过组合数搜索而非大小超过千万的掩码表。若继续扩为 64 选 16，128 输入需要 \(2\lceil\log_2\binom{64}{16}\rceil=98\) 个支持位，超过当前 96 位空间。

32 个位置选 8 个共有 10,518,300 种组合，可用 24 位编号；四组恰好占 12 字节，再加 16 字节系数和 4 字节尺度，仍为 32 字节。用组合数排名和有界逐步解码代替巨大的全组合查表。父方案允许选中的任意一组位置，在新规则下仍然允许；新规则还增加了其他选择。不过，每个设备的误差更小，仍不保证设备平均后的误差更小。

#### 实验、反馈与后续行动

在实际相同输入上，开始压缩和终点的局部误差下降 4.8171%/3.3955%，平均后下降 5.3272%/3.4759%，均满足原定 3%/2% 的目标。舍入误差开始时略增、终点略减，主要收益仍来自减少遗漏。开发损失为 3.504145，计时 118.460/125.852 毫秒，满足相对 N024 不超过 20% 的成本范围。

#### 选定方案与最终结果

保留 32 选 8，后续两项质量任务通过，研究版本重新计时为 118.027/123.506 毫秒。它把支持位用到这一分组大小的边界：若继续扩到 64 选 16，四分之一密度的 128 坐标支持需要 98 位，已超出当前 96 位字段。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 检验更大的支持族是否真正改变更新和损失，并用独立构造研究设备间误差抵消的边界。

#### 诊断与证据

精确构造表明，各设备局部遗漏误差减少仍可能破坏原有抵消，导致全局误差更大。真实状态上较好的重建显著改变了存储参数增量，但预先选择的探针之间损失排序反转，裁剪没有触发。

#### 结论与下一步问题

因此本节点完成了等字节扩大配额的可行性检验，却没有解决独立历史下是否更利于学习的问题。新规则保留了旧规则允许的所有位置选择，这只约束本设备的重建比较，不能保证平均后的误差或任务损失一定下降。

### Engineer：改善实现效率

#### 优化机会

Engineer 关注组合编号还原位置的搜索次数和循环开销。

#### 尝试与比较

改用有界二分搜索解码并展开外层循环，穷举 10,518,300 个支持掩码检查结果一致；局部解码中位耗时降低约 4.9%/4.2%。仅二分的候选完整速度较差，因此选择展开后的版本。

#### 最终取舍

保留版本计时为 118.755/121.825 毫秒，相比研究版本 BF16 略慢、FP32 较快，且设备布局不同。局部解码优化有支持，稳健的整体加速尚未建立。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N031/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N031/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N031/research_analysis_v2.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N031/engineering_analysis_v1.md.txt)。

<a id="n032"></a>

## N032：用一个常量分量补充稀疏坐标

父节点：[N024](#n024)。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N032.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can an explicitly transmitted quantized constant component complement top4of16 sparse corrections at exactly the parent packet size, improving reconstruction enough to preserve practical quality and cost?

N024 的未选坐标都重建为零。如果一块输入含有共同偏移，稀疏系数可能不得不逐点表示它。Researcher 因而尝试用一个低成本常量同时覆盖全块，再把稀疏名额用于偏差。

#### 方法推导与设计取舍

**公式与参数。** 有效坐标集合 V 的均值产生字节提议：

$$
\mu=|V|^{-1}\sum_{j\in V}h_j,\quad
z=\operatorname{clip}_{[-127,127]}\operatorname{rne}(16\mu/s),\quad d=\operatorname{FP32}(sz/16).
$$

令 Cₛ 为使用固定基础尺度 s 的 N024 十六选四重建，比较

$$
z_0=C_s(h),\qquad z_1=d\mathbf1+C_s(h-d\mathbf1),\qquad
Z=\mathrm{Guard}_h(z_0,z_1).
$$

第二分支重新选择偏差的 top-4，零提议与平局保留原分支；字节 z 使用原填充位置。局部残差扣除完整的“常量＋稀疏修正”，不是只扣稀疏部分。

把有效坐标的块均值量化为一个有符号字节 z，常量 d=s·z/16；比较原方案 C(H) 与 d+C(H−d)，两者使用相同基础尺度，后者重新选位置。严格改善才启用常量，平局选零；z 使用原空余字节，包长和持久残差存储不变。

#### 实验、反馈与后续行动

四组保存与新输入对照中，局部收益为 1.2204%、1.1685%、0.9559%、1.5619%，约 44.64–47.86% 的块启用非零常量。保存的终点输入略低于预期至少 1%，研究者保留这一未达标结果。开发损失 3.504439，计时 118.871/122.419 毫秒，满足质量和 20% 成本范围。

#### 选定方案与最终结果

保留常量通道。后续语言损失为 3.601766，图像准确率为 75.74%，标准计时仍快于未压缩参考。结果支持小幅等字节表示收益，但频繁启用不等于收益很大，也没有证明优于父节点的学习质量。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Analyzer 要检验，常量分量的收益是否来自原始输入中正负号的特殊排列，还是只要增加这套表示，即使打乱正负号也能获益。另一个问题是：改变输入残差后，相对误差降幅变小，是否真的表示常量分量的作用减弱？

#### 诊断与证据

Analyzer 保持各坐标的绝对值不变，只随机改变正负号，发现常量分量带来的大部分重建收益仍然存在；换用新文本计算输入后，也观察到了这一点。保留输入原有的正负号并不总是更好：在训练终点用新文本计算的一份输入上，它有利于降低误差；在终点保存的输入上，它反而不利。

Analyzer 还重新检查了改变输入残差的对照。对照改变了计算相对收益时使用的分母，因此，即使误差降幅的百分比变小，实际减少的误差总量仍可能更大。不能只根据百分比下降，就判断常量分量的作用减弱。

#### 结论与下一步问题

这些对照支持常量分量在部分输入上减少重建误差，也说明这种收益不要求原始正负号总是特别适合常量表示。相对误差降幅变小，也不足以说明残差有害。要判断长期学习效果，仍需让各方案分别继续训练。

### Engineer：改善实现效率

#### 优化机会

Engineer 检查双候选编码的线程分组，以及量化均值为零时是否可省掉重复候选计算。

#### 尝试与比较

四线程束分组没有局部优势且完整步骤更慢；在量化后的常量为零时跳过重复候选计算在所覆盖检查中保持一致，局部编码约快 3%，但完整步骤没有可靠收益。

#### 最终取舍

没有推广工程候选，最终保留研究实现。跳过零常量候选作为可继续调查的局部优化机会保存，没有把它写成已实现的整体加速。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N032/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N032/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N032/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N032/engineering_analysis_v1.md.txt)。

<a id="n033"></a>

## N033：在相同字节数下交换密度与精度

父节点：[N024](#n024)。

从 N024 分支，N033 保留原来的四坐标高精度选项，同时增加五坐标低精度选项，检验两者按输入选择的价值。

### Researcher：提出并检验算法

#### 问题与已有证据

**本节点任务与原始问题。** [实际启动 prompt](raw-detail/startup/N033.json)绑定本节点的 Researcher 工作；研究者登记的问题原句为：

> Can a guarded equal-wire choice between top4of16 Q4 and top5of16 Q3 trade precision for less omission, improving sparse gradient reconstruction while retaining fixed-gate quality and practical runtime?

N033 并不是简单把 N024 的“每组选几个”再加一。它的[最初设计理由](raw/notes/nodes/N033/spec.md.txt)先对已有路线作了比较：N024 扩大选择范围后，在固定输入的诊断中降低了约 9–10% 的重建误差；N025、N028、N029 继续细化系数表示，带来的总误差收益较小。研究者因此转向另一个限制：无论如何分配名额，每组最终仍只有四个值被传出，第五个值始终要被遗漏。

N024 的误差分解还显示，遗漏误差大于选中值的量化误差。这使“牺牲精度、多传一个值”成为值得检验的取舍。不过，第五个值究竟大不大、3-bit 舍入会损失多少信息，仍要在真实输入上测量。

这里有一个明确的取舍。若五个值的大小比较接近，多传一个可能显著减少遗漏；若少数值特别大，较粗的量化可能损害主要信号。因此方案同时保留原有编码，让每段输入自行选择。

#### 方法推导与设计取舍

**公式与参数。** 每 128 坐标比较两个完整包：

$$
z_A=P_{S_{4:16}(h)}Q^{(7)}_{s_A}(h),\quad s_A=\max|h|/7;
\qquad z_B=P_{S_{5:16}(h)}Q^{(3)}_{s_B}(h),\quad s_B=\max|h|/3.
$$

\(Q^{(M)}_s\) 表示最近偶数舍入并截断到 −M…M。A 使用 32 个四位值，B 使用 40 个三位值；编码总量分别为

$$
A:8\times11+8+32\times4+32=256\text{ bits},\qquad
B:8\times13+40\times3+32=256\text{ bits},
$$

因为 \(\binom{16}{5}=4368<2^{13}\)。尺度符号位记录包类型，整个包按 \(Z=\mathrm{Guard}_h(z_A,z_B)\) 选择，平局选 A。两种模式都在实际解码后更新同一 FP32 残差。固定 top-5 对照移除的是 A 回退机会，能够直接检查自适应选择是否真的避免量化损失。

第一种编码保留 N024 的每十六个选四个、每个系数 4 bits。第二种每十六个选五个、每个系数 3 bits。

对于 128 个输入坐标，第二种编码需要八个 13-bit 位置编号、四十个 3-bit 系数和一个 32-bit 缩放因子，合计恰好 256 bits，即 32 字节。缩放因子的符号位用于标记所选格式。

编码器将两个候选都解码为 FP32，分别计算与输入 H=g+e 的差值，再用 FP64 累加平方误差。只有新编码的误差严格更小时才选它，相等时保留原编码。这样，是否增加第五个坐标由实际重建效果决定。

#### 实验、反馈与后续行动

这种取舍如何诊断，在[第一次尝试的计划](raw/notes/nodes/N033/research.json)中就已明确：构造数值较分散和有突出大值的输入，检查两种格式是否各有适用情况；再在真实训练输入上分别测量遗漏和舍入两部分误差，并记录每种格式被选择的比例。如果新增的第五个值太小，或者 3-bit 舍入代价太大，总误差就不会出现预期改善。这使实验能够解释收益从哪里来，而不只给出一个最终训练损失。

研究者预期，在刚开始压缩和训练结束两个时刻，各设备内的重建平方误差至少下降 2%，设备间平均后的误差至少下降 1%；开发验证损失不超过 3.51，完整步骤耗时不超过历史 N024 测量值的 1.2 倍。

Researcher 在刚开始压缩和完成 4000 步开发训练的状态上执行几何对照。

刚开始压缩时，新方法使设备内重建平方误差降低约 17.356–17.379%，设备间平均后的误差降低约 22.732–22.754%，超过原来的预测。误差分解也符合设计动机：降低数值精度增加了舍入误差，但多传一个坐标减少的遗漏误差更大。

约 81% 的消息选择了“选五个、3-bit”格式。研究者在追加实验计划中指出，剩下约 19% 选择旧格式并不自动证明选择机制有价值：其中可能主要是零值或两种格式恰好相等的情况；也可能是粗量化会明显损害精度的情况。前一种解释意味着直接固定使用新格式已能取得几乎全部收益，后一种解释才支持保留逐段比较。

为区分这两种解释，研究者在看到初始结果后另外固定两段验证样本，在训练结束状态上比较逐段选择、始终选五个、原有四坐标方案，并重复一次逐段选择以检查稳定性。追加计划事先规定：相对始终选五个的局部误差降低至少 1%，视为选择机制有明显价值；不超过 0.1%，则更支持收益几乎都来自固定新格式。这些是本次追加实验的判断阈值。

训练继续到 4000 步后，相对 N024 的设备内重建误差下降约 13.952–14.007%，设备间平均后的误差下降约 14.979–15.192%。追加对照中，逐段选择比始终选五个的设备内误差还低约 10.570–10.996%。这个降幅超过追加计划中的 1% 阈值，反对“退回旧格式大多只是无关紧要的平局”这一解释。进一步分解发现，在一个切片上，始终选五个虽然遗漏更少，舍入误差却为 0.037190，高于逐段选择的 0.015009；保留旧格式的作用正是避免这部分精度损失。

相关材料：[追加对照的实验计划](raw/diagnostics/N033-research-N033/attachments/n033-guard-plan/guard-plan.txt)、[误差分解与逐项结果](raw/diagnostics/N033-research-N033/attachments/n033-development-reflection/development-reflection.md.txt)。

#### 选定方案与最终结果

开发验证损失为 3.502507，达到不超过 3.51 的目标。开发时测得 BF16/FP32 完整步骤耗时为 122.519/124.399 毫秒，也在事先允许的范围内。研究者据此选定这一算法，转向更换模型和任务后的评估。

后续语言任务的验证损失为 3.594459，图像准确率为 75.56%。重新测量的完整步骤耗时为 120.389/125.760 毫秒。算法表现出可用的训练质量，但与历史 N024 相比没有带来步骤时间缩短。

### Analyzer：检查解释是否成立

#### 需要区分的解释

Researcher 的实验已经显示重建收益和保留旧格式的价值。Analyzer 需要检查：遗漏减少是否确实抵偿了舍入增加，以及对补偿输入的重建改善能否解释实际学习效果。

#### 诊断与证据

Analyzer 核对了各切片的遗漏、舍入和总误差，确认增加第五个坐标的收益超过精度损失；追加对照也支持旧格式在精度敏感输入上的作用。

但补偿输入 H=g+e 与新梯度 g 不同。忽略最后的数值类型转换，实际送出的平均压缩消息与平均新梯度之差，等于平均旧残差减去平均新残差。因此，只让当前重建残差变小，不足以保证送出的梯度更接近未压缩梯度。本轮没有得到独立参数更新与损失对照的结果，现有诊断主要支持表示层面的解释。

#### 结论与下一步问题

下一步的具体比较应从同一个压缩起点分出逐段选择、固定选五个、固定选四个三条训练过程，保持相同后续样本流，让各自的残差与优化器历史独立演化，再比较早期和后期验证损失。这能判断精度敏感时保留旧格式的收益是否值得额外计算成本。

### Engineer：改善实现效率

#### 优化机会

Engineer 将目标放在每次压缩调用的数据接口开销，同时筛选 GPU 工作分组及寄存器使用设置。

#### 尝试与比较

用仍然存活的 PyTorch 数据地址替代重复的数据接口导入，保持计算流与编码规则不变。多设备对照中计算结果一致，小调用开销下降；其他线程束分组和寄存器限制方案没有获得值得保留的收益。

#### 最终取舍

数据接口调整后的正式完整步骤计时在两种精度下都更慢，未建立端到端加速。因此，局部调用开销降低不足以说明该算法的整体实现已经更快。

原始材料：[原始问题与设计](raw-all-nodes/notes/nodes/N033/spec.md.txt)；[研究尝试与决策](raw-all-nodes/notes/nodes/N033/research.json)；[独立分析与诊断](raw-all-nodes/notes/nodes/N033/research_analysis_v1.md.txt)；[实现优化比较](raw-all-nodes/notes/nodes/N033/engineering_analysis_v1.md.txt)。

[返回目录](README.md) · [原始材料与查证方式](archive-guide.md)

<a id="appendix-n033-path"></a>

## 附录：通向 N033 的关键研究记录原文

本附录沿 **N000 → N016 → N019 → N021 → N024 → N033** 排列。`research.json` 保存研究者登记的问题、方案、预测与实验后的选择理由；`handover.json` 保存分析后的新增认识和留给后续研究的问题。以下保留英文原文，并在每段前标出字段位置。较长的选择理由只摘录与研究判断直接相关的连续片段，各片段分开展示；完整记录可通过每个节点下的链接查看。

研究方案取自各节点第一份登记设计；结果后的判断单独列出。交接记录中的 `practical_verdict` 表示实用目标的完成判断，`mechanism_verdict` 表示机制问题的解决程度；`new_information` 是新增认识，后续问题的 `importance` 与 `discriminator` 分别说明问题为什么重要、可以用什么实验区分不同解释。

**路径索引：** [N000](#appendix-n000) · [N016](#appendix-n016) · [N019](#appendix-n019) · [N021](#appendix-n021) · [N024](#appendix-n024) · [N033](#appendix-n033)

<a id="appendix-n000"></a>

### N000

[返回正文中的 N000](#n000)

N000 是给定基线，归档中没有 `research.json`；这里收录其分析后的交接记录。

#### 分析后的交接：新增认识与下一步问题

来源：[交接记录 handover.json](raw-all-nodes/notes/nodes/N000/handover.json)。

**`question`**

> Provided GreedyLoRE r32/EF14 baseline.

**`practical_verdict`**

> partially_solved

**`mechanism_verdict`**

> partially_solved

**`new_information`**

```json
[
  "The tested final vision state has ample rank-64 representation capacity, but substantial stored-basis restriction. Rebuilding from current raw gradients closes part, not all, of that restriction when EF-augmented inputs are held fixed. Source: diagnostics/N000-research-v1/records/n000-vision-geometry-03/results/vision_probe_followup.json.",
  "Exact directional energies improve reconstruction yet slightly worsen proximity to a matched dense Muon update in this replay. Reconstruction quality alone cannot select the better optimization intervention. Source: diagnostics/N000-research-v1/records/n000-vision-geometry-03/results/vision_probe_followup.json.",
  "The submitted refresh operation combines basis replacement with uncompensated residual discard, so those effects require separate causal tests. Source: code/5b9a4b0b3276d8e0a4ec4eda1df4ba640db1088e/comm_hooks/subspace_hook.py."
]
```

**`follow_up_questions`**

```json
[
  {
    "discriminator": "Restore identical model, optimizer, EF, batch and RNG state; compare stored-basis and freshly generated raw-gradient-basis shadow updates using exact energies in both, holding H fixed. Measure actual parameter increments and loss on an independent development batch, retaining the native branch as a reference. Repeat at one additional training phase before inferring a training mechanism.",
    "id": "Q1",
    "importance": "Basis replacement substantially improves geometry, while exact scoring fails to improve dense-update proximity. Resolving this determines whether the representation gap is a useful training target. Source: diagnostics/N000-research-v1/records/n000-vision-geometry-03/results/vision_probe_followup.json.",
    "question": "Does the measured basis mismatch affect task loss, or mainly reconstruction components with limited optimization relevance?"
  },
  {
    "discriminator": "From a saved pre-refresh state, measure local and averaged outgoing residuals. On the same next batch and optimizer history, compare native raw-gradient refresh with an idealized diagnostic branch including the outgoing residual in the dense update. Evaluate independent after-step probe loss and subsequent residual state; treat the intervention as a causal test without assuming deployment cost or long-run benefit.",
    "id": "Q2",
    "importance": "Code establishes residual removal, but current measurements do not show its effect at a boundary. Residual cancellation, useful accumulated information and optimizer insensitivity remain competing explanations. Source: code/5b9a4b0b3276d8e0a4ec4eda1df4ba640db1088e/comm_hooks/subspace_hook.py.",
    "question": "At an authentic refresh boundary, is the discarded residual consequential for the next update and probe loss?"
  }
]
```

<a id="appendix-n016"></a>

### N016

[返回正文中的 N016](#n016)

#### 研究者：问题、设计与判断

来源：[研究记录 research.json](raw-all-nodes/notes/nodes/N016/research.json)。

**`question`**

> Can magnitude-selected structured coordinate sparsification with compact worker-local support and continuous FP32 error feedback retain fixed-gate quality while reducing four-GPU full-step cost?

**`origin.selection_rationale`**

> Choose eligible N000 Research 5b9a4b0b3276d8e0a4ec4eda1df4ba640db1088e as clean common anchor for a new sparsification mechanism. N000 Research/Engineering show passing quality but198.584/296.517ms versus dense153.403/232.346. N014 Research shows cyclic4 development passes3.605408 but AdamW transfer fails3.804387; N011 all-coordinate4bit passes close to dense. These motivate testing content-selected delivery instead of fixed temporal masks, without claiming to resolve either prior local-loss handover.

**`origin.parent_response`**

> Independent exploration of the Parent's useful communication/quality tradeoff, not direct resolution of N000 Q1 basis mismatch or Q2 refresh discard. Parent supplies comparable fixed workload anchor; N014 supplies a temporal-delivery counterexample and N011 a passing alternative representation.

**`origin.hypothesis`**

> Selecting the largest compensated coordinate in each four-coordinate group reduces current local omission error relative to cyclic delivery at equal density, while two-bit support encoding and native-value packets avoid both full-index overhead and low-rank basis restrictions. This may retain enough optimizer-relevant information for quality at lower cost than Root.

**`origin.delta`**

> Replace stored SVD dictionaries/greedy scoring, dense exclusions and residual resets with worker-local block top1-of4 of H=g+FP32EF across every flattened bucket coordinate. Pack four two-bit supports per byte plus native values, AllGather packets, reconstruct worker messages and average FP32 then native cast. Unlike N014 support depends on H and differs per worker; unlike N011 no value quantization beyond native cast and only quarter coordinates emitted; unlike global topk no global sort/full-width indices. No new primitive novelty claim: structured Top-k plus classical EF.

**`origin.risk`**

> Local support can lose globally aligned small coordinates; unbounded coordinate age and sparse impulses can distort AdamW/Muon. Local L2 optimality is not training quality. AllGather replication, FP32 residual memory, codec and reconstruction can erase payload gains. Native casts and BF16 rounding require explicit accounting. One seed and historical comparators limit causal claims.

**`origin.falsification_criteria`**

> Incorrect selection/packing/worker aggregation/EF equations or nonfinite output reject implementation. Completed development loss above3.6715558937128505 fails the quality prediction. No faster complete-step timing than dense in both precisions refutes the cost prediction. Top1 lower local error but poor quality would refute its sufficiency, not the arithmetic property.

**`iterations[0].design.method`**

> BlockTop1-EF: fixed dense prefixes1000 language,4000 vision, timing starts from supplied contract prefix. At each compressed bucket form H_i=float(g_i)+e_i. Partition into contiguous groups4 padded with zeros; choose largest absolute H in each group, ties lowest coordinate, cast selected H to native BF16/FP32. Packet holds four2bit positions per support byte followed by selected native-value bytes. AllGather fixed-size worker packets; rank-order FP32 sum of locally decoded sparse messages divided by world then native cast is delivered before unchanged clipping/optimizer. Set e_next=H_i-local_decoded_message in FP32, never reset. Cover matrix,conv,vector,head,embedding uniformly. Persist EF, bucket sizes/guards, iteration and event counters; no RNG, global selection or optimizer modification. Effective timing period1 and actual compressed-last-bucket events.

**`iterations[0].design.mechanism`**

> For a fixed H, exact magnitude top1 per group minimizes omission squared error under one-coordinate/group constraint and retains at least1/4 energy before native cast. N014 cyclic support cannot exploit current magnitude; N011 rounds every coordinate. Rival: temporal gradient distribution and nonlinear optimizer history matter more than local retained energy. Check classical EF https://proceedings.mlr.press/v97/karimireddy19a.html and total-error perspective https://papers.nips.cc/paper_files/paper/2021/hash/447b0408b80078338810051bb38b177f-Abstract.html accessed2026-10-29; their SGD theory is not a Muon/AdamW guarantee. FP32 arithmetic must preserve BF16 cast remainder and subnormals.

**`iterations[0].design.predictions`**

> Mechanism: packet decode equals defined local sparse native message; EF recurrence matches FP32 H-local message; groupwise omission squared error no greater than cyclic same-H support up to native rounding, with strict improvement on nonuniform test inputs. Quality: completed4000-update Muon loss <=3.6715558937128505; retained magnitude signal may avoid cyclic transfer failure but this remains a frozen Final test. Cost: asymptotic per-worker packet bytes per coordinate0.5625 BF16/1.0625 FP32; ring modeled traffic56.25%/53.125% of dense AllReduce at world4, excluding unchanged optimizer collectives and prefix. Full-step timing predicted faster than dense153.403/232.346ms; replication/codec may falsify this.

**`iterations[0].design.tests`**

> Archive CPU world2/world4 independent packet/support/EF/global-mean and multi-step DDP optimizer checks with matrices,convolutions,vectors,ties,zeros,tails,BF16/FP32 and checkpoint continuation; runtime helper and existing timing/vision regression checks. Start fixed managed development with pause after1001 updates to obtain authentic compressed state and run CUDA kernel-vs-independent-reference preflight through managed diagnostic before full continuation. Use diagnostic current-input magnitude-vs-cyclic retained energy and worker-global error, separating local geometry from optimizer benefit. Continue same SHA from full saved state to4000 if valid. One development timing tests full-step cost; nominate only completed passing development, then frozen fresh Final timing/transfer/vision. Preserve failed predictions and count all work.

**实验后的选择理由。** 以下来自顶层 `selection_rationale`，与上面的初始方案分开阅读。

**`selection_rationale`（节选）**

> Synthetic CUDA and real-state matched-input diagnostics support packet/EF correctness and lower local omission error than fixed coordinate phases; real replay geometry does not prove learning causality or transfer. Strong development margin plus measured complete-step saving warrants frozen cross-workload testing; no evidence-supported within-hypothesis revision is needed.

**`selection_rationale`（节选）**

> Freeze this sole candidate and run fresh mandatory Final timing,60M AdamW transfer and ResNet18/CIFAR100 under fixed contract; do not tune from Final feedback.

#### 分析后的交接：新增认识与下一步问题

来源：[交接记录 handover.json](raw-all-nodes/notes/nodes/N016/handover.json)。

**`question`**

> Can magnitude-selected structured coordinate sparsification with compact worker-local support and continuous FP32 error feedback retain fixed-gate quality while reducing four-GPU full-step cost?

**`practical_verdict`**

> solved

**`mechanism_verdict`**

> partially_solved

**`new_information`**

```json
[
  "N016 establishes a passing quarter-coordinate local sparsification point with continuous FP32 EF and a comparable-topology standardized speed benefit. Existing vision elapsed time prevents interpreting this as universally faster training. Sources: evidence/notes/nodes/N016/research.json; evidence/eval_logs/872743cf2dfb575b9f117daa6ab6268142113966/final-8aa8cef2dc11e807754b72d10eb142f0/timing-result.json; evidence/eval_logs/872743cf2dfb575b9f117daa6ab6268142113966/final-27f3040dc3be96f41a02f880d06fb57c/quality-result.json.",
  "The Analyzer extends local omission-error evidence to actual optimizer steps and separate-batch loss. Native magnitude information remains useful against rotated supports preserving structural coverage and worker overlap, narrowing a coverage-only explanation. Source: diagnostics/N016-research-v1/records/n016-analyzer-support-04/results/n016-support-04.json.",
  "Dense-update proximity ranks support interventions differently from probe loss in the Muon states, while the AdamW endpoint has a different ordering. EF suppression also has mixed loss effects despite consistently improving dense proximity. These counterexamples constrain fidelity-based explanations without resolving long-horizon causality. Sources: diagnostics/N016-research-v1/records/n016-analyzer-update-02/results/n016-update-02.json; diagnostics/N016-research-v1/records/n016-analyzer-support-04/results/n016-support-04.json."
]
```

**`follow_up_questions`**

```json
[
  {
    "discriminator": "From the saved early and final language states, restore the original training stream, model, optimizer, scheduler, RNG and bucket layout. Run short paired continuations of native execution and a predefined support-only intervention at identical density and communication frequency, allowing EF and optimizer histories to evolve separately. Compare first-step and later separate-batch loss using the same probes, and distinguish transient perturbation from persistent effects. Sources: code/872743cf2dfb575b9f117daa6ab6268142113966/diagnostic_checkpoint.py; diagnostics/N016-research-v1/records/n016-analyzer-support-04/scripts/n016_support_packet_probe.py.",
    "id": "Q1",
    "importance": "The packet-matched probes support a local benefit beyond support coverage, but all branches inherit native EF and optimizer history. Persistence would strengthen selection as an explanation of completed quality; disappearance would narrow it to a favorable one-step intervention. Source: diagnostics/N016-research-v1/records/n016-analyzer-support-04/results/n016-support-04.json.",
    "question": "Does the measured magnitude-selection advantage persist when competing support interventions develop their own residual and optimizer histories, or is it conditional on starting from native-trained state?"
  }
]
```

<a id="appendix-n019"></a>

### N019

[返回正文中的 N019](#n019)

#### 研究者：问题、设计与判断

来源：[研究记录 research.json](raw-all-nodes/notes/nodes/N019/research.json)。

**`question`**

> Can quantizing only the magnitude-selected values with tightly local scales preserve the sparse parent quality while reducing its worker-packet transport cost?

**`origin.selection_rationale`**

> N016 Research v1 passes development3.509804, transfer3.614892 and vision75.10%; Engineering v1 baseline-02 measures isolated encode4.280/gather40.560/decode3.821ms on a BF16 full bucket. Transport is a measured opportunity, without claiming critical-path attribution. N011 demonstrates full-coordinate block4 quality. Choose N016 rather than N017 to isolate coefficient precision within a passing sparse protocol; this also gives a falsifiable omission-versus-value-precision test.

**`origin.parent_response`**

> Refine parent communication payload rather than directly resolve Q1 independently evolving support histories. N016 packet-matched magnitude controls support retaining its selection; we vary coefficient precision and retain single coupled EF. Mechanism diagnostics will compare same H, supports and states against parent-native values to separate added precision loss from omission.

**`origin.hypothesis`**

> Keeping N016 top1-of4 selection, use one symmetric4bit scale per32 selected values and a single FP32 residual for the composed sparse-quantized message. Local scale groups bound additional selected-value distortion while reducing gathered bytes enough to improve full-step efficiency without exceeding the fixed quality gate.

**`origin.delta`**

> Retain N016 worker-local top1-of4 supports, prefixes, AllGather, rank-order FP32 aggregation and continuous FP32 EF; replace native values by signed nearest4bit coefficients with one FP32 scale per32 selected values. Packet per128 input coordinates is8 support bytes+16 value bytes+4 scale bytes=28bytes, versus72BF16/136FP32 parent bytes. One residual subtracts the decoded composed message. Unlike N011 all-coordinate block128 quantization, scales cover sparse maxima; unlike N014/N018 supports remain worker-local. Qsparse-local-SGD (Basu et al., NeurIPS2019, https://arxiv.org/abs/1906.02367) already combines sparsity/quantization/EF; no primitive novelty or imported Muon/AdamW theorem claimed. Contribution is the scale-locality/cost tradeoff and controlled precision test for this structured sparse protocol.

**`origin.risk`**

> Quantization can erase selected values, delay delivery and alter future supports through EF; outlier scales and optimizer nonlinearities may worsen quality despite small geometric error. AllGather packet savings may be offset by scale reductions/codec kernels. No universal convergence or scaling claim; single-seed historical parent comparisons are not independent causal evidence.

**`origin.falsification_criteria`**

> Reject incorrect packet support, residual identity, finite arithmetic, aggregation, continuation or convolution handling. Development final loss above fixed1.05dense gate rejects practical quality. Predict endpoint within0.02 loss of N016 and full-step time at least5% below parent in both precisions; failure weakens practical hypothesis even if fixed gate passes. Quantization error dominating omission error on representative saved H weakens precision-slack explanation.

**`iterations[0].design.method`**

> SparseQ4-EF: after unchanged language dense prefix1000/timing prefix supplied/vision4000, flatten every bucket incl heads/vectors/convolutions. For each four H=float(g)+e coordinates choose first maximal absolute entry. Over32 such selected values compute FP32 scale=maxabs/7 (zero-safe/subnormal-safe), round-to-nearest-even/clamp[-7,7]. Pack32two-bit supports into8bytes,32 shifted signed nibbles into16bytes, then FP32 scale4bytes per128input coordinates. Zero-pad tails. Update each local FP32 residual to H minus decoded sparse q*scale before mean/native output cast. Byte AllGather all workers; decode in rank-order FP32, divide by world and cast to gradient dtype. No optimizer/seed/schedule changes, no RNG, no periodic reset; period1 events. Persistent residual/layout/counters checkpointed through parent generic machinery.

**`iterations[0].design.mechanism`**

> Hypothesis: omission already dominates parent error, so selected values need fewer bits if scales remain local. In ideal FP32 with32 selected values per scale, extra quantization SSE<=32/196*selected_energy; orthogonal omission yields total SSE<=155/196*H_energy using top1 quarter-energy guarantee. Native arithmetic must be checked independently; bound is geometry, not learning. Rival: quantization perturbs useful selected directions or EF/support history enough to lose quality; rival cost: extra codec work cancels transport saving. Compare same-input sparse/native and sparse/quantized, never infer optimizer fidelity from SSE.

**`iterations[0].design.predictions`**

> Mechanism: packets exactly28ceil(n/128) bytes independent of BF16/FP32; local residual accounts for omission+quantization; saved-H added value SSE smaller than omitted SSE for typical batches. Quality: complete development passes1.05dense and final loss no more0.02 above N0163.509804 (historical context); transfer/vision fixed gates remain separate frozen tests. Cost: candidate complete-step timing at least5% lower than N016 Research141.449634/182.163346ms in BF16/FP32, with hardware/comparability caveats. Ring-model gathered-byte ratio28/72 BF16 and28/136 FP32 for aligned blocks, not a step-speed theorem.

**`iterations[0].design.tests`**

> CPU multi-step independent codec/EF/rank-mean checks for BF16/FP32 world2/4, tails/zero/ties/subnormals and real DDP matrix+Conv2d optimizer/checkpoint smoke. Managed CUDA compare exact packets/residuals and rank-mean outputs against CPU on finite inputs before continuation, allowing no tolerance that masks packing errors. Run one from-scratch trajectory paused1600, diagnose saved compensated H with native-value vs quantized selected payload (same support), measure omitted/added SSE, zeroed-selected fraction and residual accounting; optional paired same-state optimizer/probe if decision-relevant. Resume full4000 on same SHA if checks and loss permit. Fixed full-step timing measures period1 complete cycles. Historical parent endpoints constrain practical prediction but do not establish causal long-run superiority.

**实验后的选择理由。** 以下来自顶层 `selection_rationale`，与上面的初始方案分开阅读。

**`selection_rationale`（节选）**

> n019-prefix1+n019-complete1 form exactly4000 contiguous logged updates (1000+3000), final development loss3.5095735968083437, host quality_pass=true, vs historical N0163.5098040078572263 (delta-0.0002304110; registered within0.02 target met). No statistical superiority or new-seed claim.

**`selection_rationale`（节选）**

> n019-geometry1 completes: at candidate4000 history, same-H same-support added quantization error0.7842%/1.0797% of H versus omission37.4557%/28.5521%, no bucket quantization error above omission among64rows; head errors larger. These support bounded precision-slack, not a learning mechanism or independently evolving parent history. The ideal exact-scale bound must not be generalized to all native FP32: retained CPU subnormal counterexample gives composed488/608=0.802632 above155/196 while EF identity stays exact; normal rescaling restores inequalities. Actual registered codec is correct; stronger native-theorem extension is refuted.

**`selection_rationale`（节选）**

> No evidence-supported refinement is needed; further bitwidth sweeping would not address a demonstrated failure. Freeze this SHA/design/policy and obtain fresh mandatory Final timing,60M/AdamW and ResNet18/CIFAR100; do not tune from Final feedback.

#### 分析后的交接：新增认识与下一步问题

来源：[交接记录 handover.json](raw-all-nodes/notes/nodes/N019/handover.json)。

**`question`**

> Can quantizing only the magnitude-selected values with tightly local scales preserve the sparse parent quality while reducing its worker-packet transport cost?

**`practical_verdict`**

> solved

**`mechanism_verdict`**

> partially_solved

**`new_information`**

```json
[
  "N019 adds a passing selected-value four-bit operating point with smaller packets and substantially lower standardized step cost than the historical native sparse parent. It preserves approximate parent quality, while existing vision elapsed time prevents a universal training-speed claim. Sources: evidence/notes/nodes/N019/research.json; evidence/notes/nodes/N016/research_analysis_v1.md; evidence/eval_logs/46277aadaeef254ee3dbb0b9c9f6c3e6a97a342c/final-96357bcb24259db6ac92d108284c8931/timing-result.json; evidence/eval_logs/46277aadaeef254ee3dbb0b9c9f6c3e6a97a342c/final-99aad00ada8b14f229d3c5a18c3bba0c/quality-result.json.",
  "Analyzer interventions extend omission-dominated geometry to onset and transfer states, but show 20–32% realized increment differences despite small, mixed immediate precision-loss effects. Exact native repeats and finer loss evaluation distinguish this behavior from repeat noise and BF16 scalar-loss resolution. Source: diagnostics/N019-research-v1/records/n019-analyzer-precision-03/results/n019-precision-03.json.",
  "The full-H loss ordering reverses between compression onset and endpoints, narrowing any universal claim that reducing omission improves immediate learning. Separately, the scale maximum is unchanged by top1 selection within aligned 128-coordinate blocks; success does not establish a uniquely tighter scale than the supplied all-coordinate 128-block description. Sources: diagnostics/N019-research-v1/records/n019-analyzer-precision-03/results/n019-precision-03.json; code/46277aadaeef254ee3dbb0b9c9f6c3e6a97a342c/comm_hooks/sparse_q4_hook.py; evidence/diagnostics/analysis-context-N019-research-v1/notes/nodes/N011/research_analysis_v1.md."
]
```

**`follow_up_questions`**

```json
[
  {
    "discriminator": "Restore the update-1000 language checkpoint with its exact training stream, model, optimizer, scheduler, RNG and guarded bucket layout. Compare short native-valued and four-bit continuations under the frozen schedule, allowing each branch's existing residual recurrence and supports to evolve independently. Measure initial versus later separate-batch loss differences alongside support disagreement and residual divergence. Persistent small effects would support tolerance beyond inherited state; growing effects would favor delayed history accumulation. Sources: code/46277aadaeef254ee3dbb0b9c9f6c3e6a97a342c/diagnostic_checkpoint.py; diagnostics/N019-research-v1/records/n019-analyzer-precision-03/results/n019-precision-03.json.",
    "id": "Q1",
    "importance": "Large realized increment differences coexist with small single-step loss effects, so local geometry cannot distinguish persistent precision tolerance from delayed accumulation through feedback and changing supports. N016's corresponding evolving-history question also remains open. Sources: diagnostics/N019-research-v1/records/n019-analyzer-precision-03/results/n019-precision-03.json; evidence/notes/nodes/N016/research_analysis_v1.md.",
    "question": "Do the small immediate precision-loss effects persist when native-valued and four-bit branches develop their own residual, support and optimizer histories?"
  }
]
```

<a id="appendix-n021"></a>

### N021

[返回正文中的 N021](#n021)

#### 研究者：问题、设计与判断

来源：[研究记录 research.json](raw-all-nodes/notes/nodes/N021/research.json)。

**`question`**

> Does relaxing one-of-four selection to two-of-eight at unchanged selected-value count and identical quantization scales convert reduced omission error into better quality at tolerable complete-step cost?

**`origin.selection_rationale`**

> N019 Research Analysis v1 reports passing development3.509574, transfer3.620144, vision74.98%, and standardized Final111.549/121.400ms. Same-state probes find quantization/omission SSE only1.16-3.78%, motivating selection rather than another precision reduction. Unlike N017/N020 elongated residual delivery, this directly tests a representational bottleneck in the strongest passing sparse branch. N019 full-H effects reverse between onset/endpoints, so omission reduction is a falsifiable learning hypothesis rather than a quality guarantee.

**`origin.parent_response`**

> Refine parent's remaining omission-dominated representation while keeping precision and state recurrence fixed; not a direct answer to Q1 native-versus4bit evolving-history continuations, hence problem_ref null. N019 shows large actual increment differences can coexist with small one-step loss effects, so assess from-scratch quality separately from same-input geometric dominance.

**`origin.hypothesis`**

> N019's dominant omission cost partly comes from mandatory selection in each four-coordinate subgroup. Pooling two neighboring quotas permits better allocation without changing density, scale domains, coefficient precision, aggregation or EF. Compact six-bit ordered-pair supports should buy this flexibility for 14.3% more packet bytes, preserving practical cost while improving learning.

**`origin.delta`**

> Replace N019 top1-of4 by deterministic top2-of8 on compensated FP32 input. Preserve25% selected slots, per128-coordinate max/7 FP32 scales, symmetric nearest4bit values, rank-order FP32 worker-packet mean, continuous composed FP32EF, prefixes and all optimizer behavior. Pack four ordered pairs of three-bit positions into3bytes:12support+16value+4scale=32bytes per128 versus28. Top-k/block sparsification and composed sparsity/quantization/EF are established (Qsparse-local-SGD, https://arxiv.org/abs/1906.02367; Rethinking gradient sparsification, https://papers.neurips.cc/paper_files/paper/2021/hash/447b0408b80078338810051bb38b177f-Abstract.html). No new primitive/convergence claim; refinement tests nested local support families with a tightly bounded real metadata premium.

**`origin.risk`**

> Improved same-input reconstruction may fail to improve optimizer response or evolving training histories. Greater concentration can change worker overlap, residual ages and BF16 updates. Metadata and larger local selection/decoding work may erase cost value. Normal-arithmetic nested-family reasoning is not a theorem for all native FP32 subnormal/overflow inputs. Historical parent results are single-seed context, not paired causal attribution.

**`origin.falsification_criteria`**

> Reject implementation if packet/support/EF/aggregation/continuation or convolution checks fail. On normal same-input probes, failure to lower omission/composed SSE weakens the targeted support-family explanation. Development failure of fixed1.05dense gate rejects nomination. Predict development loss at least0.003 below historical N019 and complete-step times within7% of its Final111.549/121.400ms; absent quality improvement or greater cost weakens practical hypothesis even if formal gates pass.

**`iterations[0].design.method`**

> For each bucket after inherited dense prefix, H=float32(g)+e. Divide each128-coordinate block into16 groups of8 (zero-pad tails); choose largest and second-largest absolute H with lowest-index tie break. Quantize32 selected values with identical parent max(abs(H))/7 FP32 scale, symmetric integer levels-7..7 and nearest-even rounding. Encode two3bit positions per group, four6bit group codes into3bytes; send32byte packets via byte AllGather. Decode each worker independently, sum FP32 in rank order, divide by world and cast to native gradient dtype before inherited clipping/optimizer. e_next=H-decoded_local_message with no reset. All heads/embeddings/vectors/convolutions participate. Prefix1000 language (supplied timing warmup) and4000vision; no RNG added. Persistent fields, bucket-layout guard, checkpoint rules and per-step telemetry inherited; period1.

**`iterations[0].design.mechanism`**

> Parent feasible supports have exactly one slot in each4, a strict subset of two slots in each aligned8; thus same-input unquantized retained energy cannot decrease. Both schemes keep each128-block absolute maximum, giving identical quantization scale. In ideal arithmetic quantization gain x^2-(x-Q_s(x))^2 is nondecreasing in|x|, so selecting top2 also minimizes the composed error in the enlarged family at the fixed scale. Native finite arithmetic will be checked separately without universal claim. Rival: parent structure regularizes delivery or worker coverage, so better local error has no durable quality benefit. Cost rival: metadata and codec work dominate any useful quality gain.

**`iterations[0].design.predictions`**

> Mechanism: identical block scales and25% slots; two-of-eight has nonincreasing omission/composed SSE on matched normal H, strict benefit on imbalanced neighboring4groups; practical saved-state omission improves by at least5% relative on one prespecified endpoint probe, otherwise local-quota bottleneck is small. Quality: pass development and achieve at least0.003 lower loss than historical N0193.509574; all frozen Final gates remain required. Cost: packet32/28=1.142857 parent bytes, complete-step BF16/FP32 within7% of historical111.549/121.400ms, no claim of faster steps from fewer errors.

**`iterations[0].design.tests`**

> Before admission, independent scalar packet/EF checks for BF16/FP32, tails, zeros, ties, subnormals and outliers; repeated CPU DDP state/checkpoint and matrix+convolution checks. Run fixed development from scratch, pausing at1000 to test actual CUDA codec/DDP before compressed continuation. Managed CUDA compare scalar/CPU expected bytes, local residuals, rank-order reconstructed gradients and several optimizer steps, with native repeat control. At completed candidate state compare parent1of4 and candidate2of8 on identical H and128scales, quantify omission, quantization, composed SSE, support overlap and metadata; label checkpoint geometry conditional, not causal learning attribution. Use fixed dev timing for practical cost and retain all outcomes; fresh Final only after freeze. One primary trajectory; revise only within quota-pooling hypothesis on evidence, never from Final feedback.

**实验后的选择理由。** 以下来自顶层 `selection_rationale`，与上面的初始方案分开阅读。

**`selection_rationale`（节选）**

> n021-complete1 finishes4000 updates with quality_pass=true, final loss3.506375204330183:0.003198795670 below historical Parent3.509574, narrowly meeting registered<=3.506574 by0.0001988. This is one-seed historical evidence, not replicated superiority. n021-geometry1 completed exit0 on retained endpoint: exact source identity/common128-scale bytes/local EF recurrence across all8buckets, both inputs,4ranks. Primary predefined validation240000+rank512,batch32/rank, pooled all32rank/bucket rows gives15.093516% omission reduction versus >=5% prediction,14.469328% composed-local reduction. Secondary actual native packet mean versus diagnostic FP64 mean(H) gives14.818771% global SSE reduction (normalized0.2887875440 to0.2459927784), while selected union changes0.6255818687 to0.6252702790. Saved-batch omission/global reductions10.165120%/10.406260%. Global metrics verified identical across ranks and counted once/bucket. These support conditional representation improvement, not optimizer response, evolving-history or causal learning attribution; smaller diagnostic batches and unverified formal-data overlap remain limitations. n021-timing1 eligible/comparable complete period1 coverage400events/rank across2repetitions/dtype:115.664381ms BF16/128.007471ms FP32, geometric dense speed1.551556753x. Compared with registered historical Parent111.549/121.400ms on verified matching GPU/topology/NUMA/NCCL,3.6893%/5.4427% slower satisfies within7% allowance. Packet inputs32/28=1.142857, no Parent step-speed gain or critical-path attribution claimed.

**`selection_rationale`（节选）**

> No justified within-question revision needed after all initial numerical predictions met; no extra group-size sweep.

#### 分析后的交接：新增认识与下一步问题

来源：[交接记录 handover.json](raw-all-nodes/notes/nodes/N021/handover.json)。

**`question`**

> Does relaxing one-of-four selection to two-of-eight at unchanged selected-value count and identical quantization scales convert reduced omission error into better quality at tolerable complete-step cost?

**`practical_verdict`**

> solved

**`mechanism_verdict`**

> partially_solved

**`new_information`**

```json
[
  "N021 converts the inherited omission-dominance observation into a controlled support-family refinement: unchanged nominal density and scales produce lower reconstruction error and passing quality at a 14.3% packet premium and approximately 2–5% historical-parent Final step-time premium. This adds a measured tradeoff, without establishing statistical superiority or a new compression primitive. Sources: evidence/spec.md; evidence/notes/nodes/N019/research_analysis_v1.md; evidence/notes/nodes/N021/research.json; evidence/eval_logs/44418c701d22a8c33e25476e88de7a5d7f1da95d/final-dd14a8afe9333a40046b854feb61ea79/timing-result.json.",
  "Independent interventions show that the geometric advantage persists at compression onset and both language endpoints, while producing large realized update changes and predominantly favorable, but non-uniform, immediate loss effects. The zero-EF onset counterexample narrows explanations based solely on accumulated sparse residuals or clipping. This advances the omission question; it does not answer N019's separate native-versus-four-bit evolving-history question. Sources: diagnostics/N021-research-v1/records/n021-analyzer-update-01/results/onset-update.json; diagnostics/N021-research-v1/records/n021-analyzer-update-03/results/development-update.json; diagnostics/N021-research-v1/records/n021-analyzer-update-04/results/transfer-update.json; evidence/notes/nodes/N019/research_analysis_v1.md."
]
```

**`follow_up_questions`**

```json
[
  {
    "discriminator": "From the shared step-1000 checkpoint, run short, fixed-horizon continuations of the existing one-of-four and two-of-eight rules on the exact same subsequent training stream, restoring matching model, optimizer, scheduler, RNG, world size and bucket layout. Let each branch evolve its own EF and supports. Compare early versus later loss on locked separate probes alongside residual divergence and support disagreement. Persistent or growing quality separation would support a history-mediated benefit; disappearance or reversal would favor transient conditional effects. Sources: code/44418c701d22a8c33e25476e88de7a5d7f1da95d/diagnostic_checkpoint.py; diagnostics/N021-research-v1/records/n021-analyzer-update-01/results/onset-update.json.",
    "id": "Q1",
    "importance": "Same-state reconstruction improves consistently, immediate loss improves in five of six comparisons, and historical final quality is favorable. These observations still cannot distinguish a durable feedback-history benefit from transient local effects and single-trajectory variation. Resolving that distinction would determine how strongly omission reduction should guide later design. Sources: evidence/notes/nodes/N021/research.json; diagnostics/N021-research-v1/records/n021-analyzer-update-01/results/onset-update.json; diagnostics/N021-research-v1/records/n021-analyzer-update-03/results/development-update.json; diagnostics/N021-research-v1/records/n021-analyzer-update-04/results/transfer-update.json.",
    "question": "Does quota pooling produce a sustained quality advantage when the two support rules develop independent residual, support and optimizer histories?"
  }
]
```

<a id="appendix-n024"></a>

### N024

[返回正文中的 N024](#n024)

#### 研究者：问题、设计与判断

来源：[研究记录 research.json](raw-all-nodes/notes/nodes/N024/research.json)。

**`question`**

> Can combinatorial support coding make a larger local sparsity quota improve the quality-cost tradeoff without increasing the parent packet size?

**`origin.selection_rationale`**

> N021 Research v1 confirms11.08-14.75% local composed SSE and11.16-15.85% global SSE improvements from one-of-four to two-of-eight; passing development3.506375, transfer3.605812, vision75.24% incurred32 vs28bytes. N019 omission dominates rounding (wisdom W15). Choose eligible N021 Research SHA44418c701d22a8c33e25476e88de7a5d7f1da95d to test whether metadata co-design can remove the next quota expansion byte penalty. Historical endpoints are navigation, not a matched new quality comparator.

**`origin.parent_response`**

> No direct handover question: N021 Q1 asks authentic independently evolving histories of its existing support rules. This REFINE instead deepens the same quota mechanism via a new support representation and larger quota at identical packet size. From-scratch trajectory plus matched same-state geometry tests new design, but does not resolve Q1 causal history attribution.

**`origin.hypothesis`**

> N021 two-of-eight still wastes selected slots on locally weak halves. Pooling four-of-sixteen reduces this restriction, while an eleven-bit combinatorial support index fits all 1820 unordered supports into the existing32-byte/128-coordinate packet. Reduced omission can preserve or improve quality at the same transport volume if selection/unranking overhead remains modest.

**`origin.delta`**

> Replace two-of-eight ordered-pair6bit supports with top4-of16, tie lower coordinate, sorted by coordinate before quantization/packing. Colexicographic index r=sum_j binom(p_j,j+1), 0<=r<1820, uses11bits per16. Eight supports occupy11bytes per128; byte11 zero pads, bytes12:28 hold32 signed4bit coefficients, bytes28:32 hold unchanged FP32 max/7 scale. Same32bytes,25% selected slots, local composed EF and rank-order FP32 gathered mean as N021. Closest Qsparse-local-SGD(arxiv1906.02367) establishes sparsify/quantize/EF; combinatorial enumerative coding is established. Contribution is their support-budget co-design for pooled structured gradient quotas, not a new TopK, EF, combinadic primitive or convergence claim.

**`origin.risk`**

> Larger support families can lower ideal distortion without improving Muon/AdamW learning. Selection requires more comparisons; support unranking/lookup adds cost and may erase equal-byte benefit. Native FP32 subnormals and BF16 updates need checks; rank-order aggregate and optimizer recipes unchanged. Same-input SSE does not prove global SSE monotonicity or trajectory benefit.

**`origin.falsification_criteria`**

> Reject implementation on scalar packet, continuation, tail, tie, subnormal, matrix/convolution or distributed-state failures. Expect >=5% mean local composed SSE improvement over parent on fresh locked probe inputs; <2% weakens practical omission claim. Expect dev<=3.51 and mandatory<=1.05dense; quality gains are uncertain. Fixed complete-step mean >1.15 times historical N021114.183/127.303ms undermines practical equal-payload route. Distinguish unchanged payload from actual end-to-end speed.

**`iterations[0].design.method`**

> After unchanged language1000/vision4000 dense prefix, H=fp32(g)+localFP32EF per flattened bucket. Pad each128 domain with zeros, select top4 absolute H per16 with ties lower index, sort four positions increasing, use common128 max/7 FP32 scale and signed nearest-even q in[-7,7], minimum-positive-subnormal scale fallback inherited. Encode r=sum binom(p_j,j+1) in11bits for each of8 groups:11supportbytes,1zero pad,16nibblebytes,4scale bytes=32. One AllGather worker-local byte packets; unrank support, decode q*scale; rank-order FP32 sum/world then cast to gradient. EF=H-decoded local, no reset. Persistent fields identical parent residual/bucket metadata/counters, checkpoint restoration unchanged. All matrix/vector/head/conv gradients participate; unchanged clipping/optimizers/seeds/training/timing.

**`iterations[0].design.mechanism`**

> N021 shows quota restrictions matter beyond density/union coverage, but wider support normally costs bits. Coordinate-ordered combinatorial representation removes permutations and fits C(16,4)=1820 supports in11bits versus parent two6bit pairs per16. Parent support family is contained in4of16; same128 scale and nearest quantization imply ideal real-arithmetic omission/composed SSE cannot increase. Native arithmetic, aggregation cancellation, EF history and nonlinear optimizer effects prevent extending this into a quality theorem. Rival: reduction is too small, or codec overhead outweighs fixed transport.

**`iterations[0].design.predictions`**

> Mechanism: exhaustive1820 support rank/unrank roundtrip, scalar/CUDA packet and EF agreement, equal32byte payload and scale on matched parent inputs; >=5% mean local composed SSE reduction on locked fresh probes, with native exceptions reported rather than hidden. Quality: fixed completed dev loss<=3.51, aim below historical3.506375; gate<=1.05dense. Cost: same gathered packet bytes per bucket, no extra collective/state; complete BF16/FP32 steps<=1.15 times historical N021114.183/127.303ms; speedup not guaranteed and historical comparisons qualified.

**`iterations[0].design.tests`**

> CPU independent scalar combinadic/packet/reference on BF16/FP32 shapes, tails/ties/zeros/subnormals/outliers and multi-step state; actual2/4rank CPU DDP matrix+conv/checkpoint continuation where feasible. Archive checks before managed execution. Pause at1000 for managed4GPU codec/state/shape differentials and matched same-input parent geometry using newly generated fixed-seed probes; geometry is conditional not causal quality. Finish unchanged4000-update development trajectory if valid; optional fixed350M timing to discriminate equal-byte compute overhead. Nominate only completed passing development; Final fresh timing/transfer/vision follow frozen policy. Retain failures and untested cases.

**实验后的选择理由。** 以下来自顶层 `selection_rationale`，与上面的初始方案分开阅读。

**`selection_rationale`（节选）**

> Fixed4000update llama130m_muon development n024-complete1/quality-result.json: final_eval_loss3.5053978187364248, quality_pass true, completed status; original<=3.51 prediction met. Historical N0213.506375 differs by-.000977 only: no replicated or causal superiority claim. Mechanism predictions supported in bounded same-H tests: onset n024-geometry-onset/records/n024-geometry-onset/results/geometry-{0,1,2,3}.json and endpoint analogous n024-geometry-endpoint results under eval_logs/a8c72f04ac1e59d1a450123a99a46afef7997eb5/.32rank/bucket rows perphase, identical scales and packet lengths, zero local native dominance violations. Local composed SSE falls8.83694%/10.14640%, global native SSE9.63508%/10.10720%, exceeding5% prediction. Endpoint uses authentic candidate EF, onset zero EF; locked separate validation260000+rank*512 batch32, not parent independent histories. Selected support union falls.4965%/.2233%, so coverage expansion is not explanation. Selected-value quantization SSE RISES.8731%/.6686% while omission falls9.0293%/10.6440%; claim composed fidelity improvement, not every error component. No optimizer-loss shadow or vision mechanism probe, no causal completed-quality interpretation; native finite checks do not prove universal real-arithmetic theorem in FP32. Fixed development timing n024-timing1/timing-result.json performance-eligible, complete400events/rank/cell and2reps/dtype, means119.864780ms BF16/122.632331ms FP32 within1.15x historical N021 bound. BF16 spread8.0586%, FP32.0458%; cross_topology against dense and historical-parent comparison limit speed attribution. Equal bytes do not establish equal cost; no repeat chosen for speed.

**`selection_rationale`（节选）**

> No further revision is justified by current evidence: candidate satisfies registered quality/geometry/cost predictions; remaining questions concern independent histories, replication, native extremes and cost attribution, rather than a diagnosed candidate defect. Freeze compression policy (all arrays, language prefix1000 and vision4000,25percent slots,4of16/128scale/32byte packet,period1) before fresh mandatory Final timing and both quality tasks. Final feedback must not reopen development.

#### 分析后的交接：新增认识与下一步问题

来源：[交接记录 handover.json](raw-all-nodes/notes/nodes/N024/handover.json)。

**`question`**

> Can combinatorial support coding make a larger local sparsity quota improve the quality-cost tradeoff without increasing the parent packet size?

**`practical_verdict`**

> solved

**`mechanism_verdict`**

> partially_solved

**`new_information`**

```json
[
  "N024 extends the quota-pooling investigation beyond N021’s packet-size premium: a larger support family achieves approximately 9–10% lower conditional reconstruction error at the same packet size, while meeting the registered quality and cost predictions. This establishes a feasible additional representation tradeoff, without establishing a new compression primitive or statistically superior parent frontier. Sources: evidence/diagnostics/N024-research-N024/attachments/n024-locked-geometry/support-budget.txt; evidence/notes/nodes/N024/research.json; evidence/notes/nodes/N021/research_analysis_v1.md.",
  "Independent interventions narrow the link between quota fidelity and learning: six geometric improvements produce substantial actual-update changes, yet immediate fresh-probe loss favors each rule three times. Exact repeat controls and endpoint reversals without clipping preserve the representation result while rejecting uniform immediate-loss ordering for the tested states. The inherited question about independently evolving histories remains open. Sources: diagnostics/N024-research-v1/records/n024-analyzer-update-phases-02/results/update-v2-onset.json; diagnostics/N024-research-v1/records/n024-analyzer-update-phases-02/results/update-v2-development.json; diagnostics/N024-research-v1/records/n024-analyzer-update-phases-02/results/update-v2-transfer.json; evidence/notes/nodes/N021/research_analysis_v1.md."
]
```

**`follow_up_questions`**

```json
[
  {
    "discriminator": "Branch the existing two support rules from the shared step-1000 checkpoint for a short prespecified continuation on the exact subsequent training stream and formal batch size. Restore matching model, optimizer, scheduler, RNG and bucket layout; let each branch retain its own EF and optimizer history. Compare early and later loss on locked separate probes, alongside reconstruction error and residual divergence, with an identical-rule repeat control. Sources: code/a8c72f04ac1e59d1a450123a99a46afef7997eb5/diagnostic_checkpoint.py; evidence/eval_logs/a8c72f04ac1e59d1a450123a99a46afef7997eb5/n024-prefix1/checkpoints/llama130m_muon/step-00001000/manifest.json.",
    "id": "Q1",
    "importance": "Consistent fidelity gains coexist with mixed immediate-loss effects and very small favorable historical language differences. A sustained advantage would strengthen quota relaxation as a learning-relevant design principle; disappearance or reversal would favor conditional update redistribution as the explanation. Sources: evidence/notes/nodes/N024/research.json; diagnostics/N024-research-v1/records/n024-analyzer-update-phases-02/results/update-v2-onset.json; diagnostics/N024-research-v1/records/n024-analyzer-update-phases-02/results/update-v2-development.json.",
    "question": "Does the equal-byte four-of-sixteen rule produce a sustained quality advantage over two-of-eight when their residual and optimizer histories evolve independently?"
  }
]
```

<a id="appendix-n033"></a>

### N033

[返回正文中的 N033](#n033)

#### 研究者：问题、设计与判断

来源：[研究记录 research.json](raw-all-nodes/notes/nodes/N033/research.json)。

**`question`**

> Can a guarded equal-wire choice between top4of16 Q4 and top5of16 Q3 trade precision for less omission, improving sparse gradient reconstruction while retaining fixed-gate quality and practical runtime?

**`origin.selection_rationale`**

> Select eligible N024 Research a8c72f04ac1e59d1a450123a99a46afef7997eb5. Its Research Analysis v1 establishes roughly9-10percent conditional error gain from quota pooling, development3.505398, transfer3.603937 and vision75.66percent, but mixed immediate-loss ordering. N025/28/29 coefficient refinements give much smaller total-error gains. Testing increased selected count under a precision tradeoff addresses a different limitation from further quota pooling.

**`origin.parent_response`**

> Property-based refinement of N024 equal-wire representation, not an answer to Q1 about independently evolving top2of8 versus top4of16 histories. Conditional matched-H diagnostics will be labeled as such. This expands sparsity density at the expense of precision while keeping parent option available.

**`origin.hypothesis`**

> N024 omission dominates its value-rounding error. At exactly32bytes per128 coordinates, eight13-bit top5of16 support ranks plus forty3-bit values and one32-bit scale fit256bits. Their lower precision may be worthwhile on moderately spread inputs; actual decoded-error selection retains top4Q4 for outlier-dominated inputs. This expands rate-distortion choices without extra transport or history.

**`origin.delta`**

> Same32byte packet and FP32 EF. Compare parent top4of16 signedQ4 max/7 to top5of16 signedQ3 max/3 using exact native-FP32 residuals and ordered FP64 SSE. Alternative packs8x13bit colex supports in bytes0:13 and40x3bit codes in bytes13:28. Negative scale sign tags alternative; parent format positive. Guard strict, ties parent. No new collective or predictor. JointSQ CVPR2024 and Qsparse-local-SGD NeurIPS2019 establish joint sparsification/quantization; claim limited to equal-wire dual-format construction and evidence, not invention of joint allocation or EF.

**`origin.risk`**

> Fifth coefficients may add little energy; max/3 quantization may be too coarse. Guard adds scoring and codec costs. Worker cancellation can reverse local improvement, and nonlinear Muon can reverse loss ordering. Mode decisions may be unstable; local gains need not translate to final quality. Decode tables and divergent modes may dominate timing.

**`origin.falsification_criteria`**

> Any format, padding, residual, rank-mean or dtype failure invalidates implementation. Predict at least2percent local composed SSE reduction and1percent aggregate gain at compression onset and development endpoint; below0.5percent local gain weakens relevance. Predict passing fixed1.05 dense-relative quality, target development<=3.51. Predict standardized timing within20percent of historical N024115.259/122.048ms BF16/FP32, with cross-topology limits. Quality and runtime assessed separately.

**`iterations[0].design.method`**

> For each padded128-coordinate H=fp32(g)+e, rank by abs with low-index ties in8 contiguous groups16. OptionA parent selects4/group, max/7 FP32 scale, nearest-even clamp[-7,7],32Q4 values and8eleven-bit colex supports with byte11 zero. OptionB selects5/group, max/3 FP32 scale, nearest-even clamp[-3,3],40Q3 values,8thirteen-bit colex ranks. Both32bytes, scale bytes28:32; negative scale sign tagsB, positive tagsA including zero. Compute decoded FP32 residual coordinatewise, square in FP64, ordered sum over16 coordinates and then8 groups; chooseB strictly smaller, tiesA. EF=H-local_decode. Gather worker packets, rank-order FP32 sum/world then native cast. Persistent state unchanged; all matrices/convolutions flatten identically. Dense prefixes unchanged, period1.

**`iterations[0].design.mechanism`**

> Top4 quota still omits the fifth-largest coordinate. Allocating fewer coefficient bits can afford an extra selected slot without more transport; conditional guard handles outlier-sensitive precision loss. Rival: fifth coefficients are too small, or improved local SSE changes aggregate/optimizer dynamics adversely. A representation union guarantees only conditional local error nonincrease under matching scoring arithmetic, not global error or learning ordering. Known joint sparsification/quantization precedents bound novelty.

**`iterations[0].design.predictions`**

> Mechanism: both modes occur on locked synthetic spread/outlier inputs; packet remains32bytes and conditional local SSE never exceeds parent; >=2percent local and>=1percent aggregate SSE gains on real-H onset/endpoint. Quality: full4000step development passes fixed1.05 dense gate, target<=3.51; no monotone immediate-loss claim. Cost: complete-step BF16/FP32 within20percent of historical N024115.259/122.048ms, retaining hardware caveats; guard/selection costs may erase gains. Final transfer and vision remain frozen-contract robustness tests.

**`iterations[0].design.tests`**

> CPU exact-format oracle, exhaustive colex coverage for4368 supports, partial packets, zeros/ties/outliers/subnormals and BF16/FP32; multi-step EF and matrix/convolution flattening. Managed four-rank CUDA compare packet/EF/decode/mean against CPU oracle including both modes, hook transitions, checkpoint restoration. At paused step1000 and endpoint4000, matched real-H candidate vs parent local/global SSE, mode rates and omission/rounding decomposition on declared probe stream, without mutating saved state. Full from-scratch development and optional fixed timing separate feasibility from conditional geometry. Parent historical quality not a causal comparator.

**实验后的选择理由。** 以下来自顶层 `selection_rationale`，与上面的初始方案分开阅读。

**`selection_rationale`（节选）**

> n033-complete3 finished fixed4000 updates, final loss3.502507457896164, quality_pass=true, stronger<=3.51 target met.

**`selection_rationale`（节选）**

> Original representation predictions supported on locked onset1000/endpoint4000 probes: local SSE reductions17.356-17.379/13.952-14.007percent vs>=2 prediction; native aggregate22.732-22.754/14.979-15.192percent vs>=1;32byte packets, both modes, finite outputs, exact repeats. Additional post-onset fresh60000/80000 guard probe supports its useful function beyond fixedtop5: local gains10.570-10.996percent and aggregate10.861-10.941percent over forcedtop5. These are matched inputs conditional on candidate histories, no causal quality superiority or evolved-counterfactual claim; formal validation overlap unverified. n033-timing3 completed performance_eligible at122.518616ms BF16/124.399136ms FP32, within20percent of historical N024115.259/122.048; observed overhead6.30/1.93percent is unpaired, BF16 spread5.893percent and cross_topology warning retained. Dense-relative speedups1.252/1.868 are measured, not an additional nomination gate. Historical parent loss3.505398 differs only-0.002891, not strong quality-superiority evidence.

**`selection_rationale`（节选）**

> Freeze selection and run fresh mandatory Final timing, language transfer and vision without tuning from feedback.

#### 分析后的交接：新增认识与下一步问题

来源：[交接记录 handover.json](raw-all-nodes/notes/nodes/N033/handover.json)。

**`question`**

> Can a guarded equal-wire choice between top4of16 Q4 and top5of16 Q3 trade precision for less omission, improving sparse gradient reconstruction while retaining fixed-gate quality and practical runtime?

**`practical_verdict`**

> solved

**`mechanism_verdict`**

> partially_solved

**`new_information`**

```json
[
  "N033 extends the equal-byte investigation from quota pooling to density–precision allocation: approximately 14–17% lower conditional local error than top4-Q4 accompanies passing fixed quality and cost predictions. This establishes another feasible representation tradeoff, without establishing a superior parent frontier. Sources: evidence/spec.md; evidence/eval_logs/2410afc4f56b989b4040e0b9930011dfbf428102/n033-geometry-onset3/records/n033-geometry-onset3/results/geometry-onset.json; evidence/eval_logs/2410afc4f56b989b4040e0b9930011dfbf428102/n033-geometry-endpoint3/records/n033-geometry-endpoint3/results/geometry-endpoint.json; evidence/notes/nodes/N024/research_analysis_v1.md.",
  "The guard has measurable conditional value beyond a fixed denser format: approximately 11% lower local and aggregate error on fresh endpoint slices rejects the negligible-guard rival there. Whether that fidelity advantage matters to learning remains open, as does N024’s inherited independent-history question. Sources: evidence/eval_logs/2410afc4f56b989b4040e0b9930011dfbf428102/n033-guard-endpoint3/records/n033-guard-endpoint3/results/guard-endpoint.json; evidence/notes/nodes/N024/research_analysis_v1.md.",
  "The arithmetic investigation identifies two separate failure sites: subnormal residual conversion can alter mode selection, and floating sign tagging can erase transmitted scale magnitude even after EF is corrected. Both corrections are necessary for the tested packet/EF consistency; their practical training impact was not isolated. Sources: evidence/eval_logs/a14aeb5bce87326fe6f47419415640c964b916f8/n033-conversion-cause2/records/n033-conversion-cause2/results/conversion-cause-0.json; evidence/eval_logs/a14aeb5bce87326fe6f47419415640c964b916f8/n033-conversion-sign-cause2/records/n033-conversion-sign-cause2/results/conversion-cause-0.json; code/2410afc4f56b989b4040e0b9930011dfbf428102/comm_hooks/sparse_q4_hook.py."
]
```

**`follow_up_questions`**

```json
[
  {
    "discriminator": "From the shared step-1000 checkpoint, compare short prespecified continuations of guarded, forced-top5 and forced-top4 operations on the exact subsequent training stream at the formal batch size. Restore matching model, optimizer, scheduler, RNG and bucket layout; let each branch retain its own EF and optimizer history. Include an identical-guard repeat and locked separate probe documents. Compare sustained probe-loss ordering alongside compensated-input error, fresh-gradient delivery error and actual stored updates. This distinguishes a learning-relevant fallback from a conditional representation gain that disappears or reverses through history. Source: evidence/eval_logs/2410afc4f56b989b4040e0b9930011dfbf428102/n033-onset3/checkpoints/llama130m_muon/step-00001000/manifest.json.",
    "id": "Q1",
    "importance": "The guard improves endpoint reconstruction substantially, but historical quality differences are small and mixed, and measured runtime exceeds the historical parent. Resolving whether precision-sensitive fallback improves learning would change the assessment of its practical value. Sources: evidence/eval_logs/2410afc4f56b989b4040e0b9930011dfbf428102/n033-guard-endpoint3/records/n033-guard-endpoint3/results/guard-endpoint.json; evidence/notes/nodes/N024/research_analysis_v1.md.",
    "question": "Does the guard’s conditional fidelity advantage over fixed top5 persist as a learning advantage when EF and optimizer histories evolve independently?"
  }
]
```
