---
type: paper
node_id: paper:jayaram2026_how_much_should
title: "How Much Should an Agent Remember? Deployment Lessons from Self-Distilled Memory for LLM Agents"
authors: ["K. R. Jayaram", "Vatche Isahagian", "Aswath Vaithinathan Aravindan", "Vinod Muthusamy", "Punleuk Oum", "Gaodan Fang", "Michal Ulewicz", "Gegi Thomas", "Evelyn Duesterwald"]
year: 2026
venue: "arXiv 预印本；作者自报 IAAI 2027 口头录用"
external_ids:
  arxiv: "2611.26361"
  doi: null
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# How Much Should an Agent Remember? Deployment Lessons from Self-Distilled Memory for LLM Agents

## One-line thesis
AppWorld 上，gpt-oss-120b：无指南 **39.9%**，全部 199 条 **51.2%**，精选约 29 条 **55.4%**（子集为两次运行均值）；DeepSeek-V3.2 用全套 191 条时任务完成率提升 **9.5 个百分点**。

## Problem / Gap
以往执行的经验能避免重复犯错，但给后续模型读所有经验也可能干扰行动。

## Method
从每条执行轨迹提取 1–3 条教训，合并为记录支持条数的指南。对同一模型比较不提供指南、全量提供和提供选定子集。

## Key Results
AppWorld 的 gpt-oss-120b 任务完成率为 39.9%（无）、51.2%（199 条全量）、55.4%（约 29 条，两个运行的均值）；DeepSeek-V3.2 用其全部 191 条则提升 9.5 个百分点。[摘要](https://arxiv.org/abs/2611.26361v1)

## Assumptions
任务有重复的程序性错误，能离线获得执行轨迹；模型之间可需要不同的指南集合。

## Limitations / Failure Modes
主要对照来自 AppWorld；支持数高的指南也可能有害，合并过程还曾丢失来源。不是「越少越好」的跨模型定律。

## Reusable Ingredients
标明模型、指南数、支持来源和运行次数；区分任务完成率与更严格的场景完成率。

## Open Questions
对某一模型有用的操作经验，怎样在使用前确认它仍适用于这个人和当前任务？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G6、G7 的程序性对照；不把通用经验子集的效果外推为用户画像应保留的最佳条数。

