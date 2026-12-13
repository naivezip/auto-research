---
type: paper
node_id: paper:wu2026_longmemevalv2_evaluating_longterm
title: "LongMemEval-V2: Evaluating Long-Term Agent Memory Toward Experienced Colleagues"
authors: ["Di Wu", "Zixiang Ji", "Asmi Kawatkar", "Bryan Kwan", "Jia-Chen Gu", "Nanyun Peng", "Kai-Wei Chang"]
year: 2026
venue: "arXiv 版本；SCALE@ICML 2026 工作坊有对应版本"
external_ids:
  arxiv: "2605.12493"
  doi: null
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# LongMemEval-V2: Evaluating Long-Term Agent Memory Toward Experienced Colleagues

## One-line thesis
arXiv 版平均准确率：AgentRunbook-C **72.5%**，现成编码智能体 **69.3%**，普通 RAG 基线中最佳者 **48.5%**。 [原文](https://arxiv.org/abs/2605.12493) · [中文对照](../agent-memory.zh.md)

## Problem / Gap
聊天史侧重用户事实，难以测试能否从先前的网页操作中总结环境状态、流程和陷阱。

## Method
围绕网页交互轨迹构造 451 道问题、五类环境知识；记忆组件取证据供下游回答。AgentRunbook-C 使用按文件组织的记录与 agentic retrieval。

## Key Results
arXiv 版平均问答准确率：AgentRunbook-C 72.5%，现成编码智能体 69.3%，所比 RAG 中最佳者 48.5%；较高准确率伴随较高延迟。[结果](https://arxiv.org/html/2605.12493v1#S5.SS1.p2) · [工作坊记录](https://openreview.net/forum?id=WUU5KTwCq5)

## Assumptions
所需环境经验已存在于历史操作轨迹中，回答问题可间接衡量经验是否可检索、可利用。

## Limitations / Failure Modes
终点仍是问答，不是成功执行网页操作，更不是遵循真实用户偏好；不能与 LongMemEval 初版直接对比分数。

## Reusable Ingredients
把原始状态、事件和归纳的策略笔记分开，按题型分析取哪一层有用。

## Open Questions
知道旧界面的流程之后，能否在同样条件下成功操作，或在界面已变化时及时停止复用？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G1、G6 的环境经验对照；不要将代理式检索的准确率写成实际任务完成率。

