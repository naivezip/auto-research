---
type: paper
node_id: paper:xu2025_amem_agentic_memory
title: "A-MEM: Agentic Memory for LLM Agents"
authors: ["Wujiang Xu", "Zujie Liang", "Kai Mei", "Hang Gao", "Juntao Tan", "Yongfeng Zhang"]
year: 2025
venue: "NeurIPS 2025"
external_ids:
  arxiv: "2502.12110"
  doi: "10.52202/085713-0593"
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# A-MEM: Agentic Memory for LLM Agents

## One-line thesis
作者在六个基础模型上报告优于所比较的记忆基线。 [原文](https://arxiv.org/abs/2502.12110) · [中文对照](../agent-memory.zh.md)

## Problem / Gap
只追加记录会使旧经历相互孤立，也无法利用新证据重新解释先前记录。

## Method
以 Zettelkasten 为参照生成带上下文描述、关键词和标签的记忆笔记。新笔记可关联相似旧笔记，还可触发对旧描述和属性的更新。

## Key Results
作者在六个基础模型上报告相对受测基线的改进。消融中完整系统优于仅建链的版本；同时移除关联与演化对多跳和开放域题影响尤为明显。[消融](https://arxiv.org/html/2502.12110v11#S4.SS4.p1)

## Assumptions
LLM 可为文本事件生成有意义的描述，并能从候选旧笔记中判断哪些该互联或修订。

## Limitations / Failure Modes
笔记和关联都依赖生成模型，可能把错误解释传播到旧记忆；论文以文本为主，没有验证针对派生记忆的定向删除。[局限](https://arxiv.org/html/2502.12110v11#S6.p1)

## Reusable Ingredients
将建链与回写拆开消融；追踪新证据改变了哪些旧笔记。

## Open Questions
一条用户事实被更正或撤回后，如何知道哪些关联笔记仍有独立证据支持？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G4 的动态更新机制，与 G3 的删除验证形成区分：能回写并不等于能定向撤销。

