---
type: paper
node_id: paper:yu2026_agentic_memory_learning
title: "Agentic Memory: Learning Unified Long-Term and Short-Term Memory Management for Large Language Model Agents"
authors: ["Yi Yu", "Liuyi Yao", "Yuexiang Xie", "Qingquan Tan", "Jiaqi Feng", "Yaliang Li", "Libing Wu"]
year: 2026
venue: "ACL 2026"
external_ids:
  arxiv: "2601.01885"
  doi: "10.18653/v1/2026.acl-long.981"
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# Agentic Memory: Learning Unified Long-Term and Short-Term Memory Management for Large Language Model Agents

## One-line thesis
在五个长程基准、多个基础模型上，作者报告任务表现优于所选记忆增强基线。 [原文](https://arxiv.org/abs/2601.01885) · [中文对照](../agent-memory.zh.md)

## Problem / Gap
用彼此独立的启发式控制长、短期记忆，难以决定何时值得存、取、压缩或丢弃。

## Method
AgeMem 将这些操作统一为策略可调用的工具，采用三阶段强化学习与 step-wise GRPO 处理操作造成的稀疏、不连续奖励。

## Key Results
五个长程基准、多个基础模型上，作者报告优于其比较的记忆增强基线，并更有效地使用上下文；结果针对受训练的策略和指定工具集合。[实验](https://arxiv.org/html/2601.01885v3#S4.SS2.p1) · [ACL 定稿](https://aclanthology.org/2026.acl-long.981/)

## Assumptions
训练阶段有能反映任务结果的奖励，且代理在运行时可使用相应记忆工具。

## Limitations / Failure Modes
工具种类固定；受控长程基准不验证多年真实用户交互，也没有把用户授权当成 reward 的必然组成部分。[局限](https://arxiv.org/html/2601.01885v3#Sx2.p1)

## Reusable Ingredients
以相同工具接口比较手工控制和训练策略，把收益与额外训练成本分别记录。

## Open Questions
策略受任务奖励鼓励保留信息时，如何同时满足随时生效的用户撤回要求？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G2、G6 的可学习管理对照，说明「谁决定写入」可以独立于「如何表示用户」来研究。

