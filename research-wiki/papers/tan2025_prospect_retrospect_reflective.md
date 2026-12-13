---
type: paper
node_id: paper:tan2025_prospect_retrospect_reflective
title: "In Prospect and Retrospect: Reflective Memory Management for Long-term Personalized Dialogue Agents"
authors: ["Zhen Tan", "Jun Yan", "I-Hung Hsu", "Rujun Han", "Zifeng Wang", "Long T. Le", "Yiwen Song", "Yanfei Chen", "Hamid Palangi", "George Lee", "Anand Iyer", "Tianlong Chen", "Huan Liu", "Chen-Yu Lee", "Tomas Pfister"]
year: 2025
venue: "ACL 2025"
external_ids:
  arxiv: "2503.08026"
  doi: "10.18653/v1/2025.acl-long.413"
  s2: null
tags: ["personal-agent-memory", "write", "retrieval", "reasoning"]
added: 2026-11-24T08:03:46Z
---

# In Prospect and Retrospect: Reflective Memory Management for Long-term Personalized Dialogue Agents

## One-line thesis
RMM 同时学习如何按多种粒度写记忆，以及如何利用回答引用的证据调整检索。

## Problem / Gap
固定粒度可能拆散一个完整事件；固定检索排序也不会从先前答题时真正用上的证据中学习。

## Method
Prospective Reflection 在话语、轮次和会话三个粒度总结；Retrospective Reflection 根据模型作答时引用的证据，以在线强化学习调整重排。

## Key Results
作者在 LongMemEval 上相对「无记忆管理」基线报告超过 10% 的 accuracy improvement；摘要没有说明是相对百分比还是百分点，不将其换算为百分点。[论文](https://arxiv.org/abs/2503.08026v2) · [ACL 定稿](https://aclanthology.org/2025.acl-long.413/)

## Assumptions
回答能提供与正确证据有相关性的引用反馈；允许为重排支付额外计算。

## Limitations / Failure Modes
反馈来自模型而非用户确认；强化学习重排成本较高，持续变化的个人信息如何高效更新仍未解决。[局限](https://arxiv.org/html/2503.08026v2#Sx1.p1)

## Reusable Ingredients
保存候选证据与生成器实际引用的证据，避免把一次成功都归功于写入或检索中的一方。

## Open Questions
当引用了相关但过期的事实时，以引用为反馈会不会强化错误排序？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G1、G6 的检索与推理耦合实例；尤其需要与同预算、固定检索的对照一起读。

## Abstract (original)

> Large Language Models (LLMs) have made significant progress in open-ended dialogue, yet their inability to retain and retrieve relevant information from long-term interactions limits their effectiveness in applications requiring sustained personalization. External memory mechanisms have been proposed to address this limitation, enabling LLMs to maintain conversational continuity. However, existing approaches struggle with two key challenges. First, rigid memory granularity fails to capture the natural semantic structure of conversations, leading to fragmented and incomplete representations. Second, fixed retrieval mechanisms cannot adapt to diverse dialogue contexts and user interaction patterns. In this work, we propose Reflective Memory Management (RMM), a novel mechanism for long-term dialogue agents, integrating forward- and backward-looking reflections: (1) Prospective Reflection, which dynamically summarizes interactions across granularities-utterances, turns, and sessions-into a personalized memory bank for effective future retrieval, and (2) Retrospective Reflection, which iteratively refines the retrieval in an online reinforcement learning (RL) manner based on LLMs' cited evidence. Experiments show that RMM demonstrates consistent improvement across various metrics and benchmarks. For example, RMM shows more than 10% accuracy improvement over the baseline without memory management on the LongMemEval dataset.

