# 个人助手记忆｜专题索引

**2026-11-24 · 27 篇去重论文。** 想知道「能不能想起事实」，从 LongMemEval 开始；想知道「记忆有没有改变回答或行动」，从 PersonaMem、PERMA 和 MemoryArena 开始；想知道「不该用时能不能停」，从 OP-Bench、SP-Mem 和 Bemula 开始。三种问题的分数不能互换。

[中文综述与检索方法](../LIT_LANDSCAPE.md) · [G1–G7 证据边界](gap_map.md) · [图谱](graph/edges.jsonl) · [下游压缩输入](query_pack.md) · [冻结记录](../.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/coverage.json)

**读表说明：** 每一行的短名打开结构化论文页，末列打开证据原文。会议年份取正式发表年份；无正式发表证据者标为预印本，不以平台收录或作者自报替代同行评审。工作坊单列。标「边界对照」的工作解释一种机制或评测终点，不据此声称已验证个人助手。所有结果为作者报告。

## 表征、写入与读取

| 论文 · 作者 | 年份／状态 | 方法 | 关键结果 | 对本方向的意义与限制 | 原文 |
|---|---|---|---|---|---|
| [Generative Agents](papers/park2023_generative_agents_interactive.md) · Park 等 | UIST 2023 | 经历流→反思→检索规划 | 小镇 25 个角色；观察、反思、规划消融均影响可信度 | 情景记忆到行为的边界对照，不是对真人画像的准确率 | [arXiv](https://arxiv.org/abs/2304.03442v2) |
| [MemGPT](papers/packer2023_memgpt_towards_llms.md) · Packer 等 | 2023 预印本 | 在窗口与外部存储层间换页 | 演示超窗口文档分析和多会话聊天 | 可访问的历史增加，不保证证据被正确调用 | [arXiv](https://arxiv.org/abs/2310.08560v2) |
| [MemoryBank](papers/zhong2024_memorybank_enhancing_large.md) · Zhong 等 | AAAI 2024；首稿 2023 | 检索往事、归纳用户、按时间和重要性强化／衰减 | SiliconFriend 的真实对话定性、模拟对话定量分析展示回忆与人物建模 | 频率衰减不等于撤回同意；共情另受微调影响 | [AAAI](https://doi.org/10.1609/aaai.v38i17.29946) |
| [PerLTQA](papers/du2024_perltqa_personal_longterm.md) · Du 等 | SIGHAN-10 @ ACL 2024，工作坊 | 区分语义／情景记忆，拆解分类、检索、综合 | 初稿 30 个角色、8,593 道题；BERT 在类型分类上优于所测 LLM | 中文合成角色便于归因，不等于自然人群；正式题名用 *Fusion* | [初稿](https://arxiv.org/abs/2402.16288v1)／[定稿](https://aclanthology.org/2024.sighan-1.18/) |
| [A-MEM](papers/xu2025_amem_agentic_memory.md) · Xu 等 | NeurIPS 2025 | 为笔记生成描述、标签、关联，并回写旧笔记 | 六个基础模型的实验及建链／演化消融支持动态组织 | 关联和旧描述同样可能继承错误，不是可审计删除 | [消融](https://arxiv.org/html/2502.12110v11#S4.SS4.p1) |
| [Mem0](papers/chhikara2025_mem0_building_productionready.md) · Chhikara 等 | ECAI 2025 | 抽取、整合、检索事实；另测图变体 | LoCoMo：基础版 66.88%／1.440 秒，全历史 72.90%／17.117 秒（裁判分／总 P95） | 写摘要能换速度，不是对所有基线同时提高质量和速度 | [表 2](https://arxiv.org/html/2504.19413#S4.T2) |
| [RMM](papers/tan2025_prospect_retrospect_reflective.md) · Tan 等 | ACL 2025 | 多粒度写入；用回答引用的证据在线训练重排 | 在 LongMemEval 上优于无记忆管理对照 | 连接检索与生成；模型引用不是用户确认，重排有成本 | [ACL](https://aclanthology.org/2025.acl-long.413/) |
| [AgeMem](papers/yu2026_agentic_memory_learning.md) · Yu 等 | ACL 2026 | 将长短期记忆管理作为动作，用三阶段 RL 训练 | 五个长程基准、多个基础模型上优于作者所比基线 | 可学习控制器的边界对照，非真实用户授权测试 | [ACL](https://aclanthology.org/2026.acl-long.981/) |
| [HabitusMem](papers/lu2026_habitusmem_belief_memory.md) · Lu 等 | 2026-11 预印本 | 结合当前请求写出带证据、范围、状态的信念 | 两个代理家族上改善受测紧凑记忆的个性化回答和非特权工具任务 | 可修订画像已有先例；预算截断、已撤回偏好仍会导致错误 | [arXiv](https://arxiv.org/abs/2611.25855v1) |

## 回忆、偏好与跨会话行动

| 论文 · 作者 | 年份／状态 | 方法 | 关键结果 | 对本方向的意义与限制 | 原文 |
|---|---|---|---|---|---|
| [LoCoMo](papers/maharana2024_evaluating_very_longterm.md) · Maharana 等 | ACL 2024 | 用角色和时序事件图生成对话，再人工校验 | 定稿平均 600 轮／16k token、最多 32 次会话；长上下文和 RAG 仍落后于人类 | 测时序、因果、摘要等；定稿与 arXiv v1 的规模不同 | [ACL](https://aclanthology.org/2024.acl-long.747/) |
| [LongMemEval](papers/wu2025_longmemeval_benchmarking_chat.md) · Wu 等 | ICLR 2025；首稿 2024 | 500 题分测提取、跨会话、时序、更新、拒答 | 调整索引粒度、事实键和时间查询可改善检索与 QA | 可定位失败阶段；正确回答还不是正确行动 | [ICLR](https://iclr.cc/virtual/2025/poster/28290) |
| [PrefEval](papers/zhao2025_llms_recognize_your.md) · Zhao 等 | ICLR 2025 | 3,000 组偏好／查询，分显隐偏好与生成／分类 | 零样本时仅隔 10 轮，多数受测模型遵循率低于 10% | 检索条数增加可提高召回而不提高遵循 | [附录](https://arxiv.org/html/2502.09597v1#A1.SS7.p1) |
| [PersonaMem](papers/jiang2025_know_respond_benchmarking.md) · Jiang 等 | COLM 2025 | 180 多段模拟交互史、15 类任务，选符合当前画像的回答 | 直接提示前沿模型总体准确率约 50% | 看见旧偏好不代表能选对现在的响应；非用户满意度指标 | [COLM](https://openreview.net/forum?id=6ox8XZGOqP) |
| [PersonaMem-v2](papers/jiang2025_personamemv2_towards_personalized.md) · Jiang 等 | 2025 预印本 | 模拟隐含偏好，比较强化微调及可读的滚动画像 | 受测前沿模型 37%–48%；agentic memory 55%，2k 记忆对照 32k 历史 | 短记忆能胜任特定推理，不保证细节保真或总成本同比下降 | [arXiv](https://arxiv.org/abs/2512.06688v1) |
| [MemoryAgentBench](papers/hu2026_evaluating_memory_llm.md) · Hu 等 | ICLR 2026；首稿 2025 | 增量输入，分测检索、测试时学习、长程理解、选择性遗忘 | 表 3 主比较的多跳选择性遗忘最高准确率 28% | 改用新事实是更新而非删除；非所有推理模型的上限 | [分项比较](https://arxiv.org/html/2507.05257v4#S4.SS2.p1) |
| [MemoryArena](papers/he2026_memoryarena_benchmarking_agent.md) · He 等 | ICML 2026 | 后续会话的操作依赖此前行动或反馈 | 表 3 全任务平均成功率：简单嵌入检索 0.20、Mem0 0.13 | 检查行动而不只问答；不是偏好子集专属指标 | [表 3](https://arxiv.org/html/2602.16313#S4.T3) |
| [PERMA](papers/liu2026_perma_benchmarking_personalized.md) · Liu 等 | 2026 预印本 | 用跨域事件驱动偏好演变，兼测选择题与互动任务 | 关联事件优于原对话语义检索，但跨域干扰和深时间跨度下仍失稳 | 已有偏好—行动联合评测；不是自然用户部署 | [arXiv](https://arxiv.org/abs/2603.23231v2) |
| [PersonaMem-v3](papers/jiang2026_personamemv3_toward_omniplatform.md) · Jiang 等 | 2026 预印本 | 由逾百万条匿名真实互动历史作种子构造跨平台数字世界 | 长上下文每题约 410k token；紧凑记忆通常约 3k–5k，找回细节和排序仍难 | 同时测推荐、主动性、克制；种子真实不等于在线验证 | [结果](https://arxiv.org/html/2608.21381v2#S4.SS2.p2) |

## 使用边界、授权与遗忘

| 论文 · 作者 | 年份／状态 | 方法 | 关键结果 | 对本方向的意义与限制 | 原文 |
|---|---|---|---|---|---|
| [Understanding Users’ Privacy Perceptions](papers/zhang2025_understanding_users_privacy.md) · Zhang 等 | HAIPS 2025，工作坊 | 对 18 位用户作访谈和主题分析 | 用户想审阅、编辑、删除、分类，并知晓推断信息如何被使用 | 真实用户视角；样本不代表人群分布 | [ACM](https://doi.org/10.1145/3733816.3760750) |
| [OP-Bench](papers/hu2026_opbench_benchmarking_overpersonalization.md) · Hu 等 | EMNLP 2026 | 改编 LoCoMo，对不相关提及、重复、迎合做 1,700 个核验样例 | 受测记忆系统普遍可过度个性化；Self-ReCheck 过滤缓解滥用 | 正确提及不等于恰当使用，需另测漏用 | [EMNLP](https://aclanthology.org/2026.emnlp-main.1168/) |
| [SP-Mem](papers/wang2026_what_remember_what.md) · Wang 等 | 2026 预印本 | 脱敏摘要与精确值分存，结合任务必要性和同意才取原值 | 在合成任务上减少不必要的精确值披露，同时保有个性化效用 | 不等于消除推断泄露，也不等于已删数据 | [arXiv](https://arxiv.org/abs/2608.16551v1) |
| [Bemula](papers/xie2026_can_agents_forget.md) · Xie 等 | 2026-10 预印本 | 有／无请求配对，检验原本记得、移除、旁及影响等 | 135 个请求、1,742 道题；按请求计端到端通过率最高 1.5% | 行为验证；不检查底层备份是否物理擦除 | [结果](https://arxiv.org/html/2610.18052v1#S4.SS2.p1) |

## 程序经验与工作记忆：边界对照

| 论文 · 作者 | 年份／状态 | 方法 | 关键结果 | 对本方向的意义与限制 | 原文 |
|---|---|---|---|---|---|
| [Voyager](papers/wang2024_voyager_openended_embodied.md) · Wang 等 | TMLR 2024；首稿 2023 | 用环境反馈形成可执行技能库 | Minecraft 完整系统获不同物品种数为历史对照的 3.3 倍 | 技能迁移发生在游戏内，非用户偏好理解 | [原文](https://arxiv.org/abs/2305.16291v2) |
| [LongMemEval-V2](papers/wu2026_longmemevalv2_evaluating_longterm.md) · Wu 等 | 2026 arXiv；另有 SCALE@ICML 工作坊版 | 从操作轨迹检索网页环境知识，451 道题 | AgentRunbook-C 72.5%，所测最强 RAG 48.5%，现成编码 agent 69.3% | 有工具轨迹，终点仍是 QA 而非操作成功 | [arXiv](https://arxiv.org/abs/2605.12493v1)／[工作坊](https://openreview.net/forum?id=WUU5KTwCq5) |
| [AFTER](papers/belikova2026_managing_procedural_memory.md) · Belikova 等 | 2026 预印本 | 分测企业技能同任务及跨任务／岗位／模型复用 | 一轮技能改进增 3.7–6.7 个点；多模型轨迹的跨模型准确率 73.1% | 角色特化会限制迁移，不代表对每位用户都有益 | [原文](https://arxiv.org/abs/2606.23127v1) |
| [CompAct-Bench](papers/chen2026_compactbench_benchmark_workingcontext.md) · Chen 等 | 2026-11 预印本 | 压缩成功轨迹的途中历史，固定执行器续跑 | 200 例、目标字符保留 10%，最佳压缩器续做准确率 68.5% | 检验未决状态而非人格一致性；有[本地 PDF](../papers/2611.25673.pdf) | [表 2](https://arxiv.org/html/2611.25673v1#S3.T2) |
| [How Much Should an Agent Remember?](papers/jayaram2026_how_much_should.md) · Jayaram 等 | 2026-11 预印本；IAAI 2027 录用为作者自报 | 从既往轨迹提炼指南，比较全量和精选 | gpt-oss-120b 精选约 29 条优于全 199 条，DeepSeek-V3.2 则从自己的全量指南获益 | 数量依模型和任务而定，不是个人画像的最佳容量 | [原文](https://arxiv.org/abs/2611.26361v1) |

## 七个缺口的证据边界

| ID | 已经测到什么 | 尚不能据此断言什么 |
|---|---|---|
| G1 | [LongMemEval](https://arxiv.org/abs/2410.10813) 分开更新和拒答；[MemoryArena](https://arxiv.org/abs/2602.16313) 测后续行动；[PERMA](https://arxiv.org/abs/2603.23231) 已把偏好事件与交互任务结合。 | 不能再称「没有行动基准」；端到端失败可能来自写入、召回、理解或执行中的任何一步。 |
| G2 | [CompAct-Bench 表 2](https://arxiv.org/html/2611.25673v1#S3.T2) 固定字符保留率测续做；[PersonaMem-v2](https://arxiv.org/abs/2512.06688) 测紧凑画像。 | 前者不测跨会话的个人约束，后者不验证压缩后能否继续一项未完成的行动。 |
| G3 | [Bemula](https://arxiv.org/abs/2610.18052) 有无请求的配对对照；[SP-Mem](https://arxiv.org/abs/2608.16551) 区分可检索摘要与经授权的精确私密值。 | 输出不可见不能证明物理擦除、派生摘要失效，或该信息没有在内部影响另一个用途。 |
| G4 | [PersonaMem](https://arxiv.org/abs/2504.14225) 评价提问时刻的画像；[HabitusMem](https://arxiv.org/abs/2611.25855) 记录证据、范围和状态。 | 准确率提升不等于系统在冲突时能可靠区分撤回、限定例外与新的全局偏好。 |
| G5 | [PrefEval](https://arxiv.org/abs/2502.09597) 测应该遵循时是否遵循；[OP-Bench](https://arxiv.org/abs/2601.13722) 测不应使用时是否克制；[访谈](https://doi.org/10.1145/3733816.3760750) 提供用户视角。 | 不主动提及不等于未使用，也不能把正确记忆当成跨情境使用许可。 |
| G6 | [Mem0 表 2](https://arxiv.org/html/2504.19413#S4.T2) 分报质量与 P95；[AFTER](https://arxiv.org/abs/2606.23127) 和 [AppWorld 指南实验](https://arxiv.org/abs/2611.26361) 揭示迁移边界。 | 不同写入成本、执行器、历史长度或延迟口径下不能推出统一最优架构、压缩率或条数。 |
| G7 | [PersonaMem-v3](https://arxiv.org/abs/2608.21381) 有真实互动信号作种子；[HAIPS 访谈](https://doi.org/10.1145/3733816.3760750) 直接访问 18 位用户。 | 从种子构造的数字世界不是前瞻性部署；定性访谈说明有哪些诉求，不估计总体比例或长期效果。 |

**尚缺的阅读证据：** 跨语言、儿童／老年人、原生多模态、共享设备中的多用户隔离及真实产品数月以上的可验证删除，未在本轮纳入集系统覆盖。不能由「本集合未回答」推出「学界无人研究」。历史通用综述见[旧专题](agent-memory.zh.md)。
