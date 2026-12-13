---
type: paper
node_id: paper:jiang2025_know_respond_benchmarking
title: "Know Me, Respond to Me: Benchmarking LLMs for Dynamic User Profiling and Personalized Responses at Scale"
authors: ["Bowen Jiang", "Zhuoqun Hao", "Young-Min Cho", "Bryan Li", "Yuan Yuan", "Sihao Chen", "Lyle Ungar", "Camillo J. Taylor", "Dan Roth"]
year: 2025
venue: "COLM 2025"
external_ids:
  arxiv: "2504.14225"
  doi: null
  s2: null
tags: ["personal-agent-memory", "profile", "benchmark", "updates"]
added: 2026-11-24T08:03:46Z
---

# Know Me, Respond to Me: Benchmarking LLMs for Dynamic User Profiling and Personalized Responses at Scale

## One-line thesis
PersonaMem 把正确答案绑定到提问时刻的用户画像，而不是绑定到历史里曾出现过的任一偏好。

## Problem / Gap
静态画像问答不考察一个人改变偏好后，助手能否在新的使用场景中采用当前状态。

## Method
构造超过 180 段模拟用户交互史，每段最多 60 次多轮会话，覆盖 15 类需要个性化的任务。以用户第一人称发问，让模型选择最符合当时画像的回答。

## Key Results
直接提示时，论文所测 GPT-4.1、o4-mini 等前沿模型总体准确率约 50%。这是选择合适回答的准确率，不是找回某条偏好的概率。[论文](https://arxiv.org/abs/2504.14225v2) · [COLM 2025](https://openreview.net/forum?id=6ox8XZGOqP)

## Assumptions
模拟器的时点画像和候选答案能定义什么叫「当下适合」。

## Limitations / Failure Modes
模拟历史、选择题和直接提示不能直接代表真实用户对开放式回复的满意度，也不验证代理能完成操作。

## Reusable Ingredients
将当前正确偏好与「过去曾为真」的干扰项区分，按查询时刻而不是全历史标签评分。

## Open Questions
代理能否区分永久变更、一次性例外与未表达清楚的意见？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G4、G7 的动态画像起点；不要与名称相近的 PersonaBench 或后续 PersonaMem-v2/v3 混计成绩。

## Abstract (original)

> Large Language Models (LLMs) have emerged as personalized assistants for users across a wide range of tasks -- from offering writing support to delivering tailored recommendations or consultations. Over time, the interaction history between a user and an LLM can provide extensive information about an individual's traits and preferences. However, open questions remain on how well LLMs today can effectively leverage such history to (1) internalize the user's inherent traits and preferences, (2) track how the user profiling and preferences evolve over time, and (3) generate personalized responses accordingly in new scenarios. In this work, we introduce the PERSONAMEM benchmark. PERSONAMEM features curated user profiles with over 180 simulated user-LLM interaction histories, each containing up to 60 sessions of multi-turn conversations across 15 real-world tasks that require personalization. Given an in-situ user query, i.e. query issued by the user from the first-person perspective, we evaluate LLM chatbots' ability to identify the most suitable response according to the current state of the user's profile. We observe that current LLMs still struggle to recognize the dynamic evolution in users' profiles over time through direct prompting approaches. As a consequence, LLMs often fail to deliver responses that align with users' current situations and preferences, with frontier models such as GPT-4.1, o4-mini, GPT-4.5, o1, or Gemini-2.0 achieving only around 50% overall accuracy, suggesting room for improvement. We hope that PERSONAMEM, along with the user profile and conversation simulation pipeline, can facilitate future research in the development of truly user-aware chatbots. Code and data are available at github.com/bowen-upenn/PersonaMem.

