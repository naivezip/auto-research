---
type: paper
node_id: paper:chen2026_compactbench_benchmark_workingcontext
title: "CompAct-Bench: A Benchmark for Working-Context Compaction in Long-Horizon Agent Tasks"
authors: ["Jiayi Chen", "Lizhe Chen", "Yujia Chen", "Shihan Dou", "Ming Zhang", "Chendi Ge", "Shiguang Ni", "Tao Gui", "Qi Zhang", "Xuanjing Huang", "Maxm Pan"]
year: 2026
venue: "arXiv 预印本"
external_ids:
  arxiv: "2611.25673"
  doi: null
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# CompAct-Bench: A Benchmark for Working-Context Compaction in Long-Horizon Agent Tasks

## One-line thesis
200 个实例，以保留 **10% 原历史字符数**为目标；最佳受测压缩器总体续做准确率 **68.5%**，每份压缩上下文独立续跑三次。

## Problem / Gap
文字顺畅、保留主要名词的摘要，仍可能把「待确认」变成「已确认」，进而破坏续做。

## Method
在成功的搜索、编程和工作区轨迹中设压缩点，控制已用历史的字符保留比例，再让同一执行器继续原任务。按后续任务结果而非摘要相似度计分。

## Key Results
200 个压缩实例、目标保留 10% 历史字符时，最佳受测压缩器续做准确率为 68.5%，每份压缩上下文独立续跑三次。[表 2](https://arxiv.org/html/2611.25673v1#S3.T2) · [本地 PDF](../../papers/2611.25673.pdf)

## Assumptions
原轨迹可成功，压缩点后保持执行器及任务不变；预算按字符而不是 token 设定。

## Limitations / Failure Modes
样本来自原本成功的轨迹，且工作区含内部任务；只测单任务工作状态，不是多会话用户画像的效果。

## Reusable Ingredients
同一轨迹、固定执行器、多次续跑；区分丢失事实、丢失未决分支和改变事实确定性的错误。

## Open Questions
压缩遗漏的未决状态若跨一次会话交接，错误是否更难被用户发现和纠正？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G2 的严格对照；其 10% 字符预算不可与用户画像的 token 压缩倍数混用。

