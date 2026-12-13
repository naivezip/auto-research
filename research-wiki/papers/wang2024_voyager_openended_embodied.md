---
type: paper
node_id: paper:wang2024_voyager_openended_embodied
title: "Voyager: An Open-Ended Embodied Agent with Large Language Models"
authors: ["Guanzhi Wang", "Yuqi Xie", "Yunfan Jiang", "Ajay Mandlekar", "Chaowei Xiao", "Yuke Zhu", "Linxi Fan", "Anima Anandkumar"]
year: 2024
venue: "TMLR 2024"
external_ids:
  arxiv: "2305.16291"
  doi: null
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# Voyager: An Open-Ended Embodied Agent with Large Language Models

## One-line thesis
在 Minecraft 中，相对论文所比既有方法，完整系统获得的不同物品种数为 **3.3 倍**，且技能可在新的 Minecraft 世界复用。 [原文](https://arxiv.org/abs/2305.16291) · [中文对照](../agent-memory.zh.md)

## Problem / Gap
成功经历若只留在上下文里，换到下一项任务时很难直接复用其中的可执行步骤。

## Method
在 Minecraft 中，自动课程选择目标，代理依据执行错误、环境反馈和自检迭代生成代码。成功的技能写入库，在后续任务中检索和组合。

## Key Results
相对论文比较的既有方法，完整系统获得的不同物品种类为 3.3 倍；作者还演示在新的 Minecraft 世界复用技能。[原文](https://arxiv.org/abs/2305.16291v2)

## Assumptions
环境允许执行代码并观察效果，不同世界共享游戏规则和接口。

## Limitations / Failure Modes
迁移仍在同一游戏内，生成程序与自检可能出错；系统级增益不能全归于技能库。[§4](https://arxiv.org/html/2305.16291v2#S4.p1)

## Reusable Ingredients
将「如何做」表示为可执行、可复测的技能，与「用户曾经说过什么」分开。

## Open Questions
学到一个通用动作之后，怎样知道它是否适合这个用户的当前约束？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G6 的程序性记忆对照；不把新游戏世界中的迁移误读为跨用户个性化。

