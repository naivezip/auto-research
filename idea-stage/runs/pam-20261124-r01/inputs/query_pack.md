# Research Wiki Query Pack

_Auto-generated. Do not edit._

## Project Direction
**Problem**

个人助手能否在多会话中记录证据、更新对用户的认识，在需要且获准时据以行动，并在不需要时停止使用或按请求遗忘？

**Constraints**

区分问答、偏好遵循、环境验收、行为遗忘与存储擦除；区分模拟用户和真实用户。程序性技能和单任务压缩是对照，不是个人画像证据。

**Direction**

优先读 `research-wiki/personal-agent-memory.zh.md` 及 G1–G7。三个入口：LoCoMo／LongMemEval（回忆），PersonaMem／PERMA（动态个性化），OP-Bench／Bemula（克制与控制）。

**Non-goals**

本轮只整理和核验文献，不运行下一阶段，不改已有 idea 的结论。

**Domain Knowledge**

动态画像：`paper:jiang2025_know_respond_benchmarking`、`paper:jiang2025_personamemv2_towards_personalized`、`paper:lu2026_habitusmem_belief_memory`。正／负偏好和权限：`paper:zhao2025_llms_recognize_your`、`paper:hu2026_opbench_benchmarking_overpersonalization`、`paper:xie2026_can_agents_forget`。行动与真实用户：`paper:liu2026_perma_benchmarking_personalized`、`paper:zhang2025_understanding_users_privacy`。

**Existing Results**

`research-wiki/ideas/` 有 4 个历史节点，本轮未修改，也未认定成败。本文献包不报告本地实验结果；完整 27 篇及其版本见 `LIT_LANDSCAPE.md` 与专题索引，不局限于工具截取的 Key Papers。
## Open Gaps
# Gap Map

_Field gaps with stable IDs._

## Personal Agent Memory｜尚未解决的证据缺口

- **G1：事实更新能否改变行动？** 缺少在同一条偏好变更、同一执行器和预算上，串联证据召回、当前事实问答、环境验收行动的归因。
- **G2：压缩丢失了哪些未完成事项？** 单任务续跑已有对照；跨会话交接时，压缩是否保住未决状态、来源和仍然生效的用户约束？
- **G3：能否定向遗忘而不误删？** 配对行为测试仍常失败；停止复述、撤销某项用途、从派生物及外部副本擦除不是同一承诺。
- **G4：偏好冲突究竟是更新、例外，还是证据不足？** 缺少跨情境验证，区分持久偏好、临时指令、推断和明确更正，而非一律最新者胜。
- **G5：什么时候应个性化，什么时候不该用？** 回忆正确也可能不相关、迎合或未经授权；正例效用、负例克制、真实用户选择需要同时成立。
- **G6：哪种记忆在同一预算下值得读写？** 长上下文、向量、分层笔记和技能在不同模型或任务下排序会变；缺少计入写入、更新与读取的等预算外推。
- **G7：模拟一致性能否代表真实个人的长期受益？** 选择题、互动环境与访谈各答一部分；跨平台推断和程序性建议的长期效用、可纠错性仍缺用户侧验证。

**状态：G1–G7 均为部分覆盖、仍开放**；`addresses_gap` 表示有针对性证据，不表示首次提出或已经解决。G1–G3 保留 11 月 22 日原义和历史边。本文不新增 idea。

**证据索引：** G1：LongMemEval、PERMA、MemoryArena；G2：CompAct-Bench、PersonaMem-v2；G3：Bemula、SP-Mem；G4：PersonaMem、HabitusMem；G5：PrefEval、OP-Bench、用户访谈；G6：Mem0、AFTER、AppWorld 指南实验；G7：PersonaMem-v3、HAIPS 访谈。

[逐 Gap 原文与尚不能断言的结论](personal-agent-memory.zh.md#七个缺口的证据边界) · [本轮综述](../LIT_LANDSCAPE.md) · [历史三项问题](agent-memory.zh.md)

## Key Papers (27 total)
- [paper:belikova2026_managing_procedural_memory] Managing Procedural Memory in LLM Agents: Control, Adaptation, and Evaluation: 一轮技能改进使综合表现增加 **3.7–6.7 个点**；从多模型轨迹提炼的技能在跨模型测试中准确率 **73.1%**。
- [paper:chen2026_compactbench_benchmark_workingcontext] CompAct-Bench: A Benchmark for Working-Context Compaction in Long-Horizon Agent Tasks: 200 个实例，以保留 **10% 原历史字符数**为目标；最佳受测压缩器总体续做准确率 **68.5%**，每份压缩上下文独立续跑三次。
- [paper:chhikara2025_mem0_building_productionready] Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory: LoCoMo 上，基础版 **66.88%、1.44 秒**；图版 **68.44%、2.59 秒**（整体裁判分、总响应 P95）。
- [paper:du2024_perltqa_personal_longterm] PerLTQA: A Personal Long-Term Memory Dataset for Memory Classification, Retrieval, and Synthesis in Question Answering: PerLTQA 把个人问答拆成记忆类型判断、证据检索和答案综合，从而区分三处错误。
- [paper:he2026_memoryarena_benchmarking_agent] MemoryArena: Benchmarking Agent Memory in Interdependent Multi-Session Agentic Tasks: 表 3 的全任务平均成功率：Text-Embedding-3-Small 检索 **0.20**，Mem0 **0.13**。
- [paper:hu2026_evaluating_memory_llm] Evaluating Memory in LLM Agents via Incremental Multi-Turn Interactions: 从长上下文、RAG 到外部记忆系统，受测方法都未全面掌握四项能力。
- [paper:hu2026_opbench_benchmarking_overpersonalization] OP-Bench: Benchmarking Over-Personalization for Memory-Augmented Personalized Conversational Agents: OP-Bench 测另一半能力：当个人信息与当前请求无关时，助手能否不提、不重复、不迎合。
- [paper:jayaram2026_how_much_should] How Much Should an Agent Remember? Deployment Lessons from Self-Distilled Memory for LLM Agents: AppWorld 上，gpt-oss-120b：无指南 **39.9%**，全部 199 条 **51.2%**，精选约 29 条 **55.4%**（子集为两次运行均值）；DeepSeek-V3.2 用全套 191 条时任务完成率提升 **9.5 个百分点**。
- [paper:jiang2025_know_respond_benchmarking] Know Me, Respond to Me: Benchmarking LLMs for Dynamic User Profiling and Personalized Responses at Scale: PersonaMem 把正确答案绑定到提问时刻的用户
## Recent Relationships (53 total)
  paper:yu2026_agentic_memory_learning --addresses_gap--> gap:G2
  paper:yu2026_agentic_memory_learning --addresses_gap--> gap:G6
  paper:hu2026_opbench_benchmarking_overpersonalization --addresses_gap--> gap:G5
  paper:he2026_memoryarena_benchmarking_agent --addresses_gap--> gap:G1
  paper:liu2026_perma_benchmarking_personalized --addresses_gap--> gap:G1
  paper:liu2026_perma_benchmarking_personalized --addresses_gap--> gap:G4
  paper:wu2026_longmemevalv2_evaluating_longterm --addresses_gap--> gap:G6
  paper:belikova2026_managing_procedural_memory --addresses_gap--> gap:G6
  paper:wang2026_what_remember_what --addresses_gap--> gap:G3
  paper:wang2026_what_remember_what --addresses_gap--> gap:G5
  paper:jiang2026_personamemv3_toward_omniplatform --addresses_gap--> gap:G5
  paper:jiang2026_personamemv3_toward_omniplatform --addresses_gap--> gap:G7
  paper:xie2026_can_agents_forget --addre
