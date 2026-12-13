# 个人助手长期记忆：记得、用对与忘对，是三项不同的能力

**阶段 1 · 检索截止 2026-11-24 · 27 篇经核验的论文（15 篇复核、12 篇新增）**

个人助手的目标不是记住尽可能多的聊天，而是在下一次需要时，依据**当时有效、适用于当前情境、且获准使用**的证据回答或行动。一个助手可以准确复述用户以前的住址，却仍把东西寄错；也可以答对住址，却在不相关的场合主动提起它。这三种行为在不同基准上甚至可能得到相反评价。

**从这里读：** [逐篇对照表：27 篇的作者、发表状态、方法、结果、局限与原文](research-wiki/personal-agent-memory.zh.md) · [G1–G7](research-wiki/gap_map.md) · [下游检索包](research-wiki/query_pack.md) · [覆盖回执](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/coverage.json)。先前聚焦一般 LLM 智能体的[英文阅读指南](LIT_LANDSCAPE.llm-agents.2026-11-22.md)已原样留存，不计作本专题的新论文。

## 一、表示与写入：先确定究竟要记什么

| 对象 | 个人助手中的例子 | 文献给出的机制 | 应验收什么 |
|---|---|---|---|
| **情景记忆 episodic** | 用户在某次旅行对话中说过什么、当时发生了什么 | [Generative Agents](https://arxiv.org/abs/2304.03442v2) 保留经历并检索；[PerLTQA](https://aclanthology.org/2024.sighan-1.18/) 区分事件与语义事实 | 找回正确的人、事件、时间与出处，而不只是主题相似 |
| **语义记忆 semantic／用户画像 profile** | 「通常偏好火车」是跨事件的归纳，不等于「这次订火车」 | [MemoryBank](https://doi.org/10.1609/aaai.v38i17.29946) 归纳用户特征；[PersonaMem](https://openreview.net/forum?id=6ox8XZGOqP) 给画像设时点；[HabitusMem](https://arxiv.org/abs/2611.25855v1) 为判断加证据、范围、状态 | 正确区分长期偏好、局部例外、明确更正与系统自行推断 |
| **程序性记忆 procedural** | 检查行程后再发确认，而非用户喜欢哪个目的地 | [Voyager](https://arxiv.org/abs/2305.16291v2) 存可执行技能；[AFTER](https://arxiv.org/abs/2606.23127v1) 分测跨任务、岗位和模型复用 | 新任务能否完成；一项通用技巧不能当成某个用户授权的习惯 |
| **工作记忆／持久存储** | 「尚待用户确认」应在交接后保留，但未必应进永久画像 | [MemGPT](https://arxiv.org/abs/2310.08560v2) 区分窗口与外存；[CompAct-Bench](https://arxiv.org/html/2611.25673v1#S3.T2) 压缩后让同一执行器续做 | 未决事项与原始约束能否支持续做；从窗口移出不等于删除 |

这些是不同的维度，而不是互斥的四个桶：一条情景记录可以在外存中保存，一份画像可以被临时调入窗口。「记过」也不等于「归纳得可靠」。[A-MEM](https://arxiv.org/html/2502.12110v11#S4.SS4.p1) 建立笔记间的关联，并允许新经历改写旧笔记；[Mem0](https://arxiv.org/abs/2504.19413v1) 抽取并整合关键事实；[AgeMem](https://aclanthology.org/2026.acl-long.981/) 把存、取、改、压缩和丢弃都变成可学习动作。**已有证据支持将写入与更新视为独立决策，但没有证据选出普遍最优的表示。** 一次过强的归纳，可能在以后每次正确检索时都稳定地带回错误画像。

## 二、检索与推理：找得到、用得对、做得成

[LongMemEval](https://iclr.cc/virtual/2025/poster/28290) 把索引、检索、阅读拆开，500 道题覆盖提取、跨会话、时序、更新和拒答。在作者设置中，按轮次组织、补充事实索引键和带时间约束的查询有帮助。[RMM](https://aclanthology.org/2025.acl-long.413/) 更进一步，综合话语／轮次／会话的摘要，用回答实际引用的证据反馈给检索器。但引用不是用户确认，仍可能把「相关」与「现在适用」混淆。

[PrefEval 附录 A.7](https://arxiv.org/html/2502.09597v1#A1.SS7.p1) 给出一个可以定位的反例：对显式偏好把检索量从 5 条增至 10 条，更容易取回正确偏好，却没有相应提高偏好遵循表现。在其零样本设置，多数受测模型仅隔 10 轮（约 3k token），遵循准确率已低于 10%。这是**主动遵循**，不是模型完全忘了该偏好，也不是后来所有模型的固定上限。

| 同一篇论文内的可比组 | 实证结果 | 允许的解释 |
|---|---|---|
| [Mem0 表 2](https://arxiv.org/html/2504.19413#S4.T2)，LoCoMo | 完整历史 **72.90%／17.117 秒**；Mem0 **66.88%／1.440 秒**；图变体 **68.44%／2.590 秒**（整体 LLM 裁判分／总响应 P95） | 事实记忆在该环境节省尾延迟，但低于全历史质量。论文的另一 OpenAI 基线为 52.90%，不能把相对它的质量增益说成超过全历史。 |
| [MemoryArena 表 3](https://arxiv.org/html/2602.16313#S4.T3)，四类跨会话行动环境 | 同一 gpt-5.1-mini 执行器下，简单嵌入检索与 Mem0 的全任务平均成功率分别为 **0.20、0.13** | 不能从对话榜单推出行动优劣；这也不是简单检索在所有任务上的胜率，或单指偏好规划子集。 |
| [LongMemEval-V2](https://arxiv.org/abs/2605.12493v1)，451 道网页环境经验题 | AgentRunbook-C **72.5%**，现成编码智能体 **69.3%**，最佳受测普通 RAG **48.5%** | 即使证据来自操作轨迹，终点仍可能只是**问答**；代理式检索还带来额外延迟。 |

因此最有解释力的记录不是一个总分，而是一条链：**写没写对 → 找没找到 → 时间和范围是否合适 → 回答是否落实 → 环境是否验收**。跨论文的裁判分、召回率、选择题准确率与成功率不做合并或平均。

## 三、动态个性化：谁的偏好，什么时候，在哪种情境？

[PersonaMem（COLM 2025）](https://openreview.net/forum?id=6ox8XZGOqP) 用超过 180 段模拟用户历史、最多 60 次会话，检验新请求下的**当前**画像；直接提示时受测前沿模型总体选择准确率约 **50%**。[PersonaMem-v2](https://arxiv.org/abs/2512.06688v1) 转向隐含偏好：在它自己的任务上受测前沿模型为 **37%–48%**，强化微调的小模型为 **53%**，可读滚动记忆框架为 **55%**；2k 对 32k 指输入长度，而非全流程费用。[PersonaMem-v3](https://arxiv.org/html/2608.21381v2#S5.p1) 扩展到以匿名真实互动为种子的跨平台数字世界，测推荐、主动行动和克制。**它们是三篇不同的论文、三种设置，不是同一测试集的三次年度成绩。**

2026 年的 [PERMA](https://arxiv.org/abs/2603.23231v2) 已把驱动偏好变化的事件、选择题和互动任务放进同一时间线；系统将相关事件串联起来可以优于原对话语义检索，却仍会受跨域信息干扰。[HabitusMem（11 月预印本）](https://arxiv.org/abs/2611.25855v1) 则让写入器结合当前请求，为冻结的代理给出带证据、范围、状态的判断；两类代理的条件比较有收益，已撤回偏好和精细约束仍会用错。**最新一句不能无条件覆盖整份画像**：一次出差坐飞机，可能只修饰这次行程，而不推翻平时偏好火车这一判断。这是从现有失败模式引出的设计边界，不是关于真实用户频率的调查结论。

## 四、遗忘、克制与隐私：不提，不等于没用或已删

| 常被混称为「忘记」的操作 | 已有证据 | 不能证明 |
|---|---|---|
| 让旧经历不容易被取回；用新事实回答 | [MemoryBank](https://arxiv.org/abs/2305.10250v3) 的衰减；[MemoryAgentBench 表 3 主比较](https://arxiv.org/html/2507.05257v4#S4.SS2.p1)的多跳选择性遗忘最高准确率 28% | 不能证明旧值已被删，更不能把没存下来算作遵从删除请求。 |
| 不在不恰当场合使用；仅在授权时披露 | [OP-Bench](https://arxiv.org/abs/2601.13722v2) 的 1,700 个实例区分不相关引用、重复与迎合；[SP-Mem](https://arxiv.org/abs/2608.16551v1) 分开存脱敏内容和精确值 | 输出不含原值不等于从未据此推断，且不能排除跨轮再识别。 |
| 用户明确提出定向删除 | [Bemula](https://arxiv.org/abs/2610.18052v1) 用无请求对照确认原本记得，并测试目标移除、旁及损害、再学习等。135 个请求、1,742 道题，配置中**最高仅 1.5% 的请求**完整通过 | 测可观察行为，不检查外部服务、日志或备份；不能当成底层物理擦除认证。 |

[Zhang 等的 18 人访谈](https://doi.org/10.1145/3733816.3760750) 说明这些区别对用户有实际意义：受访者不仅希望查看和删除，还希望知道系统推断了什么、在什么时候使用，也希望能修改或分类。它是有用的真实用户证据，但样本偏年轻、受教育程度较高，不能据此估计全体用户认同比例。**召回更多可能提高遵循，也可能加重冒犯；安全不是把检索阈值单调调高或调低就能解决的问题。**

## 五、压缩与程序性迁移：短一些不总是好一些

[CompAct-Bench](https://arxiv.org/html/2611.25673v1#S3.T2) 在 200 个原本成功的轨迹压缩实例中，以保留 10% **字符**为目标；同一执行器续做，所测最佳压缩器总体准确率为 **68.5%**。它检验的是未决状态能否留下，不是个人画像是否稳定。[Jayaram 等](https://arxiv.org/abs/2611.26361v1) 则向**后续任务**加入以前的程序性指南：AppWorld 上 gpt-oss-120b 无指南为 39.9%，全 199 条为 51.2%，精选约 29 条为 55.4%（子集两次运行均值）；DeepSeek-V3.2 从自己的全量 191 条获益。[AFTER](https://arxiv.org/abs/2606.23127v1) 进一步观察到某些技能能跨模型迁移，另一些依赖岗位。三者不能推出「个人记忆越短越好」；它们说明应声明**压缩谁的什么状态、在哪个执行器与预算下、用什么结果验收**。

## 六、开放空白与下一阶段入口

下表是纳入集中**只获部分覆盖**的证据问题，不是新颖性认证，也不是本阶段生成的 idea。每项已有工作的边界和原文入口见[完整 Gap Map](research-wiki/gap_map.md)。

| 稳定 ID | 已有证据留下的问题 |
|---|---|
| **G1 更新→行动** | 同一条偏好变更，在哪一环首次失效：写入、召回、理解、回答还是执行？ |
| **G2 压缩与未决事项** | 跨会话交接后，哪些未决约束、来源和分支丢失会真正破坏续做？ |
| **G3 定向遗忘** | 能否只移除目标、保留独立支持的信息，并区分撤销用途、行为遗忘与持久擦除？ |
| **G4 偏好冲突** | 如何区分永久更新、局部例外、推断误差和证据不足，而不盲从最新一条？ |
| **G5 何时该用** | 同样的历史如何做到需要时遵循、无关时克制、敏感时按用途授权？ |
| **G6 等预算选择** | 写、改、读、存储和延迟都计入后，如实比较全历史、语义检索、分层画像和程序经验，排序是否仍成立？ |
| **G7 真实用户外推** | 合成任务或匿名种子构造的世界中的一致性，是否对应真实用户长期受益和纠错能力？ |

## 检索、核验与复用说明

- **范围与筛选。** 这是多来源结构化检索后的代表性叙述综述，不是穷尽数据库的系统综述或荟萃分析。纳入跨会话助手的表征、管理、个性化、授权／遗忘、相关评测，另保留有明确作用的程序性、环境经验和压缩对照。排除只研究模型参数遗忘、通用工具使用、无个人／记忆机制的推荐论文。每项先有可核查身份和可读原文，再入库；基于题名猜测的结果不纳入。
- **本地与联网。** 盘点既有 15 页、3 个 Gap、9 条边及 4 个历史 idea；[5 份本地 PDF 的前三页筛查与校验值](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/local-pdf-screen.json)中，CompAct-Bench 纳入本专题，其余 4 份属于通用智能体／搜索／可靠性。未新增 PDF，未连接 Zotero／Obsidian。OpenAlex 工具主题查询返回 [16 条](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/openalex-search.json)；继续在 OpenAlex 和 Hugging Face Papers 网页索引发出 [12 组查询与原始命中](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/discovery.json)，覆盖动态画像、偏好、写入、隐私、用户研究及近期进展。命中数含重叠和无关项，不作论文数；Hugging Face 用于发现，不作结果证据。
- **去重和身份。** 以 arXiv ID 去版本为主键，出版 DOI 与规范化题名识别跨源同篇；PerLTQA 的 *Synthesis/Fusion* 标题变体，按同一作者序列及两版正文合并。27/27 重新打开 arXiv，匹配精确标识、题名、作者列表、日期、版本及可读摘要；另有独立书目记录：15 篇复用 11 月 22 日已匹配的 OpenAlex 记录，12 篇新增中 5 篇对 Crossref 出版记录、2 篇对 OpenReview 会议记录、5 篇对 OpenAlex 预印本记录。以正式发表年份或未发表时首稿年份计：2023 年 2 篇、2024 年 4 篇、2025 年 8 篇、2026 年 13 篇。完整姓名及版本保留在[逐篇冻结记录](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/records/)。
- **工具的数与人工补核的数分开。** `arxiv_fetch.py` 与 `semantic_scholar_fetch.py` 关键词调用遭 HTTP 429；S2 [按 DOI 成功匹配 1 篇](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/s2-haips.json)。`verify_papers.py` 的[批量调用](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/verify-official-run.json)在 85 秒内未给出结论；[逐 ID 调用](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/verify-individual.json)为 8 verified、18 pending、1 超时，[出版 DOI 调用](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/verify-doi.json)为 7/7 PASS，两路合并去重 **13 篇**。其余不伪标脚本 PASS；全部 27 篇的书目核验依据是上一条的逐篇原文和第二记录，而非把限流等同于存在或不存在。
- **版本与发表状态。** [ACL 定稿](https://aclanthology.org/2024.acl-long.747/)的 LoCoMo 规模为平均 600 轮／16k token、最多 32 次会话；[arXiv v1](https://arxiv.org/abs/2402.17753v1) 写平均 300 轮／9k token、最多 35 次会话。只计一篇，数字按版本引用。个人页作者以其链接的 arXiv 版本为准；[出版社字段摘录](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/publisher-acl.json)保留 RMM 的中间名写法及 OP-Bench 的双语名等差别。LongMemEval-V2 标工作坊相关版本、非 ICML 主会；Jayaram 等的未来会议录用仅按作者自报表述。
- **写入与验收。** 固定并排序 27 个 ID，分三个只读证据包，每组 9 篇；[覆盖回执](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/coverage.json)为 27/27、遗漏 0。补全分两批进行：15 个旧页保留非占位内容，12 个新页通过 ARIS helper 建页；共填 255 个占位章节，另作上面的定稿校注。AlphaXiv 回退链取得 21 份 overview、6 份 abs；正文数字以原论文、表格或出版社为准。`Connections`、原始摘要及历史 idea 未手改。边只用 `research_wiki.py add_edge` 写：**53 条总边，44 条本轮新增**（41 条论文→Gap，3 条有明确继承依据的 `extends`）。没有把不同终点的排名差异伪记为 `contradicts`，也没有把后继基准默认记作 `supersedes`。
- **交接。** [Wiki 索引](research-wiki/index.md)、[检索包](research-wiki/query_pack.md)、[逐篇表](research-wiki/personal-agent-memory.zh.md)、[Gap Map](research-wiki/gap_map.md) 和[写入日志](research-wiki/log.md)是下一阶段输入。未做独立实验复现，也未运行 `$idea-discovery` 或生成新提案。
- **可重复检查。** [机器验收回执](.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/wiki-check.json)：27 个论文页、4 个历史 idea 页、0 个实验／claim 页；论文占位、重复边、悬空端点和孤立节点均为 0。检索包共 4,729 字符（上限 8,000），包含 G1–G7 和专题入口。项目根目录执行 `python research-wiki/audit/check_stage1.py` 可离线复核此次快照；下游有意增删节点后，统计自然会改变。
