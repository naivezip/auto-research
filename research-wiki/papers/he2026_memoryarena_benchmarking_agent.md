---
type: paper
node_id: paper:he2026_memoryarena_benchmarking_agent
title: "MemoryArena: Benchmarking Agent Memory in Interdependent Multi-Session Agentic Tasks"
authors: ["Zexue He", "Yu Wang", "Churan Zhi", "Yuanzhe Hu", "Tzu-Ping Chen", "Lang Yin", "Ze Chen", "Tong Arthur Wu", "Siru Ouyang", "Zihan Wang", "Jiaxin Pei", "Julian McAuley", "Yejin Choi", "Alex Pentland"]
year: 2026
venue: "ICML 2026"
external_ids:
  arxiv: "2602.16313"
  doi: null
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# MemoryArena: Benchmarking Agent Memory in Interdependent Multi-Session Agentic Tasks

## One-line thesis
表 3 的全任务平均成功率：Text-Embedding-3-Small 检索 **0.20**，Mem0 **0.13**。

## Problem / Gap
回忆测验通常不验行动结果，单会话工具任务又不一定需要之前的反馈。

## Method
把网页导航、偏好约束规划、渐进搜索、顺序推理拆成相互依赖的会话；后续任务需要此前行动取得的反馈。分别观察任务成功和进度。

## Key Results
论文表 3 同一执行器下，Text-Embedding-3-Small 检索与 Mem0 的全任务平均成功率分别为 0.20、0.13；这是整项行动成功指标，不是 LoCoMo 的问答裁判分。[表 3](https://arxiv.org/html/2602.16313#S4.T3)

## Assumptions
任务链有可验证的后续目标，早期环境反馈对后续会话有实际用途。

## Limitations / Failure Modes
四类构造环境与指定执行器不能代表任意真实个人助手；任务失败也可能是执行器没用好已取回的事实。

## Reusable Ingredients
保留简单向量检索作为行动基线，用环境验收区分「知道答案」与「真的执行正确」。

## Open Questions
一次行动失败可否追溯到具体的写入、检索、时效判断或执行环节？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G1 的行动端证据；其中偏好规划子任务相关，但全任务平均值不能解释为个人偏好子集成绩。

