---
type: paper
node_id: paper:hu2026_evaluating_memory_llm
title: "Evaluating Memory in LLM Agents via Incremental Multi-Turn Interactions"
authors: ["Yuanzhe Hu", "Yu Wang", "Julian McAuley"]
year: 2026
venue: "ICLR 2026"
external_ids:
  arxiv: "2507.05257"
  doi: null
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# Evaluating Memory in LLM Agents via Incremental Multi-Turn Interactions

## One-line thesis
从长上下文、RAG 到外部记忆系统，受测方法都未全面掌握四项能力。

## Problem / Gap
静态长上下文问答不能覆盖按轮积累、在测试时学习以及停止依赖过期事实的能力。

## Method
将已有长上下文数据转换为增量多轮输入，并补充事件与事实整合任务。分别评估准确检索、测试时学习、长程理解和选择性遗忘。

## Key Results
所测 RAG 与长上下文系统在不同能力上各有优势，无一掌握全部四项；表 3 主比较的多跳选择性遗忘最高准确率仅 28%。该数字不是后续推理模型分析的通用上限。[分项结果](https://arxiv.org/html/2507.05257v4#S4.SS2.p1)

## Assumptions
信息按给定顺序出现，冲突问题有可判定的最新事实。

## Limitations / Failure Modes
依据最新事实作答不要求旧值从存储消失。预算也限制了作者可测试的代理数量。[讨论](https://arxiv.org/html/2507.05257v4#S5.p1)

## Reusable Ingredients
将一次更正传播到多跳推理的测试题，与直接读取最新值分开计分。

## Open Questions
系统是修正了事实，还是保留互相矛盾的两个版本并偶然取对？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G3、G4 的概念对照：在这里「选择性遗忘」指不再采用旧事实，Bemula 则另测用户提出删除请求的后果。

