---
type: paper
node_id: paper:wu2025_longmemeval_benchmarking_chat
title: "LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory"
authors: ["Di Wu", "Hongwei Wang", "Wenhao Yu", "Yuwei Zhang", "Kai-Wei Chang", "Dong Yu"]
year: 2025
venue: "ICLR 2025"
external_ids:
  arxiv: "2410.10813"
  doi: null
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory

## One-line thesis
分析索引、检索、阅读三个环节；拆分会话、给索引补充事实、按时间约束检索改善了作者设置中的召回和问答。 [原文](https://arxiv.org/abs/2410.10813) · [中文对照](../agent-memory.zh.md)

## Problem / Gap
准确回忆一句话，不能代表能比较跨会话证据、采用当前事实，或在证据不足时拒答。

## Method
把 500 个人工编写的问题嵌入可扩展多会话聊天史。分别测试信息提取、跨会话推理、时间推理、知识更新与 abstention，并分解索引、检索、阅读三个环节。

## Key Results
在作者的设置中，分解会话、扩展索引键中的事实以及带时间约束的查询，改善了召回与最终问答。[ICLR 2025](https://iclr.cc/virtual/2025/poster/28290) · [结果归纳](https://arxiv.org/html/2410.10813v2#S6.p1)

## Assumptions
可嵌入有时间顺序的证据会话，并知道回答问题所需的依据；无足够证据时拒答是正确行为。

## Limitations / Failure Modes
终点是回答；答出最新地址不能证明代理真的会把物品送到新地址，也不表示旧地址被删除。

## Reusable Ingredients
把「没找回」「读到旧版」「见到正确证据却答错」「本应拒答」做成不同错误类别。

## Open Questions
同一条更新何时只改变回答，何时能稳定改变后续操作？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G1、G4 的基础评测，适合与行动环境和动态画像配对解读，而不是替代它们。

