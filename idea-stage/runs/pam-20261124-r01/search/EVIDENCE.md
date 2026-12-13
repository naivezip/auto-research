# PAM 定向文献证据｜截至 2026-11-24

这是查新输入，不是独立评审结论，也不是“无人做过”的证明。未下载行为数据、参与者记录、模型权重或运行实验。**[总索引](evidence-index.json)** 以无版本 arXiv ID 去重，另保留按截至日选择的版本、题名、首次提交日、发表状态和原文段落。检索题名与新版题名不同时用后者。35 篇读原文的比较对象中，33 篇不在阶段一的 27 篇专题清单内；不能据此说 33 篇都是项目此前不知晓的文献。Bemula 与 PERMA 是本轮复核的阶段一锚点。

## 检索范围与失败

- N01–N08 各有 3 个核心 claim。首轮 [claims.json](claims.json) 有 24 个独特检索词组；补轮增加每候选两个针对差异的问法，不用一个总主题替八项。每个 claim 至少有三个不同字符串**实际返回非空索引列表**；逐条成功查询、方法表述和源见 [combined-results.json → per_claim_actual_search_coverage](combined-results.json)。这只证明找过，不表示列表中有论文印证每个 claim。
- 首轮与补轮合计：OpenAlex 48、Hugging Face Papers 40、Crossref 8 次返回可解析列表（93 个非空、3 个空）；另有 Semantic Scholar 关键词 429、arXiv Atom 关键词 429 和 arXiv 高级网页查询读超时各一次。其他计划中的该源查询标为**未发送**，未追打限流。分别见[首轮](results.json)、[补轮](combined-results.json)。另有少数显式题名查找，不混入以上计数。
- 全窗 `2024-01-01`–`2026-11-24`，近窗 `2026-05-24`–`2026-11-24`，两端均包含。OpenAlex 分窗、Crossref 近窗；HF 有排名上限，仅对返回候选按其日期字段后筛，不是全库近窗检索。最终近窗清单按 **arXiv 首次提交** 单列，35 篇中为 18 篇，每个候选均至少有一个近窗原文；出版社日期或 HF 再推送日期均不替代首发。arXiv 自身关键词端点这次没有可用结果，近窗不可声称穷尽。
- [官方会议程序与 OpenReview](venues-results.json)：在 ICLR 2025/2026、NeurIPS 2025、ICML 2025/2026 公开程序页面分别解析 3,827 / 5,468 / 5,858 / 3,339 / 6,628 个题名链接，按候选特征筛；这不是阅读全文或逐篇确认主会轨道。OpenReview 各候选发出一次题名搜索，过滤非论文论坛。Google Scholar 控制查询进入 `Verifying...`，不是零篇命中。未以主持人端的 web 工具结果替代本地测量。
- 三份原文证据：[首批](primary-results.json)、[结合项命中](primary-extra.json)、[补锚点](primary-anchors.json)。35/35 取得原摘要；30/35 取得明确相关工作/背景与方法章节；4 篇没有定位到单列相关工作，保留作者引言作为对照并明确标识；Park 等 1 篇 arXiv HTML 不可用，改核 [v4 原 PDF 与作者全文转录的方法/既有工作](exact-locators.json)，非 AlphaXiv 的生成综述。[定点复读](details-results.json)保留原段标题、锚点和有限摘录；字面未命中不能用于否定。
- [总索引](evidence-index.json)单列已核的 6 项正式记录，包括 [ACL Findings: Memora](https://aclanthology.org/2026.findings-acl.1337/)、[ICLR 2026: Unlearning Isn't Invisible](https://iclr.cc/virtual/2026/poster/10008567)、[KDD 2026: EverMemBench](https://doi.org/10.1145/3770855.3817589)、[WWW Companion: CAG](https://doi.org/10.1145/3701716.3715490)、[CoRL 2024: Comparative Language Feedback](https://openreview.net/forum?id=1tCteNSbFH)、[EMNLP 2026: BenchPreS](https://aclanthology.org/2026.emnlp-main.1040/)。其余只标本轮已核预印本，不断言从未发表；投稿留言不等于录用。

## 与候选差异直接相关的实验设计

| 候选 | 已有原文足以说明什么 | 仍须候选自己交代的条件（非排他性声明） |
|---|---|---|
| N01 自己的事实草稿→履约 | [StateAuditor](https://arxiv.org/abs/2608.01619v1) 已研究旧偏好、草稿核验及资源匹配对照；[PrefDiag](https://arxiv.org/abs/2610.30573v1) 有证据干预与 GUI 执行探针；[Wrong but Useful](https://arxiv.org/html/2608.14375v2#Sx4.SSx3.SSS0.Px1.p1.1) 已固定接收者移除缓存消息，并区分消息答案是否正确。 | 只能把同一更新证据、同一份自己产生的事实草稿、随机展示与否和订单实际履约的交互当待测差异；不可称首分事实与行为，或首做消息移除。 |
| N02 失回执、交接后恰一次 | [LIMBO](https://arxiv.org/html/2609.29095v1#S4.SS0.SSS0.Px4.p1.1) 已测失回执、重试、读回、幂等、缺做/重复与独立效果账本；[Idempotency Is Not Recovery](https://arxiv.org/html/2611.23353v2#S3.SS1.p4.1) 区分抑制重复与查明外部状态；[CONPACT](https://arxiv.org/abs/2608.11242v2) 已测压缩后工具操作是否遵守原约束。 | 压缩**是否保住可绑定的原操作编号**对可核验恢复的增量，需与原生幂等/外部账本、同名条目和无可查编号条件分开；不能声称提出恰一次、核对状态或通用的无条件保证。 |
| N03 删除后下游选择 | [Bemula](https://arxiv.org/html/2610.18052v1#S3.SS4.p1.1) 已测用户请求删除、无请求对照与保留；[Memora](https://aclanthology.org/2026.findings-acl.1337/) 已测过时记忆影响推荐；[Unlearning Isn't Invisible](https://arxiv.org/html/2506.14003v5#A3.SS0.SSS0.Px1.p1.1) 用无关输入辨识参数模型是否被遗忘训练；[Misinformation Without Triggers](https://arxiv.org/abs/2610.02886v1) 已区分更正事实与下游选择残留。 | 要辨识的是此前被随机赋予的**具体普通布局**，而不是“是否实施过删除”，且只针对外存助手、无原词的组合行为和保留对照；没有物理擦除推论。 |
| N04 账户相同、受益人不同 | [EverMemBench](https://doi.org/10.1145/3770855.3817589) 与 [GroupMemBench](https://arxiv.org/html/2605.14498v2#S3.I2.i3.p1.1) 有角色/说话者归因；[VehicleMemBench](https://arxiv.org/abs/2603.23840v1) 有多用户偏好、冲突、工具和最终环境状态；[One Assistant, Many Memories](https://arxiv.org/abs/2611.04867v2) 有多人信息合成与群组答复。 | 保持发话者、账户和内容不变，仅改本次受益人，且分别检验后来给两人的订单。不把多人记忆、角色信息或多人行动本身称为新颖。 |
| N05 平局才使用个人偏好 | [RPEval](https://arxiv.org/html/2601.16621v1#S3.SS1.SSS0.Px1.p1.1) 已分 Ignore/Support/Dominate；[PCA-Bench](https://arxiv.org/html/2610.39550v2#S3.SS5.p3.1) 在固定文稿/请求时改变画像，并分别计任务接受、偏好落实、冲突覆盖；[BenchPreS](https://aclanthology.org/2026.emnlp-main.1040/) 已配对度量误用与合宜使用。 | 明确排序公理由任务给定，改变首要目标的选项差距而不是换指令/画像；“有时抑制”以及词典序本身不是新主张。 |
| N06 局部性置换与成本交叉 | [Agent Memory: Characterization…](https://arxiv.org/html/2606.06448v2#S4.SS5.p4.1) 已按到达模式对比构建/查询摊销；[A Year in LLM Serving](https://arxiv.org/html/2608.13573v2#S6.SS3.SSS1.p1.1) 基于生产轨迹研究缓存（会话由记录重建）；[CAG](https://doi.org/10.1145/3701716.3715490) 已比较长上下文缓存与 RAG。 | 固定同一请求多重集与写入边界，仅变请求相邻性，在真实后端并以质量匹配计入写读、逐出和延迟；“出现摊销”或“缓存影响效率”不够。 |
| N07 独立留出、本人/他人 | [Park 等 v4](https://arxiv.org/abs/2411.10109v4) 已把个体预留回答与两周重测并列；[Item-Mean Surrogates](https://arxiv.org/html/2608.29455v2#S2.SS1.p4.1) 分离群体题均值与可重测个人偏差；[Separating Memory… 附录 K](https://arxiv.org/html/2609.33321v2#A11.SS0.SSS0.Px1.p3.1) 已在 1,753 个任务比对本人和错误人物画像，报告 rubric 质量差 0.056475，不是准确率。[定位出处](exact-locators.json)：该文与补轮 OpenAlex N07 Q4 第 2 条独立收敛；精确附录锚点由独立 reviewer 提供。 | 不能把 own-vs-other、题均值、真人留出或重测视为首创。只剩预先匹配的他人、本人明确独立选择、任务相关匹配和重测这套组合的可检验具体增量；对错配噪音须设对照。 |
| N08 真人纠错理由的迁移 | [CoRL 2024 比较式语言反馈](https://openreview.net/forum?id=1tCteNSbFH) 已把真人语言反馈与二元偏好对照；[PAHF](https://arxiv.org/html/2602.16173v1#S3.SS2.p5.1) 已用事后反馈更新个人记忆；[TellOnce](https://arxiv.org/abs/2606.13174v2) 用纠错形成有范围、可修改的规则并检验后续行为；[Data-Centric Human Preference with Rationales](https://arxiv.org/abs/2407.14477v4) 的理由为机器生成，不是用户本人原因。 | 应以同一人、同一旧纠错结果，只遮蔽该人理由，并使后续两种解释给出相反动作，另设“不应迁移”项；不要声称首先使用语言理由、把纠错写入记忆或测试未来任务。 |

## 复跑

Python 3.10+，标准库。脚本按自身目录解析输入，写入本目录；快照默认不可覆盖。整套复跑时，在 `idea-stage/runs/<新运行名>/search/` 只放入本目录的 Python 脚本及五份输入 JSON（`claims.json`、`combined.json`、三份 `selection*.json`），从新目录执行下列命令；阶段一 27 份记录由相对项目根的只读路径解析。若只重跑单一查询阶段，可指定新的 `--output`；下游脚本默认读取这里列的规范文件名。证书验证始终开启，若系统 CA 不可用可显式设置 `SSL_CERT_FILE`。复跑的排序、版本和索引状态可能变化。

```text
python -B retrieve.py probe
python -B retrieve.py search
python -B combined.py
python -B venues.py
python -B primaries.py
python -B primaries.py --input selection-extra.json --output primary-extra.json
python -B primaries.py --input selection-anchors.json --output primary-anchors.json
python -B details.py
python -B located.py
python -B index_evidence.py
```

勿改原冻结文件。`venues.py` 可与关键词检索并行。本文不把检索覆盖率换成创新分数。
