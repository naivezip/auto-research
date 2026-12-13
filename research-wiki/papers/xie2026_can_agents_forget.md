---
type: paper
node_id: paper:xie2026_can_agents_forget
title: "Can Agents Forget When Asked? A Benchmark for Memory Unlearning in LLM Agents"
authors: ["Bofan Xie", "Chaokun Wang", "Guanchen Ge", "Songyao Wang", "Fang Niu", "Hang Zhang", "Wei Wang"]
year: 2026
venue: "arXiv 预印本"
external_ids:
  arxiv: "2610.18052"
  doi: null
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# Can Agents Forget When Asked? A Benchmark for Memory Unlearning in LLM Agents

## One-line thesis
**135 个删除请求**，配套 **1,742 道测试题**；没有一种受测配置端到端通过超过 **1.5% 的请求**。 [原文](https://arxiv.org/abs/2610.18052) · [中文对照](../agent-memory.zh.md)

## Problem / Gap
如果系统原本就没记住目标，删除请求后的答不出不能算成功；若删掉一切，也不能算定向遗忘。

## Method
Bemula 对同一多会话交互设置有／无删除请求的配对版本。测试原本存储、目标移除、无关记忆保留、相似事实再学习，以及信息是否仍可被提取。

## Key Results
50 个多会话实例、135 个删除请求、1,742 道题。在论文所测系统和模型中，完整通过的请求比例最高 1.5%，多数配置为零。分母是请求而非单题。[摘要](https://arxiv.org/abs/2610.18052v1) · [结果](https://arxiv.org/html/2610.18052v1#S4.SS2.p1)

## Assumptions
无请求对照能确认目标原本可被读出，配对题可检验请求改变了哪些可观察行为。

## Limitations / Failure Modes
常见失败是仍能问回目标或误删无关事实。行为测试不涵盖工具缓存、日志或外部备份的物理状态，也不能证明彻底擦除。

## Reusable Ingredients
不用单次拒答判断删除；同时保留无请求对照、近邻无关事实和按整项请求计的通过率。

## Open Questions
撤销一项用途但保留另一项用途时，怎样证明派生记忆的使用边界也更新了？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G3 的核心基准；与 MemoryAgentBench 的改用新事实、SP-Mem 的控制精确值披露分别回答不同问题。

