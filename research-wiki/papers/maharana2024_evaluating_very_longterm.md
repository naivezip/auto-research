---
type: paper
node_id: paper:maharana2024_evaluating_very_longterm
title: "Evaluating Very Long-Term Conversational Memory of LLM Agents"
authors: ["Adyasha Maharana", "Dong-Ho Lee", "Sergey Tulyakov", "Mohit Bansal", "Francesco Barbieri", "Yuwei Fang"]
year: 2024
venue: "ACL 2024"
external_ids:
  arxiv: "2402.17753"
  doi: "10.18653/v1/2024.acl-long.747"
  s2: null
tags: ["agent-memory"]
added: 2026-11-22T05:26:32Z
---

# Evaluating Very Long-Term Conversational Memory of LLM Agents

## One-line thesis
LoCoMo 中长上下文和 RAG 有帮助，但受测模型在长程时序与因果理解上仍落后于人类；对话规模依版本而异。[ACL 定稿](https://aclanthology.org/2024.acl-long.747/)

## Problem / Gap
短会话回忆题很少要求把相隔多次会话的事件放到正确的时间和因果关系中。

## Method
按人物设定和时序事件图生成长对话，再由人工核验和编辑。LoCoMo 不仅有问答，还测事件摘要和多模态对话生成。

## Key Results
两版均报告长上下文与 RAG 有帮助、受测模型仍落后于人类。规模不能混引：[arXiv v1](https://arxiv.org/abs/2402.17753v1) 为平均约 300 轮／9k token、最多 35 次会话；[ACL 2024 定稿](https://aclanthology.org/2024.acl-long.747/) 为平均约 600 轮／16k token、最多 32 次会话。

## Assumptions
角色和事件图是独立的参照，人工检查模拟对话是否与之相符。

## Limitations / Failure Modes
模拟角色不是长期招募的真实用户；可以回答历史问题，不等于能在获准时按偏好行事。复用时需注明数据发布版、子集和评分器。

## Reusable Ingredients
以外部事件图而非模型自己的摘要作为时序核对依据。

## Open Questions
在同一段历史上，回答事件题正确的助手是否也能对「此处不宜个性化」保持克制？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G1、G5 的回忆对照；后续 OP-Bench 明确改用 LoCoMo 的对话来测过度个性化。

