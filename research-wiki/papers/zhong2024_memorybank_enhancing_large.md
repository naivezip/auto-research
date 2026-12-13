---
type: paper
node_id: paper:zhong2024_memorybank_enhancing_large
title: "MemoryBank: Enhancing Large Language Models with Long-Term Memory"
authors: ["Wanjun Zhong", "Lianghong Guo", "Qiqi Gao", "He Ye", "Yanlin Wang"]
year: 2024
venue: "AAAI 2024"
external_ids:
  arxiv: "2305.10250"
  doi: "10.1609/aaai.v38i17.29946"
  s2: null
tags: ["personal-agent-memory", "profile", "write", "decay"]
added: 2026-11-24T08:03:46Z
---

# MemoryBank: Enhancing Large Language Models with Long-Term Memory

## One-line thesis
MemoryBank 同时维护历史交互与对用户的归纳，按时间和重要性改变记忆强度。

## Problem / Gap
长期陪伴需要既能唤回具体往事，又能随谈话累积而调整对人的认识；单次对话历史不足以承担两种功能。

## Method
从历史交互中检索相关记忆，并综合形成用户特征。借鉴 Ebbinghaus 遗忘曲线，按经过时间和记忆重要性进行强化或衰减；SiliconFriend 是使用该机制的聊天实例。

## Key Results
真实对话作定性分析，模拟对话作定量分析；作者报告系统能召回相关经历并体现用户特征。陪伴模型还使用了心理对话微调，不能将共情表现单独归因于记忆。[论文](https://arxiv.org/abs/2305.10250v3) · [AAAI 2024](https://doi.org/10.1609/aaai.v38i17.29946)

## Assumptions
时间与重要性可以近似决定哪些内容值得保留；定量部分用 ChatGPT 模拟具有不同特征的用户。

## Limitations / Failure Modes
检索强度降低并不保证数据擦除，也没有确定用户是否授权保留；模拟陪伴表现不是长期真实用户效果。

## Reusable Ingredients
区分「有过哪次交互」「从中归纳了什么特征」「记录现在多容易被取回」。

## Open Questions
不常出现但仍生效的长期禁忌，是否会因为时间衰减而被忽视？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G4、G7 的基础对照：自然衰减、用户偏好改变和用户要求删除，需要三种不同的评价。

## Abstract (original)

> Revolutionary advancements in Large Language Models have drastically reshaped our interactions with artificial intelligence systems. Despite this, a notable hindrance remains-the deficiency of a long-term memory mechanism within these models. This shortfall becomes increasingly evident in situations demanding sustained interaction, such as personal companion systems and psychological counseling. Therefore, we propose MemoryBank, a novel memory mechanism tailored for LLMs. MemoryBank enables the models to summon relevant memories, continually evolve through continuous memory updates, comprehend, and adapt to a user personality by synthesizing information from past interactions. To mimic anthropomorphic behaviors and selectively preserve memory, MemoryBank incorporates a memory updating mechanism, inspired by the Ebbinghaus Forgetting Curve theory, which permits the AI to forget and reinforce memory based on time elapsed and the relative significance of the memory, thereby offering a human-like memory mechanism. MemoryBank is versatile in accommodating both closed-source models like ChatGPT and open-source models like ChatGLM. We exemplify application of MemoryBank through the creation of an LLM-based chatbot named SiliconFriend in a long-term AI Companion scenario. Further tuned with psychological dialogs, SiliconFriend displays heightened empathy in its interactions. Experiment involves both qualitative analysis with real-world user dialogs and quantitative analysis with simulated dialogs. In the latter, ChatGPT acts as users with diverse characteristics and generates long-term dialog contexts covering a wide array of topics. The results of our analysis reveal that SiliconFriend, equipped with MemoryBank, exhibits a strong capability for long-term companionship as it can provide emphatic response, recall relevant memories and understand user personality.

