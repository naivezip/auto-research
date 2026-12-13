---
type: paper
node_id: paper:chhikara2025_mem0_building_productionready
title: "Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory"
authors: ["Prateek Chhikara", "Dev Khant", "Saket Aryan", "Taranjeet Singh", "Deshraj Yadav"]
year: 2025
venue: "ECAI 2025"
external_ids:
  arxiv: "2504.19413"
  doi: "10.3233/faia251160"
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory

## One-line thesis
LoCoMo 上，基础版 **66.88%、1.44 秒**；图版 **68.44%、2.59 秒**（整体裁判分、总响应 P95）。

## Problem / Gap
把整段对话放入每次提示成本高，而只读少数消息可能丢失与当前问题有关的个人事实。

## Method
Mem0 从新对话抽取关键事实，与既有候选记忆比较，再更新存储并按需检索。图变体另表示实体和关系。

## Key Results
LoCoMo 同表：基础版、图版、全历史的整体 LLM 裁判分分别为 66.88%、68.44%、72.90%，对应端到端 P95 为 1.440、2.590、17.117 秒。另一 OpenAI 基线是 52.90%，不是全历史。[表 2](https://arxiv.org/html/2504.19413#S4.T2)

## Assumptions
在论文的对话、检索配置和服务环境中，抽出的事实足以回答许多问题；总体质量由指定 LLM 裁判评价。

## Limitations / Failure Modes
基础版相对全历史缩短尾延迟但降低裁判分；不得把相对另一条基线的质量增益和相对全历史的速度增益当成同一比较。

## Reusable Ingredients
在同一张表报告裁判分、完整响应 P95、上下文用量；保留不用记忆模块的全历史基线。

## Open Questions
记录经多次更正后，首次写入和持续修订的开销会如何改变这个取舍？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G4、G6 的事实写入与成本参照；MemoryArena 的后继行动指标不能与此表裁判分直接比较。

