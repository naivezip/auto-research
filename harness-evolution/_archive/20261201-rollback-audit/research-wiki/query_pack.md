# Research Wiki Query Pack

_Auto-generated. Do not edit._

## Project Direction
# Harness Evolution 研究简报

本轮追问一个发布决策：模型、任务或评估预算变化时，一次已提出的 harness 修改值得保留吗？Harness 指模型权重之外、可版本控制且会改变 agent 执行的指令、工具接口、记忆策略、验证与控制循环。分别记录生成修改的外环与执行任务的内环。共同演化权重的工作作为相关分支。

工作从空项目开始，未提供已有数据、模型密钥、目标会议或实验结果。检索覆盖 2024 年至 2026-12-01 可见记录，核心报告使用中文。先核实最近同类工作，再按可证伪性、近邻差异与低成本可行性排序。研究结论限定于纳入文献与预设任务分布。

本地硬件检查为 RTX 5060 Laptop（8151 MiB，检查时空闲 5834 MiB）、32 个逻辑处理器、约 15.2 GiB 系统内存。本轮 0 项实证 / 待后续验证；没有启动 GPU 训练或任务级 API 评测。评审调用属于方法审读。所有路径以本项目为根。
## Open Gaps
# Gap Map



- **G1 单次发布决策。** Rethinking the Evaluation 在终端与游戏得到不同结论，HDA 将残余解释为可泛化收益的上界，TransHarness 则用独立演化集展示迁移。三者使用的任务、干预和估计对象不同。候选问题是冻结一个父子版本后，在有限目标端预算下，能否降低错误采用的损失，并给出拒绝发布的代价。
- **G2 验证盲区。** HarnessLens 已提出行为相关的选择性验证；Phantom Guardrails 已研究并不存在的错误。进一步要问的是挑选验证样本会漏掉哪些原先成功、修改后失败的任务，以及保留少量随机抽查能否改变决策。须与经典抽样理论和回归测试选择比较。
- **G3 持久状态与恢复。** EvoUndo 与 50 个系统的恢复证据研究已经覆盖反事实撤销和真实故障报告。更窄的问题是升级后回滚代码却保留旧版写入状态时，后续任务还能否恢复。需要区分平台不可逆副作用与可恢复记忆。
- **G4 科研评估的外推。** 已有科研生命周期基准和 autoresearch 消融；更换评分器、输入材料和阶段后，针对旧评分器优化的修改能否保留，其结论取决于独立可核实的真值。


## Key Papers (30 total)
- [paper:chen2026_coharness_coevolving_harnesses] Co-Harness: Co-Evolving Harnesses and Model Weights for LLM Agents: 交替执行外部结构更新与模型微调。
- [paper:chen2026_what_eviction_destroys] What Eviction Destroys: A Restore-Counterfactual Audit of Forgetting in Agent Memory: 恢复被驱逐条目并重新回答同一问题。其对照量是驱逐损害。
- [paper:chengfeng2026_memtools_unified_research] MemTools: A Unified Research Framework for Interoperable Agent Memory: 在 ALFWorld 比较 AWM 原配置与混合组件配置，组件交叉已有直接先例。
- [paper:ding2026_harnessdelta_attribution_dissecting] Harness-Delta Attribution: Dissecting Gains From Harness Evolution: 拆分过拟合、额外采样与残余增益。
- [paper:han2026_reliable_agent_memory] Reliable Agent Memory through Fine-Grained Transactions: 在同一初始记忆与输入下执行替代更新，评估操作选择及其结果。
- [paper:hapuarachchi2026_exercised_rarely_recovered] Exercised, Rarely Recovered: What Public Reports Say About Recovery in 50 AI Agent Harnesses and Runtimes: 按可核查公开证据分级比较 50 个系统的恢复机制。
- [paper:hu2024_automated_design_agentic] Automated Design of Agentic Systems: 元代理读取设计档案并编写代理程序。
- [paper:kapoor2024_agents_that_matter] AI Agents That Matter: 联合评估成本、准确率、留出集及复现。
- [paper:lee2026_metaharness_endtoend_optimization] Meta-Harness: End-to-End Optimization of Model Harnesses: 文件系统向外环公开历代代码、轨迹及得分。
- [paper:li2026_finding_right_fit] Finding the Right Fit: Model-Harness Interactions across Agent Tasks: 交叉比较模型与 harness 并分享已评分轨迹。
- [paper:lin2026_agentic_harness_engineering] Agentic Harness Engineering: Observability-Driven Automatic Evolution of Coding-Agent Harnesses: 可编辑组件与轨迹摘要配合编辑效果核对。
- [paper:lin2026_harness_updating_not] Harness Updating Is Not Harness Benefit: Disentangling Evolution Capabilities in Self-Evolving LLM Agents: 分离产生更新的模型与受益模型。
## Recent Relationships (24 total)
  idea:a2 --inspired_by--> paper:sah2026_evoundo_recoverabilityconstrained_selfevolution
  idea:a2 --addresses_gap--> gap:G3
  idea:a3 --inspired_by--> paper:xu2026_verify_smarter_evolve
  idea:a3 --addresses_gap--> gap:G2
  idea:a4 --inspired_by--> paper:wang2026_phantom_guardrails_when
  idea:a4 --addresses_gap--> gap:G1
  idea:a5 --inspired_by--> paper:lin2026_harness_updating_not
  idea:a5 --addresses_gap--> gap:G1
  idea:a6 --inspired_by--> paper:ding2026_harnessdelta_attribution_dissecting
  idea:a6 --inspired_by--> paper:wang2026_rethinking_evaluation_harness
  idea:a6 --addresses_gap--> gap:G1
  idea:a7 --inspired_by--> paper:zhang2025_agentic_context_engineering
  idea:a7 --inspired_by--> paper:tam2026_demystifying_autoresearch_harness
  idea:a7 --addresses_gap--> gap:G3
  idea:a8 --inspired_by--> paper:tam2026_demystifying_autoresearch_harness
  idea:a8 --addresses_gap--> gap:G
