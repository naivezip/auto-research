---
type: paper
node_id: paper:zhao2025_llms_recognize_your
title: "Do LLMs Recognize Your Preferences? Evaluating Personalized Preference Following in LLMs"
authors: ["Siyan Zhao", "Mingyi Hong", "Yang Liu", "Devamanyu Hazarika", "Kaixiang Lin"]
year: 2025
venue: "ICLR 2025"
external_ids:
  arxiv: "2502.09597"
  doi: null
  s2: null
tags: ["personal-agent-memory", "preferences", "reasoning"]
added: 2026-11-24T08:03:46Z
---

# Do LLMs Recognize Your Preferences? Evaluating Personalized Preference Following in LLMs

## One-line thesis
PrefEval 显示，把正确偏好检索到上下文，不等于助手会在回答中主动遵循它。

## Problem / Gap
用户往往不会在每次请求里重申偏好；助手需从先前的显式或隐式信息推断、记住并落实偏好。

## Method
用 20 个主题、3,000 组经人工筛选的偏好与查询，在生成和分类任务上测 10 个模型。改变对话距离，比较提示、反馈与 RAG。

## Key Results
多数受测模型在零样本条件下，仅隔 10 轮（约 3k token）的偏好遵循准确率就低于 10%。显式偏好的 RAG 对照中，取 10 条比取 5 条更易找对证据，但遵循表现未同步提高。[论文](https://arxiv.org/abs/2502.09597v1) · [附录 A.7](https://arxiv.org/html/2502.09597v1#A1.SS7.p1)

## Assumptions
样本设计中存在与目标偏好相符的响应，且该偏好在后续提问时应当适用。

## Limitations / Failure Modes
测试偏好遵循而非推荐事实是否正确；从一次隐式选择推断出的喜好不一定是用户的真实、持久意图。[局限](https://arxiv.org/html/2502.09597v1#A1.SS1.p1)

## Reusable Ingredients
把偏好证据召回率和最终遵循率分开，并对显式陈述与隐式选择分别计量。

## Open Questions
按照隐含偏好作答何时反而属于过度个性化？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G1、G5 需要与 OP-Bench 的「不应使用」样本对照：一边测漏用，一边测滥用。

## Abstract (original)

> Large Language Models (LLMs) are increasingly used as chatbots, yet their ability to personalize responses to user preferences remains limited. We introduce PrefEval, a benchmark for evaluating LLMs' ability to infer, memorize and adhere to user preferences in a long-context conversational setting. PrefEval comprises 3,000 manually curated user preference and query pairs spanning 20 topics. PrefEval contains user personalization or preference information in both explicit and implicit forms, and evaluates LLM performance using a generation and a classification task. With PrefEval, we evaluated the aforementioned preference following capabilities of 10 open-source and proprietary LLMs in multi-session conversations with varying context lengths up to 100k tokens. We benchmark with various prompting, iterative feedback, and retrieval-augmented generation methods. Our benchmarking effort reveals that state-of-the-art LLMs face significant challenges in proactively following users' preferences during conversations. In particular, in zero-shot settings, preference following accuracy falls below 10% at merely 10 turns (~3k tokens) across most evaluated models. Even with advanced prompting and retrieval methods, preference following still deteriorates in long-context conversations. Furthermore, we show that fine-tuning on PrefEval significantly improves performance. We believe PrefEval serves as a valuable resource for measuring, understanding, and enhancing LLMs' preference following abilities, paving the way for personalized conversational agents. Our code and dataset are available at https://prefeval.github.io/.

