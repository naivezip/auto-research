---
type: paper
node_id: paper:park2023_generative_agents_interactive
title: "Generative Agents: Interactive Simulacra of Human Behavior"
authors: ["Joon Sung Park", "Joseph C. O'Brien", "Carrie J. Cai", "Meredith Ringel Morris", "Percy Liang", "Michael S. Bernstein"]
year: 2023
venue: "UIST 2023"
external_ids:
  arxiv: "2304.03442"
  doi: "10.1145/3586183.3606763"
  s2: "5278a8eb2ba2429d4029745caf4e661080073c81"
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# Generative Agents: Interactive Simulacra of Human Behavior

## One-line thesis
在 25 个角色的小镇模拟中，消融显示观察、规划、反思均有助于行为可信度。 [原文](https://arxiv.org/abs/2304.03442) · [中文对照](../agent-memory.zh.md)

## Problem / Gap
当互动跨越许多次观察时，只按当前提示作答很难形成连贯的日程和社会行为。

## Method
将角色经历记入自然语言 memory stream，按相关性、时近性和重要性检索。由记录产生较高层的反思，检索记录与反思供后续规划使用。

## Key Results
在 25 个模拟角色的小镇中，只向一个角色植入办派对的意图，就出现传播邀请和赴约行为。作者消融发现，观察、规划和反思各自有助于人评的行为可信度。[原文](https://arxiv.org/abs/2304.03442v2)

## Assumptions
角色身份、虚拟环境和交互规则由模拟器给定，评价关注行为是否可信。

## Limitations / Failure Modes
可信不等于准确记住某个真人。仿真两天的计算即持续数天，不能从这个规模外推部署成本。[§8.2](https://arxiv.org/html/2304.03442v2#S8.SS2.p1)

## Reusable Ingredients
保留原始事件与反思两层，分别关闭其中一层，看后续行为而不只看摘要。

## Open Questions
若用户后来纠正了某次观察，依赖这段经历的高层反思会不会继续影响行为？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G6 的架构参照：说明情景记忆和抽象反思的分工，不作为真实个人助手效益的证据。

