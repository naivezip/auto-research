---
type: paper
node_id: paper:wang2026_what_remember_what
title: "What to Remember, What to Reveal: Privacy-Aware Memory for Conversational Agents"
authors: ["Wenjie Wang", "Wenhe Si", "Xinyue Xu", "Yue Xu"]
year: 2026
venue: "arXiv preprint"
external_ids:
  arxiv: "2608.16551"
  doi: null
  s2: null
tags: ["personal-agent-memory", "privacy", "user-control", "retrieval"]
added: 2026-11-24T08:03:46Z
---

# What to Remember, What to Reveal: Privacy-Aware Memory for Conversational Agents

## One-line thesis
SP-Mem 分开存脱敏内容与精确私密值，让「能帮忙」和「披露原值」成为不同决策。

## Problem / Gap
不加区分地存取私密值会过度暴露；反过来彻底抹去敏感字段，又会让某些获准任务无法完成。

## Method
从输入分离敏感内容，将脱敏后的记忆与精确值存入不同结构；仅在任务确有需要且用户授权时取回原值。另设联合衡量回复质量、隐私行为与推理开销的基准。

## Key Results
在论文测试的多个模型上，SP-Mem 保持或改善个性化，同时减少不必要的精确值暴露。它比较的是响应中的披露行为，不是系统不再持有原值。[论文](https://arxiv.org/abs/2608.16551v1)

## Assumptions
可以识别敏感实体，将任务必要性与授权状态分开判定，并隔离存储精确值。

## Limitations / Failure Modes
画像、请求和对话为合成数据；即使不泄露精确值，也不能排除通过描述、跨轮推断或再识别泄露敏感属性。[附录](https://arxiv.org/html/2608.16551v1#A1.p2)

## Reusable Ingredients
把「需要／不需要原值」与「同意／不同意」交叉标注，并同时统计有用性和不必要披露。

## Open Questions
授权撤回后，即使不再输出原值，先前派生的画像是否仍可能影响与原用途无关的决定？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G3、G5 的授权对照；与 Bemula 对读可区分限制披露、停止使用和删除本身。

## Abstract (original)

> Long-term memory enables personalized conversational agents to retain user information across sessions. However, existing memory architectures primarily optimize for utility while neglecting the risks of unnecessarily storing and reusing private attributes such as personally identifiable information (PII). Addressing privacy risks in personalized memory is challenging because simply removing sensitive values can undermine system utility. Therefore, privacy protection for memory agents should govern the full life cycle of sensitive values rather than only sanitizing individual records. To address this gap, we introduce Sanitized Privacy-Mapped Memory (SP-Mem), a privacy-aware memory architecture that decouples memory utility from exact private-value exposure. SP-Mem provides a full life-cycle privacy design that identifies and separates sensitive information from raw user inputs, stores sanitized content and exact private values in isolated structures, and selectively retrieves private values based on task requirements and user consent. We further introduce a privacy-aware memory benchmark that jointly evaluates response quality, privacy behavior, and inference cost. Extensive experiments across multiple LLM-based agents show that SP-Mem achieves stronger personalization while reducing unnecessary privacy exposure. Code and data are available at https://github.com/Jensassss/SP-Mem.

