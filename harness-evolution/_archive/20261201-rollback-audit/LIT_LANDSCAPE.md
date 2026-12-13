# Harness Evolution 文献地图

检索日期 2026-12-01。八组 arXiv API 检索共返回 470 条，按无版本 arXiv ID 去重后为 367 条。按能否代表方法转折、提供强基线或直接削弱候选创新点，目的性选取 24 篇，冻结版本并分两组提取。近半年检索限定 2026-06-01 至 12-01，按提交日期截取前 70 条；检索总量超过截取量，不能据此声称穷尽。API 查询式、排序、原始摘要、辅助来源返回码和覆盖回执均保存在 `idea-stage/evidence/`。目录中的日期为首次提交日，引用保留读到的版本。表内观察均为论文作者报告。

## 从可编辑对象到评估问题

| 阶段 | 可以改什么 | 如何知道改动有效 | 尚待辨认的效应 |
|---|---|---|---|
| 2024 接口与工作流 | SWE-agent 设计仓库接口；Agentless 固定定位、修补、验证；ADAS 搜索代理代码；AFlow 搜索工作流 | 以任务成败比较设计；AI Agents That Matter 提出成本、留出集与复现要求 | 工作流搜索、简单固定策略和额外采样需要共同对照 |
| 2025 自修改与持久上下文 | DGM 维护候选分支并修改代码；ACE 增量更新策略手册 | 后续任务检验可继承更新 | 写入记忆、实际触发、执行成功是三个事件 |
| 2026 外环、内环与权重 | Meta-Harness 让外环读取历史代码与轨迹；AHE 追踪编辑预期；Co-Harness 交替修改结构和权重 | 跨模型、跨任务或交替训练后的比较 | 改动提出者与消费者分离；权重更新增加混杂及成本 |
| 2026 归因与迁移 | Harness-Bench 对比模型与框架；HDA 分解过拟合与额外采样；HarnessLens 选择行为相关验证题；TransHarness 筛选可迁移干预 | 等反馈预算、独立任务、冻结干预的跨基准表现 | 已观察到迁移与不迁移；具体更新上线前应买多少目标端证据仍是不同的决策 |
| 科研与长期执行 | AARRI-Bench 覆盖科研判断；Demystifying the Autoresearch Harness 消融上下文与技能管理；EvoUndo 检验撤销 | 过程、产物、恢复状态可以分开记录 | 编码任务的隐藏测试不能代表科研判断，恢复机制的存在也不能代表最终恢复 |

## 争议与可检验空白

- **G1 单次发布决策。** Rethinking the Evaluation 在终端与游戏得到不同结论，HDA 将残余解释为可泛化收益的上界，TransHarness 则用独立演化集展示迁移。三者使用的任务、干预和估计对象不同。候选问题是冻结一个父子版本后，在有限目标端预算下，能否降低错误采用的损失，并给出拒绝发布的代价。
- **G2 验证盲区。** HarnessLens 已提出行为相关的选择性验证；Phantom Guardrails 已研究并不存在的错误。进一步要问的是挑选验证样本会漏掉哪些原先成功、修改后失败的任务，以及保留少量随机抽查能否改变决策。须与经典抽样理论和回归测试选择比较。
- **G3 持久状态与恢复。** EvoUndo 与 50 个系统的恢复证据研究已经覆盖反事实撤销和真实故障报告。更窄的问题是升级后回滚代码却保留旧版写入状态时，后续任务还能否恢复。需要区分平台不可逆副作用与可恢复记忆。
- **G4 科研评估的外推。** 已有科研生命周期基准和 autoresearch 消融；更换评分器、输入材料和阶段后，针对旧评分器优化的修改能否保留，其结论取决于独立可核实的真值。

以下 24 篇为版本化书目。每篇的作者、版本与来源见对应 wiki 卡片。核心结论来自冻结摘要，重点工作的引言、相关工作和局限节摘录可回查 `paper-sections.json`。

- John Yang et al. (2024), *SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering*. 仓库导航、编辑、测试接口决定可执行动作。强制相同工具可能改变被测系统。 [arXiv 2405.15793v3](https://arxiv.org/abs/2405.15793v3)

- Chunqiu Steven Xia et al. (2024), *Agentless: Demystifying LLM-based Software Engineering Agents*. 固定三阶段修补管线提供简约基线。题面质量和补丁泄露会影响比较。 [arXiv 2407.01489v2](https://arxiv.org/abs/2407.01489v2)

- Sayash Kapoor et al. (2024), *AI Agents That Matter*. 联合评估成本、准确率、留出集及复现。等预算评估有早期先例。 [arXiv 2407.01502v1](https://arxiv.org/abs/2407.01502v1)

- Shengran Hu et al. (2024), *Automated Design of Agentic Systems*. 元代理读取设计档案并编写代理程序。跨模型评估已有先例。 [arXiv 2408.08435v2](https://arxiv.org/abs/2408.08435v2)

- Jiayi Zhang et al. (2024), *AFlow: Automating Agentic Workflow Generation*. 在可执行工作流空间用 MCTS 与执行反馈搜索。需区分工作流级与单次修改级收益。 [arXiv 2410.10762v4](https://arxiv.org/abs/2410.10762v4)

- Jenny Zhang et al. (2025), *Darwin Godel Machine: Open-Ended Evolution of Self-Improving Agents*. 分支档案支持编码代理修改自身代码。最终分数不能识别每个编辑的迁移效应。 [arXiv 2505.22954v3](https://arxiv.org/abs/2505.22954v3)

- Qizheng Zhang et al. (2025), *Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models*. 生成、反思、整理并增量更新策略手册。记忆更新不保证成功调用。 [arXiv 2510.04618v3](https://arxiv.org/abs/2510.04618v3)

- Yoonho Lee et al. (2026), *Meta-Harness: End-to-End Optimization of Model Harnesses*. 文件系统向外环公开历代代码、轨迹及得分。留出模型和历史轨迹不构成独立创新。 [arXiv 2603.28052v1](https://arxiv.org/abs/2603.28052v1)

- Jiahang Lin et al. (2026), *Agentic Harness Engineering: Observability-Driven Automatic Evolution of Coding-Agent Harnesses*. 可编辑组件与轨迹摘要配合编辑效果核对。跨模型迁移已报告。 [arXiv 2604.25850v5](https://arxiv.org/abs/2604.25850v5)

- Yilun Yao et al. (2026), *Harness-Bench: Evaluating Agent Harnesses across Models and Realistic Workflows*. 共享预算与环境下比较原生 harness、模型、结果与成本。整体配置的对比不能识别具体父子修改。 [arXiv 2605.27922v2](https://arxiv.org/abs/2605.27922v2)

- Minhua Lin et al. (2026), *Harness Updating Is Not Harness Benefit: Disentangling Evolution Capabilities in Self-Evolving LLM Agents*. 分离产生更新的模型与受益模型。须区分未激活和未遵循更新。 [arXiv 2605.30621v2](https://arxiv.org/abs/2605.30621v2)

- Jiayu Wang et al. (2026), *Act As a Real Researcher: A Suite of Benchmarks Evaluating Frontier LLMs and Agentic Harnesses in Research Lifecycle*. 以细粒度科研场景评价判断与研究过程。编码验证不能直接外推至科研。 [arXiv 2606.07462v1](https://arxiv.org/abs/2606.07462v1)

- Yike Wang et al. (2026), *Rethinking the Evaluation of Harness Evolution for Agents*. 以等反馈预算比较测试时搜索并评测留出任务。终端与长时游戏的结论不同。 [arXiv 2607.12227v4](https://arxiv.org/abs/2607.12227v4)

- Su Wang et al. (2026), *Phantom Guardrails: When Self-Improving Agent Harnesses Fix Failures That Never Happened*. 确定性微环境提供从未发生的故障作负对照。虚构故障的诊断已有对照。 [arXiv 2607.13083v1](https://arxiv.org/abs/2607.13083v1)

- Zhengyu Chen et al. (2026), *Co-Harness: Co-Evolving Harnesses and Model Weights for LLM Agents*. 交替执行外部结构更新与模型微调。权重变化增加归因维度。 [arXiv 2607.22688v1](https://arxiv.org/abs/2607.22688v1)

- Luan Zhang et al. (2026), *HarnessCompass: Guiding Automatic Harness Evolution toward Generalizable and Effective Agent Harnesses*. 限制任务无关编辑、分组件优化并合并。迁移与组件解耦已有直接先例。 [arXiv 2608.01918v1](https://arxiv.org/abs/2608.01918v1)

- Jinghan Xu et al. (2026), *Verify Smarter, Evolve Further: Efficient Harness Evolution through Behavior-Aware Verification*. 按编辑行为选择验证任务并检查证据。针对性验证是必须比较的近邻。 [arXiv 2608.27311v1](https://arxiv.org/abs/2608.27311v1)

- Tanmay Sah et al. (2026), *EvoUndo: Recoverability-Constrained Self-Evolution for LLM Agent Harnesses*. 反事实状态检验更新的撤销与恢复。代码恢复后持久状态的语义仍需明确。 [arXiv 2608.28363v2](https://arxiv.org/abs/2608.28363v2)

- Yixuan Li et al. (2026), *Finding the Right Fit: Model-Harness Interactions across Agent Tasks*. 交叉比较模型与 harness 并分享已评分轨迹。旧轨迹不能替代未执行编辑的反事实。 [arXiv 2610.00917v1](https://arxiv.org/abs/2610.00917v1)

- Wenxuan Ding et al. (2026), *Harness-Delta Attribution: Dissecting Gains From Harness Evolution*. 拆分过拟合、额外采样与残余增益。残余只给上界。 [arXiv 2610.22466v1](https://arxiv.org/abs/2610.22466v1)

- Zhengxin Zhang et al. (2026), *Rethinking Verification in Agent Harnesses*. 比较从初始指令到独立审查的多层验证。成本必须含验证推理。 [arXiv 2610.34577v1](https://arxiv.org/abs/2610.34577v1)

- Kaviru Hapuarachchi et al. (2026), *Exercised, Rarely Recovered: What Public Reports Say About Recovery in 50 AI Agent Harnesses and Runtimes*. 按可核查公开证据分级比较 50 个系统的恢复机制。公开故障报告存在选择偏差。 [arXiv 2611.27090v1](https://arxiv.org/abs/2611.27090v1)

- Kelvin Kiu-Wai Tam et al. (2026), *Demystifying the Autoresearch Harness: How Context and Skills Shape Self-Evolving Agents*. 在 autoresearch 中消融历史保留和技能管理策略。跨科研阶段的效应仍需检验。 [arXiv 2611.28244v1](https://arxiv.org/abs/2611.28244v1)

- Tianze Xia et al. (2026), *TransHarness: From Benchmark Overfitting to Transferable Harness Evolution*. 成败对比提取干预并用跨任务重放、语义选择验证。已直接覆盖编码场景迁移。 [arXiv 2611.33757v2](https://arxiv.org/abs/2611.33757v2)

## 候选形成后追加的近邻

围绕回滚、反事实更新和验证选样补查 12 组相邻术语，并纳入独立评审找到的直接近邻。以下六篇另建卡，不计入初始 24 篇。24 篇核心工作的引言、相关工作或局限节摘录及版本历史已存档。Semantic Scholar、OpenAlex 的宽查询返回 429，定题 OpenAlex Web 请求成功，见 `source-access.json`。

- Su, Yongye et al., *ChronoMem: Version Control and Semantic Rollback for Large Language Model Agent Memory*. 全局快照回滚与事后问答。固定运行时回滚历史记忆，已经覆盖回滚后的行为评估。 [原文](https://arxiv.org/abs/2607.27773v2)

- Su, Miao et al., *MemScope: Evolving Agent Memory Architectures through Localized Code Repair*. 检查代码、轨迹和存量记忆，局部修改记忆架构。历史兼容约束已有研究，可重放版本对仍需核实。 [原文](https://arxiv.org/abs/2610.21170v1)

- Shen, Chen et al., *What Eviction Destroys: A Restore-Counterfactual Audit of Forgetting in Agent Memory*. 恢复被驱逐条目并重新回答同一问题。其对照量是驱逐损害。 [原文](https://arxiv.org/abs/2609.08279v1)

- Xiao, Han et al., *Reliable Agent Memory through Fine-Grained Transactions*. 在同一初始记忆与输入下执行替代更新，评估操作选择及其结果。 [原文](https://arxiv.org/abs/2608.03699v6)

- Zhao, Chengfeng et al., *MemTools: A Unified Research Framework for Interoperable Agent Memory*. 在 ALFWorld 比较 AWM 原配置与混合组件配置，组件交叉已有直接先例。 [原文](https://arxiv.org/abs/2607.21404v1)

- Ayyad, Mahmoud et al., *Trajectory-Aware Benchmark Subset Selection for Cost-Efficient Software Engineering Agent Regression Testing*. 真实 agent 更新上以父级轨迹选择基准子集，验证全量结果，是 A3 的强基线。 [原文](https://arxiv.org/abs/2609.24928v2)
