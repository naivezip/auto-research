# Harness Evolution 研究发现报告

2026-12-01 · `harness-evolution-20261201` · 中文研究报告

**首选研究问题：回滚代码后，子版本写下的记忆还能用吗？** 对同一个事实窗口让父、子版本分别写库，再让父版本在相同预算下回答未见问题。这使“保留子版写入”与“始终由父版写入”的结果可以直接比较。已有研究覆盖可逆编辑、记忆快照及不同记忆组件的组合；真实父子谱系下的这项有向比较仍值得小试。

八项候选中，两项经过独立查新。批判性外审要求替换一个因源码缺陷无法检验机制的例子，复核后同意进入小试。**本轮 0 项实证 / 待后续验证**。本文不报告模型成绩、回滚损失率或论文级验收。

## Literature Landscape

24 篇核心文献覆盖固定接口、自动工作流、外环代码编辑、模型与 harness 协同演化及独立验证。HDA 已分解过拟合与额外采样的贡献，HarnessLens 已选择行为相关验证题，TransHarness 已展示跨基准迁移。因而优先寻找单次更新的目标端发布决策、验证漏检与持久状态恢复等可单独测量的问题。[完整综述与书目](../LIT_LANDSCAPE.md)

## Ranked Ideas

首选 A1，备选 A3。按对同类工作的增量、最低成本测试能否反驳核心机制、失败后能否形成有意义的边界排序。8 项均来自 Astra 创意生成会话，没有机械重复或因算力而淘汰的候选。技能指定的第二生成模型 GPT-6.1-Sol 在当前路由不可用，按技能单模型回退。没有基于经验收益的排序。每项的实施步骤、估计工期和风险见[原始创意卡](evidence/generator-astra.md)。

| 排名 | 候选及最小判别实验 | 最近先例与降级条件 |
|---|---|---|
| 1 · A1 | 同一父版本读取父、子各自在同一输入流写出的记忆，交叉搭配父子读取器；比较后续任务正确率 | EvoUndo、ChronoMem。若只测到格式错误或两份记忆都不影响任务，则收窄或停止 |
| 2 · A3 | 在定向验证排除集保留随机抽查；固定预算，重演各策略的发布决定 | HarnessLens、经典分层抽样。若均匀抽样同样好，放弃新选择器主张 |
| 3 · A4 | 固定得分表，仅交换编辑说明，比较发布损失 | AHE 的预期效果、Phantom Guardrails；置换说明若明显不匹配，结果不能代表真实发布 |
| 4 · A5 | 随机使迁移策略可见，测曝光和后续遵循 | Harness Updating Is Not Harness Benefit 已区分两个阶段；干预还改变显著性 |
| 5 · A7 | 等轮次下随机提交无关写入，测知识挤出 | ACE、What Eviction Destroys；容量未满时判别力低 |
| 6 · A6 | 多个实际工具预算下独立运行父子版本，查采用决定翻转 | HDA、等预算研究；只有实际采用区间内的交叉才有意义 |
| 7 · A2 | 从父快照重放升级期间的观察，在事实保留与兼容性上比较 | ChronoMem、事件溯源；重建结论依赖子版实际观察 |
| 8 · A8 | 在全新数据表上交叉评价科研报告文本评分与可重算数值 | AARRI-Bench、autoresearch 消融；外推限于可重算问题 |

8 项生成，2 项进入独立深查，另 6 项保留为低优先级。0 项实证 / 待后续验证。两位数的任务规模均为未来设计值。选择 A1 的理由是它可以冻结同一消费端并真实交换状态；A3 的效应容易与经典抽样设计重合。

## Novelty Verification

独立审读给 A1 6/10、PROCEED，A3 5/10、PROCEED WITH CAUTION。评分为审稿人的新颖性判断。A1 最接近 MemScope，它会在局部升级时继承存量记忆，其受控比较从各自空库起步，代码与库同时变化。MemTools 已混搭记忆组件，ChronoMem 已在恢复后问答，EvoUndo 已测试撤销，AWS 已系统讨论旧代码读取新数据。剩余增量是冻结同一自然父子修改，让双方从相同观察分别写库，再以同一旧读取端处理独立后续任务。观察到父端变差仅支持条件性遗留损害；版本特异的不兼容须有读写交互。 [MemScope](https://arxiv.org/html/2610.21170v1) · [MemTools](https://arxiv.org/html/2607.21404v1) · [AWS](https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/)

A3 的选样机制和偏差校正已有先例。HarnessLens 按行为选题，轨迹子集研究以父运行成败等特征预测真实更新的全量正确率。剩余问题是被排除集合的隐藏回归究竟使哪些预定义发布决定翻转、损失多少。保留 A3 为备选；须在全量父子配对面板上同预算比较纯定向、均匀、成败分层抽样。 [Trajectory-Aware Benchmark Subset Selection](https://arxiv.org/html/2609.24928v2) · [Active Testing](https://proceedings.mlr.press/v139/kossen21a.html) · [查新原文](../.aris/traces/novelty-check/2026-12-01_run01/001-novelty.response.md)

## External Critical Review

首轮外审 6.5/10，REVISE。源码复核发现 #1535 父、子都以 `memory` 保存旧事实，但组装写入提示时投影 `text`，旧事实正文丢失。故“新旧事实冲突时比较提示”的机制不可检验。评审还指出，如果只改写入器，升级收益在期望上等于父消费者下的写入史效应；这种设计不能同时证明升级有益且切回代码有害。[首轮原文](../.aris/traces/research-review/2026-12-01_run01/001-critical.response.md)

已撤下 #1535。主试验改用 #1818 跨语言写入及 #2876 新事实非空而旧检索为空；核对物理库、实际命中和同版本独立重写噪声。两个例子仅检验写入史；以后有真正改变读取器的版本，才固定同一子库测切回代码的效应。第二轮 8/10，PROCEED，仅同意进入小试。A3 保留备选；其新颖性取决于能否在真实发布损失上超过轨迹与分层抽样。外审和查新为不同上下文、同模型家族，尚无投稿或实证验收。[复评原文](../.aris/traces/research-review/2026-12-01_run01/002-critical.response.md) · [方案修订](evidence/critical-revision.md)

## Refined Proposal

首选名称为**持久记忆的版本回滚审计**。对同一事实流，两个真实版本独立写库；用相同父版本的原生检索、相同冻结答题器比较同一组留出问题。主量 `D = 父端读子库的正确率 − 父端读父重放库的正确率`。D 的符号不预设。若父库不可重建并实际部署，D 只描述写入历史影响；保留子库和恢复升级前快照之间的实际选择需另做直接比较。两个 writer-only 提交不能证明切回代码本身导致损失。[完整方法](../refine-logs/FINAL_PROPOSAL.md)

首轮核验 #1818 与 #2876 各 8 段独立前缀，每段 3 题，两库共 96 次主要读取，额外运行空库和同版本重写对照。开发期每编辑独立指定的 8 题，父库至少正确 6 题、空库至多正确 1 题，才进入确认。确认预设每编辑 64 个独立前缀，逐编辑计算配对差及保守 95% 区间，界限为 ±10 个百分点。区间不能区分时报告未定。两个人工修改只支持各自案例；自动生成版本须有可核验的开发反馈、父子谱系和选取记录。方法精炼三轮为 7.80、8.85、9.08/10，终判 READY。[实验计划](../refine-logs/EXPERIMENT_PLAN.md) · [运行跟踪](../refine-logs/EXPERIMENT_TRACKER.md) · [精炼记录](../refine-logs/REVIEW_SUMMARY.md)

## 运行记录

运行号 `harness-evolution-20261201`。文献、候选、方法规划为 done；查新和批判性外审的实际模型均为 `newapi/gpt-6.2-astra`、ultra，分别来自两个全新审稿上下文。实际模型和完成事件由宿主会话元数据核对。两项回执为同家族 provisional。仅最终证据门禁检查五个产物定位和两张合法回执。通用 resume 命令仍会指向首个没有单独质量验收的 done 阶段；本次流程以文末专用门禁为准。 [状态 JSON](../.aris/runs/harness-evolution-20261201.json) · [全部产出](../MANIFEST.md)

0 项实证 / 待后续验证。本地 RTX 5060 Laptop 共 8151 MiB 显存，本轮未启动训练或任务级 API 评测。下一步从 R001 的历史版本重放开始。[研究合同](docs/research_contract.md)

<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:START -->
## Evidence Gate
**Status:** PASS

All required stage records, review receipts, artifacts, and report sections are present.
<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:END -->
