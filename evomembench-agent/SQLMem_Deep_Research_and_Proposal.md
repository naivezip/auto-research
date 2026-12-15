# SQLMem 深度调研、对抗性新颖度审查与实验规划

> **ARIS Profile**: `[ARIS effort: balanced | assurance: draft]`
>
> **Review Provenance**: `review_independence: "same-family"` | `acceptance_status: "provisional"`（基于独立冷上下文审稿子代理对抗评审）
>
> **Target Benchmarks**: DreamBench-SWE (`arXiv:2608.20664`, `v2.1`) + EvoMemBench (`arXiv:2605.18421v3`, NeurIPS 2026 E&D)

## 1. 核心结论与定位（Novelty Verdict）

**结论：如果只做“SQLite 建表 + FTS5 + 简单门控”，在顶会（ACL / NeurIPS / ICLR）的定位属于 *Borderline Reject (Incremental)*；必须升级为 *SQLMem v2* 并验证“零向量 / 低 Token 开销下的帕累托支配（Pareto Dominance）”或“可证伪的残差门控机制”，才具备顶会录用潜力。**

### 与 2026 最接近先前工作的精确边界

| 先前工作 | Venue / Date | 已有技术 | 未解决的 Gap（我们的精确 Delta） |
| ----- | ----- | ----- | ----- |
| **APEX-MEM** (`arXiv:2604.14362`) | ACL 2026 Mains (Amazon AGI) | SQLite 属性图 + append-only 事件 + 只读 `GRAPHSQL`（`SELECT`/`WITH`） | **1)** 去掉 `SEARCH` 后，`GraphSQL-only` 在 LOCOMO 掉点 **`-7.55` pts**（open-domain **`-11.18` pts**），且因反复探查 schema 导致 **`3.3x` 工具调用（`27,282` vs `8,260`）**、平均 **`81,604` tok/query**（构图 `2.69M` tok/conv）。  **2)** 仅测对话 QA（LoCoMo/LongMemEval），未测 SWE 与 EvoMemBench 修订/拒答/执行。 |
| **SuperLocalMemory** (`arXiv:2603.02240`) | arXiv Feb 2026 | 纯本地 `SQLite + FTS5` + Leiden 图聚类 + 贝叶斯信任打分（中位延迟 `10.6ms`） | 聚焦防投毒（OWASP ASI06）与个性化排序，无 `state_slots` 版本覆写链（`supersedes_id`），无作用域硬过滤与上下文残差门控，未测 DreamBench-SWE / EvoMemBench。 |
| **Memory as Infrastructure / SIx Harness** (`arXiv:2609.05510`) | arXiv Aug 2026 | 提出 *Silence must be the default; precision beats recall*，精度门控注入 + 反重复存储 | 底层仍依赖 `claude-mem`（BM25+向量混合），且为 `N=1` 生产案例（`78,933` 次 hook），缺乏受控基准评测与模块消融。 |
| **PROJECTMEM** (`arXiv:2606.12329v2`) | arXiv Jun/Sep 2026 | append-only 类型化纯文本日志 + 确定性 pre-edit MCP 治理，无向量库 | 无 SQL 关系查询与 FTS5 检索，仅面向编程治理。 |
| **The Compliance Trap** (`arXiv:2607.10608`) & **Correlated Promotion** (`arXiv:2609.30813`) | NeurIPS 2026 / Sep 2026 | 量化盲从冲突记忆崩溃（17%–31%）与错误信念 `97%–99%` 传播率 | 侧重失败诊断或写入端多智能体准入，未给出基于关系槽位+残差门控的统一架构。 |

## 2. 冷上下文审稿暴露的 4 个致命攻击（Killer Attacks）与修复方案（SQLMem v2）

独立冷上下文审稿子代理指出了原版设计中 4 个在真实跑分和审稿中必定被击穿的漏洞，必须在立项写代码前逐一修复：

### Attack 1：残差门控的循环论证与“Easy 题盲从悖论”

* **攻击点**：原设计检查“检索到的记忆是否已包含在当前活跃上下文中”。但在 EvoMemBench `CROSSEP-KNOW Easy` 上，**用户 Prompt 很短，里面根本不包含答案——模型是靠自身参数化权重就知道答案**。按“当前文本里没有就放行”的规则，门控依然会把冗余/干扰记忆塞进去，照样触发 Compliance Trap 导致 Easy 掉点。此外，若用额外 LLM/NLI 判断语义蕴含，又会重新引入高昂的 Token 和延迟。

* **SQLMem v2 修复（双路门控：硬作用域 + 参数必要性分离）**：

  1. **确定性作用域与版本前置过滤（Zero-LLM）**：在 SQL 层直接用 `status = 'active'` 与 `scope_repo` / `scope_env` 硬过滤，先砍掉 `OverscopeRate` 与 `StaleUseRate`。

  2. **参数先验与冲突仲裁（Uncertainty / Conflict Gate）**：对知识问答类任务（如 `CROSSEP-KNOW`），先区分“高置信常识/参数可解问题”与“依赖特定会话/私密工程约束的残差问题”（仅当 query 命中特定实体/私密标识符、或模型自检置信度低/显式请求历史状态时才注入 `episodes`/`state_slots`，否则直接 **Abstain**）。

### Attack 2：FTS5 词汇不匹配 vs. APEX-MEM 的 `-11.18%` 教训

* **攻击点**：`DreamBench-SWE` 有精确文件名/符号名（FTS5 天然优势），但 `EvoMemBench`（`INEP-KNOW`、`CROSSEP-KNOW`、Trading Bots）大量依赖语义改写（如 `"HTTP 429"` vs `"API rate-limit"`）。如果只靠单句关键词 `MATCH`，`episodes_fts` 会返回 0 条结果，导致静默失忆。

* **SQLMem v2 修复**：

  1. **零向量多别名查询扩展（Query-Time Lexical Expansion）**：在调用 `episodes_fts` 时，由主模型在单次工具参数中同时生成 3–5 个同义词/缩写/标识符变体（如 `("429" OR "rate limit" OR "throttl*" OR "backoff")`），零向量库开销下补齐语义召回。

  2. **去教条化的实证对比**：在消融实验中必须设立 **SQLMem (Zero-Vector FTS5) vs. SQLMem (+Hybrid Embeddings)** 对照组，实测在 SWE 与 EvoMemBench 语义任务上的精度-成本帕累托边界，不空喊“绝对不用向量”。

### Attack 3：写入端 `slot_key` 漂移与坏规则污染（Trading Bots 崩溃）

* **攻击点**：如果 Session 1 抽取 `slot_key = 'python_version'`，Session 2 抽取 `'py_ver'`，精确 `WHERE slot_key = :k` 就无法关联 `supersedes_id`，导致新旧两个 `active` 槽位共存，`StaleUseRate` 复活。同时在 `CROSSEP-EXEC` Trading Bots（`ACE` 从 `54.0%` 跌到 `14.0%`）上，从失败轨迹总结出的错误 `procedural_rules` 会因为 `evidence_count` 累加而被“高置信度”地反复注入。

* **SQLMem v2 修复**：

  1. **写前 FTS5 槽位对齐（Write-Time Slot Resolution）**：写入新 `state_slots` 前，先用 FTS5 对同一 `scope_repo` 下的现有 `active` 槽位做键名+值相似度检索；若命中已有槽位，强制继承其规范 `slot_key` 并写入 `supersedes_id`，同时将旧槽位原子更新为 `status = 'superseded'`。

  2. **结果验证准入（Outcome-Verified Rule Admission）**：`procedural_rules` 严禁从单次未验证轨迹或失败轨迹直接晋升为 `active`；必须通过环境执行器成功（`oracle/test pass`）或用户显式确认后才可置为 `active`，失败教训仅作为带 `outcome = 'failed'` 的 `anti_pattern` 存储（只做避坑提醒，不做指令覆盖）。

### Attack 4：预编译模板在多跳组合查询上的表达力受限

* **攻击点**：固定参数化模板虽然消灭了 `APEX-MEM` 的 `3.3x` schema 探索开销，但遇到“在 repo Z 从 X 切换到 Y 之后改了什么”这类跨表多跳查询时会失效。

* **SQLMem v2 修复（模板优先 + 单跳有界 Fallback）**：

  * 90% 常规查询走 4 个预编译模板（`get_active_slots`、`get_slot_history`、`search_episodes_fts5`、`get_scoped_rules`），1 次调用完成；

  * 仅当模板返回空或用户问题显式包含时间/聚合/多跳约束时，才触发 **单次** 带内联 Schema 提示的只读 `SELECT` / `WITH ... SELECT` Fallback，从根源上掐断多轮探索循环。

## 3. SQLMem v2 核心 Schema 蓝图（SQLite + FTS5）

```sql
-- 1. 原始证据表（Append-Only，永不销毁原始记录，对齐 DreamBench-SWE 不变量）
CREATE TABLE episodes (
    episode_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id   TEXT NOT NULL,
    scope_repo   TEXT DEFAULT '',
    scope_env    TEXT DEFAULT '',
    role         TEXT NOT NULL, -- user / assistant / tool / oracle
    content      TEXT NOT NULL,
    created_at   TEXT NOT NULL
);

CREATE VIRTUAL TABLE episodes_fts USING fts5(
    content, scope_repo, session_id,
    content='episodes', content_rowid='episode_id',
    tokenize='porter unicode61'
);

-- 2. 版本化状态槽位表（支持 O(1) 覆写、修订链追溯与写前 FTS5 键对齐）
CREATE TABLE state_slots (
    slot_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    slot_key          TEXT NOT NULL,
    slot_value        TEXT NOT NULL,
    status            TEXT NOT NULL CHECK(status IN ('active', 'superseded', 'retracted')),
    supersedes_id     INTEGER REFERENCES state_slots(slot_id),
    scope_repo        TEXT DEFAULT '',
    scope_env         TEXT DEFAULT '',
    source_episode_id INTEGER NOT NULL REFERENCES episodes(episode_id),
    updated_at        TEXT NOT NULL
);

CREATE VIRTUAL TABLE state_slots_fts USING fts5(
    slot_key, slot_value, scope_repo,
    content='state_slots', content_rowid='slot_id'
);

-- 3. 作用域受限的程序性规则表（仅准入经过验证的规则）
CREATE TABLE procedural_rules (
    rule_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    trigger_pattern   TEXT NOT NULL,
    instruction       TEXT NOT NULL,
    outcome_type      TEXT NOT NULL CHECK(outcome_type IN ('verified_rule', 'anti_pattern')),
    scope_repo        TEXT DEFAULT '',
    scope_env         TEXT DEFAULT '',
    scope_tool        TEXT DEFAULT '',
    status            TEXT NOT NULL CHECK(status IN ('active', 'superseded', 'disabled')),
    source_episode_id INTEGER NOT NULL REFERENCES episodes(episode_id),
    updated_at        TEXT NOT NULL
);
```

## 4. 不可缺省的实验计划与消融矩阵（Experiment Plan）

### 核心待证 Claims

* **C1（SWE 记忆卫生优势）**：在 DreamBench-SWE `v2.1` 上，SQLMem v2 显著超越 `B0 (11.67%)`、`B5 (45.56%)` 与 `DF-hybrid (46.11%)`，并将 `StaleUseRate` 与 `OverscopeRate` 压低至显著低于基线水平。

* **C2（破除 EvoMemBench 三大退化）**：在 EvoMemBench 上，SQLMem v2 在 `INEP-KNOW` 记忆修订上**不低于 No-Memory（65.0%）**，在 `CROSSEP-KNOW Easy` 上**不退化（≥ 52.1%）**，且在 `CROSSEP-EXEC Trading Bots` 上**不崩溃（≥ 54.0%）**。

* **C3（效率与消融必要性）**：相比 `APEX-MEM (GraphSQL-only)`，预编译模板+FTS5 将工具调用次数与每查询 Token 成本降低一个数量级；相比 `+Hybrid Embeddings`，纯 FTS5 在 SWE 上无显著损失且在语义任务上可通过查询扩展保持竞争力。

### 必跑基线与消融清单（API + CPU 沙盒可执行）

| 阶段 | 实验组 | 目的与对应 Claim |
| ----- | ----- | ----- |
| **M0 Sanity** | `episodes` / `state_slots` 单元测试 + 5 条人工构造冲突/作用域样例 | 验证写前 `state_slots_fts` 键对齐、`supersedes_id` 闭环与残差门控 `Abstain` 逻辑。 |
| **M1 外部基线** | `B0 (No-Memory)`、`Full-Context Oracle`、`B5`、`B5-MEM0-LIT`、`APEX-MEM (Full & GraphSQL-only)`、`SuperLocalMemory` | 建立双基准（DreamBench-SWE `v2.1` + EvoMemBench 4 轴）公平基线。 |
| **M2 主方法** | `SQLMem v2 (Full)` | 报告 Pass@1、Token/Query、工具调用次数，以及 `RepeatedErrorRate`、`IrrelevantImportRate`、`StaleUseRate`、`OverscopeRate`。 |
| **M3 核心消融** | 1. `w/o Context-Residual Gate`  2. `w/o Write-Time Slot Resolution`  3. `w/o scope_* hard filters`  4. `Free-form SELECT vs. Compiled Templates`  5. `Zero-Vector FTS5 vs. +Hybrid Embeddings` | 严格拆解每个组件的真实贡献；必须分层报告 `Easy` vs `Hard` 与弱/强模型下的 SQL 语法错误率。 |

## 5. v2 深度调研补充：2026 选择性门控、记忆更新与 `DF-hybrid` 边界（2026-12-15 更新）

在针对 **SQLMem v2**（写时槽位对齐 + 预编译模板 FTS5 + 残差门控）做第二轮专项检索与 `DreamBench-SWE` 源码深挖后，新增以下 5 篇 2026 直接相邻工作及 1 个关键源码对比，进一步锁定论文的不可替代边界：

### 5.1 2026 门控与记忆更新最新文献对齐

| 论文 | 核心机制 | 与 SQLMem v2 的精确差异 |
| ----- | ----- | ----- |
| **SEDM** (`arXiv:2509.09498v4`, Oct 2026) | 提出 Write (重放 A/B 测试准入) + Organize + Use (**Calibrated Memory Gate / CMG**)。指出全量注入虽救回 73 个失败但也把 **32 个原本能对的题带偏**，CMG 可减少 `19–31%` 输入 Token。 | SEDM 依赖高成本的 A/B 重放准入与在 LoCoMo 学习的 CMG；**SQLMem v2 免训练**，且把门控建立在 SQLite 确定性作用域、写时槽位版本链与参数必要性分离之上。 |
| **RSCB-MC** (`arXiv:2604.27283v1`, Apr 2026) | 面向编程修复代理的 **风险敏感上下文老虎机（Contextual Bandit）**，用 16 维特征（如 `score_margin`、`path/stack_signature_match`、`token_budget_remaining`）决定是否注入检索到的 bug-fix 对或弃权。 | RSCB-MC 只解决“**读时**对已检索 Bug-Fix 对的 Bandit 弃权”，不解决**写时** `state_slots` 语义漂移对齐与 `supersedes_id` 状态修订，也不针对跨会话知识演化基准（EvoMemBench）。 |
| **MUSE** (`arXiv:2610.38332v1`, Oct 2026) | 面向科学计算编码的多层记忆 + 选择性运行时注入。 | 聚焦科学计算内核与代码库经验复用，未建立关系型 `state_slots` 覆写与零向量 FTS5 架构。 |
| **Supersede** (`arXiv:2606.27472v1`, Jun 2026) | 诊断记忆更新鸿沟，用 **GRPO 强化学习**训练模型覆写有界笔记，防止旧值残留。 | 依赖 GPU 后训练（GRPO）改变模型权重；**SQLMem v2 纯靠外部 SQLite 状态机实现零训练 O(1) 覆写与可审计历史链**。 |
| **Category-Conditioned Retention** (`arXiv:2610.07100`, Oct 2026) | 在记忆**写入边界**按断言类别设置选择性保留阈值，防止低置信断言污染后续推理。 | 聚焦写入端阈值准入；与 SQLMem v2 的 `outcome_type` 验证准入互补，但未覆盖读取端残差门控与 SQLite 模板检索。 |

### 5.2 为什么 `DreamBench-SWE` 自带的 `DF-hybrid` 没跑赢 `B5`？

查看 `iroiro147/dreambench-swe` 源码（`memory_store.py`、`retrieval.py`、`contradiction_repair.py`、`consolidation.py`）发现：`DF-hybrid` 其实已经内置了局部作用域的 `ContradictionRepair` 与 `supersedes` 逻辑，但在 v2.1 中仍仅得 `83/180 (46.11%)`，与纯逐字事件检索 `B5 (82/180, 45.56%)` 几乎无差异（V2 主对比 `p=0.518`）。根因在于源码层面的三个局限：

1. **底层存储与检索**：`MemoryStore` 是内存字典列表，检索依赖简单的正则词集合交集（`_tokens()`），既无 FTS5 BM25 词干/短语排序，也无查询扩展；

2. **默认修复器过于保守**：`ContradictionRepair` 的默认 `default_judge` 为纯保守启发式，无法在写入新状态时跨别名对齐同一 `slot_key`，导致 `StaleUseRate` 仍高达 `20.0%`；

3. **缺少读取端“残差弃权”**：`RetrievalTask` 只做过滤与预算截断，没有针对“当前上下文已含最新事实”或“常识可解”的 `Abstain` 门控，导致 `IrrelevantImportRate` 高达 `47.4%`。

### 5.3 SQLMem v2 门控的形式化规则（解决 Attack 1）

将 `Context-Residual Gate` 明确拆解为两步可独立消融的确定性/轻量规则（不引入额外 NLI 模型）：

1. **Step A — 关系硬过滤与活跃覆写（Zero-LLM）**：

   * SQL 查询强制附加 `status = 'active'` 及当前上下文作用域 `(scope_repo IN (:repo, ''), scope_env IN (:env, ''))`；

   * 若当前上下文（用户输入、最近工具输出、已打开文件）已显式出现某 `slot_key` 的更新值，读取门控直接屏蔽库内旧值并异步触发 `supersedes_id` 写入更新。

2. **Step B — 参数必要性与 BM25 边际门控（解决 `CROSSEP-KNOW Easy` 掉点）**：

   * 定义检索触发与注入条件：仅当 `(1) 查询包含环境/仓库私有实体或显式历史/偏好指代`，**或** `(2) 主模型在零记忆试探下给出低置信/不确定标记` 且 `FTS5 BM25 分数与次高分差值（margin）超过阈值` 时才注入；

   * 否则直接返回空（**Abstain**），彻底避免把无关记忆塞进简单题的上下文窗口。
