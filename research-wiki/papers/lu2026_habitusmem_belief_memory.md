---
type: paper
node_id: paper:lu2026_habitusmem_belief_memory
title: "HabitusMem: Belief Memory over Evolving User Preferences for LLM Agents"
authors: ["Yifan Lu", "Gaoyang Guo", "Wen Chen", "Ziyun Zou", "Jian Wu", "Han Zhu", "Imran Razzak"]
year: 2026
venue: "arXiv preprint"
external_ids:
  arxiv: "2611.25855"
  doi: null
  s2: null
tags: ["personal-agent-memory", "updates", "scope", "write"]
added: 2026-11-24T08:03:46Z
---

# HabitusMem: Belief Memory over Evolving User Preferences for LLM Agents

## One-line thesis
HabitusMem 把偏好存成带证据、适用范围和状态的可修订判断，而不是无时效的事实。

## Problem / Gap
历史写过某种喜好，并没有说明它如今是否仍成立、在哪个场景适用，或是否已被当前请求覆盖。

## Method
训练写入器，结合历史片段与当前请求形成和此次决策相关的文本信念；每项附证据、范围和状态，再供冻结的下游代理回答或执行。

## Key Results
跨两个代理家族，作者报告其在 PersonaMem-v2 的受测紧凑记忆、VitaBench 2.0 的非特权比较中领先相应基线。控制分析将问答收益主要归因于对当前请求的条件化，辅助训练改善了工具使用。[原文](https://arxiv.org/abs/2611.25855v1)

## Assumptions
有限输入预算内含足以判断偏好状态的证据；写入器有训练数据而下游代理固定。

## Limitations / Failure Modes
长历史的相关证据可能未进入写入器；已撤回偏好和精细执行约束仍会被误用。未验证长期真实邮件、推荐或排程。[局限](https://arxiv.org/html/2611.25855v1#S5.SS0.SSS0.Px1.p1)

## Reusable Ingredients
记录证据、范围、状态，并区分「原始历史已写错」和「历史无误、但在这次请求上套错」。

## Open Questions
证据不足或来源之间存在矛盾时，系统能否承认不确定，而不把局部猜测固化成画像？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
截至检索日的 2026 年 11 月预印本；与 G1、G4 直接相关，但不是冲突消解已经解决的证据。

## Abstract (original)

> Personalized LLM agents must act on a user's current preferences, which change across interactions and are rarely stated in full. Existing memory systems store and retrieve content from the interaction history and leave the agent to work out which preferences still hold and where they apply. Such content does not indicate whether a preference is still current or where it applies, so agents often act on outdated or misapplied preferences. We instead treat memory as the assistant's belief about the user. Following Bourdieu's account of habitus as durable but revisable dispositions, we model the user as a latent preference state that every interaction, including the current request, both reveals and updates. The belief summarizes what the history supports about this state, and memory consists of the individual beliefs that bear on the agent's current decision, each with its evidence, scope, and status. We implement this view in HabitusMem, a trained writer that states these beliefs as text records for a frozen agent. Across two agent families, HabitusMem achieves the best results among memory systems on both PersonaMem-v2 and VitaBench 2.0. Controlled analyses show that learned request conditioning drives the answering gain, while auxiliary training tasks improve tool use.

