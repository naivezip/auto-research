---
type: paper
node_id: paper:belikova2026_managing_procedural_memory
title: "Managing Procedural Memory in LLM Agents: Control, Adaptation, and Evaluation"
authors: ["Julia Belikova", "Rauf Parchiev", "Evgeny Egorov", "Grigorii Davydenko", "Gleb Gusev", "Andrey Savchenko", "Maksim Makarenko"]
year: 2026
venue: "arXiv 预印本"
external_ids:
  arxiv: "2606.23127"
  doi: null
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# Managing Procedural Memory in LLM Agents: Control, Adaptation, and Evaluation

## One-line thesis
一轮技能改进使综合表现增加 **3.7–6.7 个点**；从多模型轨迹提炼的技能在跨模型测试中准确率 **73.1%**。

## Problem / Gap
为一种工作流程提炼的技能可能只是记住了本岗位的步骤，而不是可迁移的经验。

## Method
AFTER 在 382 项企业任务、6 类角色和 22 项程序性技能上，区分本地改进、跨任务、跨角色和跨基础模型复用。

## Key Results
一轮技能迭代使综合表现提高 3.7–6.7 个点；从多模型轨迹生成的技能在跨模型测试中达到 73.1% 准确率。这不是在所有岗位上提高 73.1%。[摘要](https://arxiv.org/abs/2606.23127v1)

## Assumptions
存在重复的岗位任务、可验证的完成判据，以及能够提炼技能的执行轨迹。

## Limitations / Failure Modes
任务主要来自科技行业；有些技能高度依赖岗位流程，自动检查不会告诉我们目标是否符合某位用户的偏好。[讨论](https://arxiv.org/html/2606.23127v1#S5.p1)

## Reusable Ingredients
固定轨迹预算，分别报告同任务改进和离开原任务、岗位或模型后的效果。

## Open Questions
哪些步骤可跨用户复用，哪些其实是特定个人、角色或机构的局部规则？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G6、G7 的程序性对照；帮助区分可复用技能、用户指定做法和个人事实。

