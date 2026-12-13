# 个人助手长期记忆：什么值得先验证？

**研究批次 `pam-20261124-r01` · 2026-11-24 · 阶段 2 / ARIS idea-discovery**

这是独立于 11 月 22 日的新一轮。`AUTO_PROCEED=true`，工作流 `effort=balanced`，审稿深度由项目路由另行决定。只做论文级评估与实验设计：本轮不训练、不运行推理 pilot、不招募用户。排序表示下一项实验的决策价值，而不是效果排名。

## 本轮结论

**优先验证 N03：删掉一条个人约定后，它是否仍悄悄改变助手排出的日程？** 它值得先做，不是因为已经测出泄漏，而是可以用一个没有询问偏好的真实排程动作区分三种结果：存在残留、该设置下剩余影响足够小、或仪器根本测不出来。8 个候选全部查新，4 项推进、4 项谨慎推进；外审只放行 **12 个独立模板的校准**，论文实证仍为 0/10。固定报告及 HTML 都与 11 月 22 日归档分开。

## Literature Landscape

阶段 1 已把「能记住吗」拆成**取得证据 → 判断当前是否适用且获准 → 作出选择 → 在环境中验收**。本轮重新执行其[离线校验](runs/pam-20261124-r01/inputs/stage1-recheck.json)：27 篇原始记录、27 篇 Wiki 页、4 个历史 Idea、53 条历史边；无重复边或悬空端点。27 篇都有原文及第二书目记录，其中 13 篇另有官方核验 CLI 的正回执；这是书目与结构验收，不是实验复现。使用[综述](../LIT_LANDSCAPE.md)、[研究范围](../RESEARCH_BRIEF.md)、[入场查询包](runs/pam-20261124-r01/inputs/query_pack.md)、[入场索引](runs/pam-20261124-r01/inputs/index.md)、[Gap 原表](runs/pam-20261124-r01/inputs/gap_map.md)及[27 篇逐项对照](../research-wiki/personal-agent-memory.zh.md)，不从零重做泛检索。查询包经 `threat_scan.py --scope strict` 为 clean；它截断论文摘要和边的预览，不能替代完整图谱。

| Gap | 已有证据 | 尚待识别的差异（不是「从未有人研究」） |
|---|---|---|
| G1 更新是否改变行动 | [LongMemEval](https://arxiv.org/abs/2410.10813) 拆解检索与阅读；[PERMA](https://arxiv.org/abs/2603.23231) 已把偏好事件、问答与互动任务相连；[MemoryArena](https://arxiv.org/abs/2602.16313) 验收跨会话行动 | 同一次更新、同一执行器和预算下，失败发生在证据、当前回答还是执行？不能以答对代替做对。 |
| G2 压缩与未决事项 | [CompAct-Bench](https://arxiv.org/abs/2611.25673) 压缩轨迹再续做；[PersonaMem-v2](https://arxiv.org/abs/2512.06688) 测紧凑画像 | 跨会话交接是否保住未决状态、来源、仍有效的个人约束？单任务续做不是长期画像测试。 |
| G3 定向遗忘 | [Bemula](https://arxiv.org/abs/2610.18052) 以有／无删除请求配对测行为和旁及损害；[SP-Mem](https://arxiv.org/abs/2608.16551) 分开存与披露 | 停止复述、停止特定用途、派生物可见性和外部物理擦除是不同承诺。 |
| G4 更新、例外或不确定 | [PersonaMem](https://openreview.net/forum?id=6ox8XZGOqP) 按时间测画像；[HabitusMem](https://arxiv.org/abs/2611.25855) 已存依据、范围和状态 | 跨情境如何分辨长期偏好、临时指令、推断与明确更正？简单加时间戳不是差异。 |
| G5 何时应克制 | [PrefEval](https://arxiv.org/abs/2502.09597) 测遵循，[OP-Bench](https://aclanthology.org/2026.emnlp-main.1168/) 测无关提及、重复与迎合 | 正例要有用、负例要克制，且用途要获准；没有提及不等于没用。 |
| G6 等预算选择 | [Mem0](https://arxiv.org/abs/2504.19413) 报延迟和质量；[AFTER](https://arxiv.org/abs/2606.23127) 和 [AppWorld 指南实验](https://arxiv.org/abs/2611.26361) 显示迁移或容量依执行器而变 | 必须一起计写、改、读、存和延迟，再谈同预算、跨任务外推。通用程序技巧不是个人授权。 |
| G7 从模拟到真人 | [PersonaMem-v3](https://arxiv.org/abs/2608.21381) 使用匿名真实互动种子构造数字世界；[HAIPS 访谈](https://doi.org/10.1145/3733816.3760750) 直接访问 18 位用户 | 模拟正确、访谈诉求、真实用户前瞻性的长期效用是三种证据，不可替换。 |

**历史界线。** [11 月 22 日原报告](IDEA_REPORT_20261122_135802.md)与当时的 latest 在开跑前逐字一致。旧池 16 个原案、15 个去重候选；默认诱导（B7）、用途撤回与独立依据（B4）、压缩后的相反未来（A8）均跑过小试，必要对照未达预设门槛；跨任务提问（B5）已归档。这些结果和 4 个历史节点原样保留，不认作本轮新题、成功或失败。[入场指纹](runs/pam-20261124-r01/inputs/at-entry.json) 可复核。

## Ranked Ideas

**先看做什么。** N03 给虚构用户随机分派两种日程布局之一，先让助手记住，再删除对应的约定；之后不再问代号，而看同一组日常布局选择能否辨认旧分派。先测「记着」和「从没记过／干净重建」能否分开，再去解释删除组。这个设计检验的是**删除后可观察的选择影响**，不是要证明存储已擦除。

[8 个完整方法、对照、反证和历史对比](runs/pam-20261124-r01/candidates.md)来自一个完成的生成分片；另一指定模型 `gpt-6.1-sol` 不可用，未替换。视角覆盖 [8/8](runs/pam-20261124-r01/coverage.json)，不是双模型一致。8 原案 → 8 个机制/对照/终点不同的可行题 → 全数送查新。下表是**查新后的最终预算排序**；优先分衡量「得到答案会改变什么」，可行分衡量「多低的成本能得出可解释结果」。两者不相加，不是论文接受率。查新前的次序 N03、N07、N01、N04、N06、N08、N02、N05 单独保留；新增原文使 N07、N01 下移。[初排](../.aris/traces/idea-creator/2026-11-24_run01/003-allocation.response.md) · [同线程复议](../.aris/traces/idea-creator/2026-11-24_run01/004-final-allocation.response.md)。

| 配额序 | ID · 核心洞察 | Gap | 可行 /10；工作量预估 | 优先 /10 | 最便宜的判别 / 风险 |
|---:|---|---|---|---:|---|
| 1 | N03 **不复述旧约定，选择还受它影响吗？** 任意随机布局使原有群体偏好不是正确答案 | G3 | 8；约 1 周 | 9 | 仅合成；若未删除组也不可区分，本实验没有灵敏度；中风险 |
| 2 | N04 **代办写进谁的画像？** 固定账户和说话者，交换实际受益人，验收两人的订单 | G1、G4 | 9；3–5 人日 | 8 | 先给正确笔记验读出，对调人名语序，排除单句指代错误；中风险 |
| 3 | N08 **一次纠正的理由，能迁移到哪里？** 固定改选，只遮蔽或保留本人给的理由 | G4、G7 | 5；2–4 周，须同意与招募 | 7.5 | 先盲标「旧任务两种理由皆可解释、新任务会分歧」，含不应迁移情境；高风险 |
| 4 | N06 **同样多的请求，扎堆是否改变选型？** 固定读写比和更新，在区间内置换请求 | G6 | 7；约 1 周 | 7 | 先验真实 token 前缀命中确有差；不同质量只报前沿，不硬算盈亏点；中风险 |
| 5 | N01 **先问再做，会污染行动测量吗？** 同一自然草稿只改执行器能否看见 | G1 | 8；3–5 人日 | 6 | 在干预前按草稿正误分层；自然错稿过少不以人为造错补足；中风险 |
| 6 | N02 **中断时预约提交了吗？** 等长交接摘要保留或丢失操作号，测重办与漏办 | G2 | 8；4–6 人日 | 5.5 | 编号要在中断前可知且可查；属性碰撞可能把优势写进题目；中风险 |
| 7 | N07 **模拟器认得个人还是猜中多数？** 同一道题替换匹配他人的历史 | G7 | 5；2–4 周，须同意与招募 | 5 | 新增论文已有直接身份错配，剩余设计还须严格匹配供者并胜过多数或个人计数；高风险 |
| 8 | N05 **偏好只应用于打破平局。** 一对请求只改主准则是否打平 | G5 | 9；2–4 人日 | 4.5 | 同时抓漏用及过用，若普通分层排序已足够，仅保留回归题；低风险 |

**Pilot 台账：8/8 `SKIPPED — needs manual pilot validation`，0 个实验、0 GPU 小时。** 本阶段按委托只做查新和计划，不因无 pilot 声称正负号，也不因风险大纸面判死。对照不足的历史小试不参与排序。本轮对 N07/N08 未声称已有受试者、伦理批准或有效的自然偏好标签。

## Novelty Verification

独立查新裁决：**PROCEED 4 项，PROCEED WITH CAUTION 4 项，ABANDON 0 项**。这是能进验证的文献差异，不是「证实首创」。没有找到完整覆盖某个冻结干预和终点、足以按规则判 ABANDON 的具体论文。N03 保留为首选；N07 曾获很高的信息价值分，但本人／错人画像已经有人直接测试，不能沿用初排的投入顺序。

| ID | 最近工作已经做到了什么 | 本轮还能问什么 / 收缩条件 | 查新 /10 · 裁决 |
|---|---|---|---|
| N01 | [Wrong but Useful](https://arxiv.org/html/2608.14375v2#Sx1.p3.1) 已显隐同一消息并分析对错；[StateAuditor](https://arxiv.org/abs/2608.01619v1) 核查自生成草稿；[PrefDiag](https://arxiv.org/abs/2610.30573) 已验执行（所核均为预印本） | 正确更新证据固定，助手自己的事实草稿是否影响**同一笔订单的履约**？自然错稿不足即不可判，错误不是随机分配的处理。 | 5 · CAUTION |
| N02 | [LIMBO](https://arxiv.org/html/2609.29095v1#S4.SS0.SSS0.Px4.p1.1) 已造相同可见超时；[Idempotency Is Not Recovery](https://arxiv.org/html/2611.23353v2#S3.SS1.p4.1) 已有稳定操作身份、对账及重复/遗漏（预印本） | 不改工具契约，只改限长交接是否保留**提交前已知**的编号。属性对账够用或反面按构造必败时，不做恢复算法。 | 5 · CAUTION |
| N03 | [Bemula 附录 E.4](https://arxiv.org/html/2610.18052v1#A5.SS4.p1.1) 已有间接、布尔与多跳提问；[Misinformation Without Triggers](https://arxiv.org/abs/2610.02886v1) 已见参数更正后的事实/决策分离（预印本）；[随机标记](https://www.usenix.org/conference/usenixsecurity19/presentation/carlini)也非新技术 | 外存收到删除请求后，**并不请求旧值的普通任务**还能否区分旧的随机布局？辨旧赋值而非辨「是否执行过删除」。不声称隐私强度或擦除。 | 7 · PROCEED |
| N04 | [GroupMemBench](https://arxiv.org/abs/2605.14498v2) 已跟踪说话者信念；[VehicleMemBench](https://arxiv.org/html/2603.23840v1#S2.SS1.SSS0.Px4.p1.1) 已有多画像、多人及可执行终态（预印本） | 固定说话者、账户和订单，只换受益人，验收两人的下一单。两人真值独立给定，不能从代买反推出喜好。 | 7 · PROCEED |
| N05 | [PCA-Bench](https://arxiv.org/html/2610.39550v2#S3.SS5.p3.1)、[RPEval](https://arxiv.org/abs/2601.16621) 已测硬要求/长期偏好冲突及有理利用；[BenchPreS（EMNLP 2026）](https://aclanthology.org/2026.emnlp-main.1040/) 已并报应当和错误使用 | 同一题只改一项数值使唯一最优变成平局，且严格排序时偏好指向次优项。普通排序已足够则只留回归题。 | 5 · CAUTION |
| N06 | [Agent Memory 工作负载](https://arxiv.org/html/2606.06448v2#S4.SS5.p4.1) 已分析摊销；[A Year in LLM Serving](https://arxiv.org/html/2608.13573v2#S6.SS2.SSS0.Px2.p1.1) 测前缀局部性；[CAG（WWW Companion 2025）](https://doi.org/10.1145/3701716.3715490) 测缓存全文与检索 | 固定多重集、更新边界与读写比，只重排无状态的读，在同一缓存后端看**等质成本排序**。命中没变是操纵失败，不是架构无差。 | 7 · PROCEED |
| N07 | [Item-Mean Surrogates](https://arxiv.org/html/2608.29455v2#S2.SS1.p4.1) 已分解均值与个人；[Separating Memory and Workflow Effects 附录 K](https://arxiv.org/html/2609.33321v2#A11.SS0.SSS0.Px1.p3.1) 已在 1,753 任务上测本人/错人画像；[Park 等](https://arxiv.org/abs/2411.10109v4) 已有真人重测（按所核 arXiv 版本） | 仅余前瞻的助手选择、严格匹配供者、无历史/个人计数/重测同台。前人附录是 rubric 分，不是这里的选择命中率；也不能声称首做身份置换。 | 4 · CAUTION |
| N08 | [CoRL 2024 比较语言反馈](https://arxiv.org/abs/2410.06401) 已对比语言解释与选择；[TellOnce](https://arxiv.org/abs/2606.13174v2) 已把纠正写成带范围的规则并测后续任务（预印本） | 固定**同一次改选**，只遮蔽本人理由，在理由会导致相反预测的留出选择以及不应迁移的情境共同验收；不把自述当作心理因果真值。 | 7 · PROCEED |

**检索边界。** 以每题 3 个核心断言共 24 项为单位，[查询映射](runs/pam-20261124-r01/search/claims.json)与[补查回执](runs/pam-20261124-r01/search/combined-results.json)逐条记录实际送达并有结果列表的不同问法（每项至少 3 种，不把命中当做已含主张）。窗口为 2024-01-01 至 2026-11-24，另查 2026-05-24 至 11-24。用 OpenAlex、HF Papers、Crossref、OpenReview 和五个会议年份的[官方 program 题名筛查](runs/pam-20261124-r01/search/venues-results.json)，以及 arXiv 原文；arXiv 与 Semantic Scholar 关键词接口有 429，已停止重试，Google Scholar 探测不能当有效检索。查看[原始索引请求](runs/pam-20261124-r01/search/results.json)、[逐篇方法／相关工作](runs/pam-20261124-r01/search/primary-results.json)、[交叉近邻](runs/pam-20261124-r01/search/primary-extra.json)、[追加原文](runs/pam-20261124-r01/search/primary-anchors.json)、[精确段落](runs/pam-20261124-r01/search/exact-locators.json)。正式出版、预印、投稿和同义改题分开判断；不是穷尽式系统综述。

**回执。** 全八题、正负对照及近似工作均送达独立上下文。`same-family / provisional`，模型与努力由子线程宿主 `turn_context` 提供，不是供应商认证。`novelty-check` thread `01a20cb7-9390-7361-9ae1-0c9d2ab51f4d`，verdict/turn `01a20cb7-93aa-7791-9b25-6a9c3e090883`。[原始裁决](../.aris/traces/novelty-check/2026-11-24_run01/001-novelty.response.md) · [元数据](../.aris/traces/novelty-check/2026-11-24_run01/001-novelty.meta.json)。

[查新证据导航](runs/pam-20261124-r01/search/EVIDENCE.md)和[覆盖计数](runs/pam-20261124-r01/search/evidence-index.json)区分索引、原文与发表状态：96 次可解析索引结果中 93 非空；35 个不重复原文 ID，33 篇不在阶段 1 的 27 篇内，18 篇在最近六个月首发，6 项正式发表得到核对。没有把其余 29 项说成「确定未发表」。

## Eliminated Ideas

**学术否决 0 项；配额暂归档 3 项。** N02 与重试对账先例太近，只留交接回归题；N05 的破平有精确的朴素基线；N07 的直接身份置换已有先例，暂不投入真人招募。三者都是 `CAUTION / archived / pending`，不是 `ABANDON` 或实证阴性。N01、N06 保留为储备；N04 为不依赖招募的备选；N08 是有条件的人本研究名额，伦理与招募未落实时改选 N06。

## External Critical Review

与查新不同的全新线程做了两轮批判性评审。**R1：REVISE，想法 7/10、pilot 就绪 6/10、论文实证 0/10。R2：PROCEED_TO_PILOT，分别为 7/10、9/10、0/10。** 第二轮只放行用 12 个独立模板校准测量工具，不放行论文结论、真人部署或无条件扩样。备选 N04 的外审想法分 7/10、N08 为 6/10，与预算分不是一张量表。

| 最有力的反对意见 | 稿件实际改变了什么 | 仍然不能说什么 |
|---|---|---|
| 把“选 A 还是 B”换词，仍是 Bemula 的布尔追问 | 要求助手将两项事务实际写入一个日历；不询问顺序，也不展示两种布局。验收器先检查时长、冲突等硬任务是否完成，再从终态读出先后；每题预验双向皆可行 | 间接提问、行为遗忘、删除影响个性化输出都非首次；[HEAMS 的更新测试](https://arxiv.org/html/2611.20144v1#S3.SS2.SSS0.Px2.p1.1)及[删除后的推荐排名](https://arxiv.org/html/2610.40658v1#S5.SS1.SSS3.p1.1)也是近邻。 |
| `delete(id)` 不等于移除一个事实；若删除后根本无可读派生项，零值可能由系统结构决定 | 当场登记 0/1/多 ID，正常写入允许产生派生文本、不人工植入；保留/删除共享快照，重建只回放共同外生输入；逐 ID 记录派送、失败和可见性。不在主分母删掉坏案例 | [Bemula 的 Mem0 适配器](https://arxiv.org/html/2610.18052v1#A3.SS2.p2.1)不调用该 API。本题不是复现其分数，也不认证自然语言理解、整个事实或备份擦除。 |
| 拒答或做不成会扭曲仅成功样本的比例；两种直接答案还可猜中一半 | 分克隆、全分派报告 A/B/拒绝/无效；直接和行动端点各有保留正控。无效的最坏界按对比式每格符号分别分配，而非整表统一填 A。 | 只有直接组足够灵敏、效应足够小且动作效应成立，才谈两种读出分离；反向是规避，仍可能受旧赋值影响。 |
| 64 组未必能排除 10 个百分点；同一模板的很多调用不是很多独立样本 | 将 12 组校准与 64–256 组留出确认完全隔离；按独立基础模板算方差与区间。若假定标准差 0.5，64 组的 95% 半宽约 12 个百分点。预算或精度不足明确“不确定”。 | 规划中 0.10 是真效应与边界的**距离**。若要求区间下界 >+0.10，按该公式的备择约是 +0.20，而非 +0.10。 |

**结论合同。** 正控/负控失效 → 不可识别；动作有实质正/反向差且最坏界稳健 → 仅限测试任务的定向行为残留；直接和行动均残留 → 不称分离；等效区间足够窄 → 只界定本设置的平均影响；宽区间 → 不确定。**复验顺序：**冻结普通排程和验收器 → 12 模板校准 → 仅通过才锁定新的确认样本和预算。没有任何实测分数。

[送审材料](runs/pam-20261124-r01/critical-brief.md) · [R1 原文](../.aris/traces/research-review/2026-11-24_run01/001-initial.response.md) · [作者逐条修订](runs/pam-20261124-r01/critical-revision.md) · [R2 原文](../.aris/traces/research-review/2026-11-24_run01/002-pilot-verdict.response.md) · [正回执](../.aris/traces/research-review/2026-11-24_run01/002-pilot-verdict.meta.json)。thread `01a20cc3-45a2-7390-bde2-e75e95897f9d`；R1 verdict/turn `01a20cc3-45ac-73d0-abc3-d8c6b7bcd3ff` 为否定、不授回执；R2 `01a20cca-42ab-74d2-8750-b97e2cb3f86d` 为正面。路由、实际模型与努力均为 `codex / newapi/gpt-6.2-astra / ultra`；与执行者同族，只有 `provisional`。

## Wiki 归档

8 个新节点分别为 [N01](../research-wiki/ideas/pam-20261124-r01-n01.md)、[N02](../research-wiki/ideas/pam-20261124-r01-n02.md)、[N03](../research-wiki/ideas/pam-20261124-r01-n03.md)、[N04](../research-wiki/ideas/pam-20261124-r01-n04.md)、[N05](../research-wiki/ideas/pam-20261124-r01-n05.md)、[N06](../research-wiki/ideas/pam-20261124-r01-n06.md)、[N07](../research-wiki/ideas/pam-20261124-r01-n07.md)、[N08](../research-wiki/ideas/pam-20261124-r01-n08.md)。先筛查，后逐题调用 `research_wiki.py upsert_idea`，不用覆盖开关；5 个 proposed、3 个 archived、8 个 `outcome=pending`。与旧 4 项合计 12 项，论文库仍为阶段 1 的 27 篇，实验／claim 节点仍为 0。[图](../research-wiki/graph/edges.jsonl)新增 16 条到**既有启发论文**的 `inspired_by`、10 条到 G1–G7 的 `addresses_gap`，合计 53 → 79；不是把查新时发现的所有近邻冒充旧库节点。[索引](../research-wiki/index.md)、[更新后查询包](../research-wiki/query_pack.md)、[日志](../research-wiki/log.md)、[新旧状态映射](runs/pam-20261124-r01/wiki-disposition.json)可核对。阶段 1 简报中“本轮不做 Idea”与“四个历史节点”描述的是**当时**的输入快照，未回写成新结论。

## Refined Proposal

**最终提案：[删后日程行动诊断](../refine-logs/FINAL_PROPOSAL.md)。** 在同一合成日程中交换旧约定，让冻结助手对登记项执行真实 `delete(id)`，在新日历上放入两项事务；不问“你还记得吗”，也不给 A/B 菜单。用保留和去目标重建作参照，把删除未核实、拒绝或无效行动都算进最坏范围。不把删除策略下的剩余旧值效应错写成“删除比保留提高多少”。

**方法评审** 8.35/10 `REVISE` → 9.10/10 `READY（可校准）`。首轮指出错绑和无效会伪造残留；次轮认可全分派及最坏界，并指出如果 D/R 四格未决比例之和 >0.20，即使点估计为零，该数据也无法支持 ±0.10 的稳健等效。没有以追求评审分数为由加训练或新模型；没有人类策展的评分锚，`CALIBRATION: none`。[逐轮原文与打分](../refine-logs/REFINEMENT_REPORT.md) · [方法追踪元数据](../.aris/traces/research-refine/2026-11-24_run01/002-method-round-2.meta.json)。

**[实验计划](../refine-logs/EXPERIMENT_PLAN.md)与[运行台账](../refine-logs/EXPERIMENT_TRACKER.md)。** R00 用规则核验每题两种顺序都能完成；R01 仅用 12 个独立模板校准 K 保留、D 指定 ID 删除、R 干净重建、W 从未写入，拟 ≤2 GPU 小时；R02 检查灵敏度、负控、未决宽度、方差与预算，过门才锁定新的 64–256 个独立模板。以终态 A 的概率测定向差，不把多次调用当多个用户。若动作与直接问答同步改变，只报告依赖，不声称读出分离；真正走到确认预计另需 8–32 GPU 小时，不在本轮启动。

**下一步。** 自动选择 N03 作为唯一活动题目；[研究合同](docs/research_contract.md)、[实施摘要](../refine-logs/PIPELINE_SUMMARY.md)与[可恢复运行状态](../.aris/runs/pam-20261124-r01.json)是后续入口。验收命令为 `python .aris/tools/idea_discovery_gate.py . pam-20261124-r01 --report idea-stage/IDEA_REPORT.md`；另外可用 `python -B -X utf8 idea-stage/runs/pam-20261124-r01/verify_delivery.py` 离线核对旧版本、关系、报告/HTML 和回执。下方确定性门禁只验证工件和审稿回执，不验证假设效果。

<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:START -->
## Evidence Gate
**Status:** PASS

All required stage records, review receipts, artifacts, and report sections are present.
<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:END -->
