---
type: paper
node_id: paper:packer2023_memgpt_towards_llms
title: "MemGPT: Towards LLMs as Operating Systems"
authors: ["Charles Packer", "Sarah Wooders", "Kevin Lin", "Vivian Fang", "Shishir G. Patil", "Ion Stoica", "Joseph E. Gonzalez"]
year: 2023
venue: "arXiv 预印本"
external_ids:
  arxiv: "2310.08560"
  doi: null
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# MemGPT: Towards LLMs as Operating Systems

## One-line thesis
在跨会话聊天、超窗口文档分析两种任务上演示。 [原文](https://arxiv.org/abs/2310.08560) · [中文对照](../agent-memory.zh.md)

## Problem / Gap
交互历史长于底层模型窗口后，系统仍需要按需访问旧事实。

## Method
借鉴操作系统的分层存储，把当前上下文与外部存储分开，在两者之间换入换出相关内容，并以中断管理控制流。扩展的是系统可访问的信息，不是模型单次可见窗口。

## Key Results
论文分别在超窗口文档分析和多会话聊天演示按需访问及保持连贯性；两个任务并不检验用户改变主意后的实际行动。[原文](https://arxiv.org/abs/2310.08560v2)

## Assumptions
历史能外存，代理能决定何时读取、写入或将记录移出当前窗口。

## Limitations / Failure Modes
可访问不保证取对，也不保证读到后正确使用；实验不是画像、授权或数据删除测试。

## Reusable Ingredients
显式记录当前能看见什么、还能从哪里读、代理为调入记录付出几次调用。

## Open Questions
同一 token 和工具调用预算下，主动调度与直接读历史分别在哪类问题上占优？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
为 G2、G6 定义清楚存储层和窗口层，避免把上下文驱逐当作持久删除。

