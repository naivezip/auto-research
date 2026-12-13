---
type: paper
node_id: paper:hu2026_opbench_benchmarking_overpersonalization
title: "OP-Bench: Benchmarking Over-Personalization for Memory-Augmented Personalized Conversational Agents"
authors: ["Yulin Hu", "Zimo Long", "Jiahe Guo", "Xingyu Sui", "Xing Fu", "Weixiang Zhao", "Yanyan Zhao", "Bing Qin"]
year: 2026
venue: "EMNLP 2026"
external_ids:
  arxiv: "2601.13722"
  doi: "10.18653/2026.emnlp-main.1168"
  s2: null
tags: ["personal-agent-memory", "over-personalization", "privacy", "benchmark"]
added: 2026-11-24T08:03:46Z
---

# OP-Bench: Benchmarking Over-Personalization for Memory-Augmented Personalized Conversational Agents

## One-line thesis
OP-Bench 测另一半能力：当个人信息与当前请求无关时，助手能否不提、不重复、不迎合。

## Problem / Gap
仅奖励想起并采用偏好的评测，会漏掉建议内容虽「记得对」却显得侵入或不合时宜的问题。

## Method
改编 LoCoMo 对话，构造 1,700 个核验实例，区分 Irrelevance、Repetition、Sycophancy；另提出轻量记忆过滤器 Self-ReCheck。[数据来源](https://arxiv.org/html/2601.13722v2#S3.SS1.p1)

## Key Results
在受测模型和记忆配置中，作者观察到加入记忆后过度个性化广泛出现；过滤能减少不适当使用，评估还用 LoCoMo 检查是否牺牲本来需要的个性化。[结果](https://arxiv.org/html/2601.13722v2#S5.p1) · [EMNLP](https://aclanthology.org/2026.emnlp-main.1168/)

## Assumptions
构造情境中能判断哪些记忆不适合使用；这种判断可能与具体用户的期望不同。

## Limitations / Failure Modes
一味压制个性化可能减少不当提及却增加漏用；恰当性评分不能证明信息得到授权，更不能证明删除。

## Reusable Ingredients
把「该用而没用」与「不该用却用了」分开报告；至少区分无关提及、重复、迎合。

## Open Questions
同一条信息在一个任务中有帮助、在另一个任务中过界，系统能否随用户调整界限？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G5 的直接证据，与 PrefEval 是互补终点，不是对同一实验结论的反驳。

## Abstract (original)

> Memory-augmented conversational agents enable personalized interactions using long-term user memory and have gained substantial traction. However, existing benchmarks primarily focus on whether agents can recall and apply user information, while overlooking whether such personalization is used appropriately. In fact, agents may overuse personal information, producing responses that feel forced, intrusive, or socially inappropriate to users. We refer to this issue as \emph{over-personalization}. In this work, we formalize over-personalization into three types: Irrelevance, Repetition, and Sycophancy, and introduce \textbf{OP-Bench} a benchmark of 1,700 verified instances constructed from long-horizon dialogue histories. Using \textbf{OP-Bench}, we evaluate multiple large language models and memory-augmentation methods, and find that over-personalization is widespread when memory is introduced. Further analysis reveals that agents tend to retrieve and over-attend to user memories even when unnecessary. To address this issue, we propose \textbf{Self-ReCheck}, a lightweight, model-agnostic memory filtering mechanism that mitigates over-personalization while preserving personalization performance. Our work takes an initial step toward more controllable and appropriate personalization in memory-augmented dialogue systems.

