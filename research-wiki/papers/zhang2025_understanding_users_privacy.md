---
type: paper
node_id: paper:zhang2025_understanding_users_privacy
title: "Understanding Users' Privacy Perceptions Towards LLM's RAG-based Memory"
authors: ["Shuning Zhang", "Rongjun Ma", "Ying Ma", "Shixuan Li", "Yiqun Xu", "Xin Yi", "Hewu Li"]
year: 2025
venue: "HAIPS 2025 (workshop)"
external_ids:
  arxiv: "2508.07664"
  doi: "10.1145/3733816.3760750"
  s2: "5eb9ba4290170ee18759b6747a879f764cb96b4f"
tags: ["personal-agent-memory", "privacy", "user-control", "HCI"]
added: 2026-11-24T08:03:46Z
---

# Understanding Users' Privacy Perceptions Towards LLM's RAG-based Memory

## One-line thesis
对 18 名用户的访谈发现，他们不仅想删记忆，也想知道系统推断了什么、何时在用。

## Problem / Gap
系统知道自己何时写入、检索，不意味着用户理解同一流程，或能纠正其中错误的个人推断。

## Method
以半结构化访谈了解 RAG 记忆使用者的心智模型、实践、隐私顾虑和控制预期，采用主题分析。研究对象是人的理解，而非模型得分。

## Key Results
受访者对记忆运作的理解多样且不完整；既认可效率与个性化，也希望能查看、编辑、删除、分类，并看清系统如何使用推断信息。[论文](https://arxiv.org/abs/2508.07664v1) · [HAIPS 工作坊](https://doi.org/10.1145/3733816.3760750)

## Assumptions
以个人叙述识别需求和概念差异，不将频次视为具有代表性的总体估计。

## Limitations / Failure Modes
样本是 18 位中国用户，偏年轻、高教育程度、学生及以 ChatGPT 为主的产品经验。不能推出所有用户的默认授权策略。[样本局限](https://arxiv.org/html/2508.07664v1#S5.SS4.p1)

## Reusable Ingredients
把用户明确提交和系统推断的信息分开询问；对记忆生成、管理、使用与修订分别检查控制能力。

## Open Questions
允许用户修改一条画像后，其后续行动和派生摘要是否随之改变，用户能否察觉？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
为 G3、G5、G7 提供真实用户侧证据，补足仅以合成问答或模型裁判评估隐私的盲点。

## Abstract (original)

> Large Language Models (LLMs) are increasingly integrating memory functionalities to provide personalized and context-aware interactions. However, user understanding, practices and expectations regarding these memory systems are not yet well understood. This paper presents a thematic analysis of semi-structured interviews with 18 users to explore their mental models of LLM's Retrieval Augmented Generation (RAG)-based memory, current usage practices, perceived benefits and drawbacks, privacy concerns and expectations for future memory systems. Our findings reveal diverse and often incomplete mental models of how memory operates. While users appreciate the potential for enhanced personalization and efficiency, significant concerns exist regarding privacy, control and the accuracy of remembered information. Users express a desire for granular control over memory generation, management, usage and updating, including clear mechanisms for reviewing, editing, deleting and categorizing memories, as well as transparent insight into how memories and inferred information are used. We discuss design implications for creating more user-centric, transparent, and trustworthy LLM memory systems.

