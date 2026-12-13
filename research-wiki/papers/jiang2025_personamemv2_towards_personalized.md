---
type: paper
node_id: paper:jiang2025_personamemv2_towards_personalized
title: "PersonaMem-v2: Towards Personalized Intelligence via Learning Implicit User Personas and Agentic Memory"
authors: ["Bowen Jiang", "Yuan Yuan", "Maohao Shen", "Zhuoqun Hao", "Zhangchen Xu", "Zichen Chen", "Ziyi Liu", "Anvesh Rao Vijjini", "Jiashu He", "Hanchao Yu", "Radha Poovendran", "Gregory Wornell", "Lyle Ungar", "Dan Roth", "Sihao Chen", "Camillo Jose Taylor"]
year: 2025
venue: "arXiv preprint"
external_ids:
  arxiv: "2512.06688"
  doi: null
  s2: null
tags: ["personal-agent-memory", "profile", "implicit", "compression"]
added: 2026-11-24T08:03:46Z
---

# PersonaMem-v2: Towards Personalized Intelligence via Learning Implicit User Personas and Agentic Memory

## One-line thesis
PersonaMem-v2 聚焦隐含偏好：历史可读不等于模型能推断其含义，受训的短记忆是一种有效对照。

## Problem / Gap
真实使用中，多数偏好不是由用户以「请记住」的形式明确陈述。

## Method
生成 1,000 组用户—聊天机器人交互，覆盖 300 多个情境、两万多项偏好，重点是隐式线索。分别研究强化微调和随用户更新的一份可读记忆。

## Key Results
在论文的隐式个性化测试中，受测前沿模型准确率 37%–48%，强化微调 Qwen3-4B 为 53%，agentic memory 框架为 55%。2k 记忆替代 32k 历史指输入短 16 倍，不是端到端费用低 16 倍。[摘要](https://arxiv.org/abs/2512.06688v1)

## Assumptions
模拟交互能提供可学习的潜在偏好和可评分的响应；偏好时序与训练奖励由数据构造确定。

## Limitations / Failure Modes
在同系列合成任务上的得分不能证明压缩保住了任意细节、获得了授权或适用于真实用户；不能直接与 v1/v3 的准确率横比。

## Reusable Ingredients
控制历史预算，比较原始长历史与单份滚动、可读画像；把偏好提取与条件推理区分开。

## Open Questions
短画像删去原始证据后，助手怎样判明新线索是一次例外还是应覆盖原结论？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
对应 G2、G4、G6；对隐含偏好要比较「如何推断」，不能只扩大模型窗口。

## Abstract (original)

> Personalization is one of the next milestones in advancing AI capability and alignment. We introduce PersonaMem-v2, the state-of-the-art dataset for LLM personalization that simulates 1,000 realistic user-chatbot interactions on 300+ scenarios, 20,000+ user preferences, and 128k-token context windows, where most user preferences are implicitly revealed to reflect real-world interactions. Using this data, we investigate how reinforcement fine-tuning enables a model to improve its long-context reasoning capabilities for user understanding and personalization. We also develop a framework for training an agentic memory system, which maintains a single, human-readable memory that grows with each user over time. In our experiments, frontier LLMs still struggle with implicit personalization, achieving only 37-48% accuracy. While they support long context windows, reasoning remains the bottleneck for implicit personalization tasks. Using reinforcement fine-tuning, we successfully train Qwen3-4B to outperforms GPT-5, reaching 53% accuracy in implicit personalization. Moreover, our agentic memory framework achieves state-of-the-art 55% accuracy while using 16x fewer input tokens, relying on a 2k-token memory instead of full 32k conversation histories. These results underscore the impact of our dataset and demonstrate agentic memory as a scalable path toward real-world personalized intelligence.

