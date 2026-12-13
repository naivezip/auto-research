---
type: paper
node_id: paper:jiang2026_personamemv3_toward_omniplatform
title: "PersonaMem-v3: Toward Omni-Platform Personal Intelligence for Holistic User Understanding, Recommendation, and Agentic Tasks"
authors: ["Bowen Jiang", "Yuan Yuan", "Zhuoqun Hao", "Yuchen Liu", "Maohao Shen", "Sihao Chen", "Gregory Wornell", "Chris Callison-Burch", "Lyle Ungar", "Dan Roth", "Iordanis Fostiropoulos", "Qi Guo", "Xiangjun Fan", "Camillo J. Taylor", "Hanchao Yu"]
year: 2026
venue: "arXiv preprint"
external_ids:
  arxiv: "2608.21381"
  doi: null
  s2: null
tags: ["personal-agent-memory", "cross-platform", "benchmark", "profile"]
added: 2026-11-24T08:03:46Z
---

# PersonaMem-v3: Toward Omni-Platform Personal Intelligence for Holistic User Understanding, Recommendation, and Agentic Tasks

## One-line thesis
PersonaMem-v3 将跨平台理解、推荐、主动行动与适时克制放进同一个有时间顺序的用户世界。

## Problem / Gap
一款应用的对话历史看不到用户在其他平台的行为，也测不到是否把一处的偏好不当带入另一处。

## Method
以逾百万条匿名真实互动历史为种子构造带时间索引的用户数字世界，涵盖社交媒体、聊天、日历及 AI 陪伴。测推荐重排、用户指引、主动行动与不应个性化等情况。

## Key Results
在所引 v2 稿的对照中，长上下文模式每题读取约 410k token，文本记忆与 Mem0 通常约 3k–5k；压缩方式可能漏掉原内容检索和精排所需细节。[结果与开销](https://arxiv.org/html/2608.21381v2#S4.SS2.p2)

## Assumptions
用户跨场景记录可在构造的数字世界里对齐，且题目能定义当时合适的建议或不应使用的信息。

## Limitations / Failure Modes
真实的是匿名互动种子，不是一次真实跨平台助手部署；出于隐私要求，原始多模态内容以文本标注和结构化信息代替。[局限](https://arxiv.org/html/2608.21381v2#S7.p1)

## Reusable Ingredients
在同一历史中同时放入需要跨平台证据和不宜跨平台复用的情形，另报推理成本。

## Open Questions
基准认可的跨平台推断，真实用户是否愿意让助手做出或据以行动？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G5、G7 的进展；v1/v2/v3 是不同论文和任务，后继工作扩展了测量对象，并未使旧基准失效。

## Abstract (original)

> Personal intelligence is becoming a central frontier for user-facing AI agents. To be helpful in everyday life, agents must understand users across the digital contexts where their preferences, intents, habits, social relationships, and needs unfold over time. Today's systems can personalize within individual apps or tasks, but personal intelligence as a whole remains under-measured: how agents build cross-context user understanding, support steerable recommendation systems, act proactively across platforms, and avoid over-personalization. We introduce PersonaMem-v3, a real-world-grounded benchmark and evaluation harness for omni-platform personal intelligence. PersonaMem-v3 is seeded from more than one million anonymized real-world engagement histories, most of which are implicit signals, and uses them to construct time-indexed user digital worlds across social media, chatbot, calendar, and AI-companion with preference evolvement over time. The benchmark brings personalization, LLM-powered recommendation, proactiveness, agentic tool use, and geo-temporal reasoning into one framework, anchored in psychology, social-linguistics, and user-behavior theories. It evaluates whether AI agents can infer holistic user understanding from cross-platform evidence, personalize responses, rerank recommendations on social media, follow user steering through natural language, and hold back when personalization would be inappropriate, repetitive, outdated, or unnecessary. PersonaMem-v3 points toward LLM-powered personal intelligent agents that work with existing scalable recommendation infrastructure while making personalization more interactive, agentic, and aligned with how real users experience their digital lives.

