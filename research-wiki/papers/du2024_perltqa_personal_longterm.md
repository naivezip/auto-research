---
type: paper
node_id: paper:du2024_perltqa_personal_longterm
title: "PerLTQA: A Personal Long-Term Memory Dataset for Memory Classification, Retrieval, and Synthesis in Question Answering"
authors: ["Yiming Du", "Hongru Wang", "Zhengyi Zhao", "Bin Liang", "Baojun Wang", "Wanjun Zhong", "Zezhong Wang", "Kam-Fai Wong"]
year: 2024
venue: "SIGHAN-10 @ ACL 2024 (workshop)"
external_ids:
  arxiv: "2402.16288"
  doi: "10.18653/v1/2024.sighan-1.18"
  s2: null
tags: ["personal-agent-memory", "episodic", "semantic", "retrieval"]
added: 2026-11-24T08:03:46Z
---

# PerLTQA: A Personal Long-Term Memory Dataset for Memory Classification, Retrieval, and Synthesis in Question Answering

## One-line thesis
PerLTQA 把个人问答拆成记忆类型判断、证据检索和答案综合，从而区分三处错误。

## Problem / Gap
用户画像和关系等语义知识，与一次事件或一段对话等情景知识，不一定适合同一种检索方式。

## Method
为 30 个虚构角色组织世界知识、画像、社会关系、事件与对话，构造 8,593 道问题。分开测记忆类型分类、检索和答案综合，比较五个 LLM 与三个检索器。

## Key Results
分类子任务上 BERT 类分类器优于所测 ChatGLM3 和 ChatGPT；这是识别记忆类型的比较，不是整体助手排名。[arXiv 版：Synthesis](https://arxiv.org/abs/2402.16288v1) · [SIGHAN 正式题名：Fusion](https://aclanthology.org/2024.sighan-1.18/)

## Assumptions
角色、事件、问题及支持证据在构造数据中可知，可以标注应该查哪类记忆。

## Limitations / Failure Modes
材料由模型生成且为虚构，部分回答质量也由模型评价。真实用户可能对同一事件有多种合理解释。[局限](https://arxiv.org/html/2402.16288v1#Sx1.p1)

## Reusable Ingredients
分别统计类型选错、相关条目没找到、条目找到了但合成答案出错。

## Open Questions
当一次事件与长期画像冲突时，分类正确能否避免把一次例外写成新的长期偏好？

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
G1、G4 的分层诊断起点；arXiv 和同作者工作坊定稿题名不同，只计一篇，结果口径取注明版本。

## Abstract (original)

> Long-term memory plays a critical role in personal interaction, considering long-term memory can better leverage world knowledge, historical information, and preferences in dialogues. Our research introduces PerLTQA, an innovative QA dataset that combines semantic and episodic memories, including world knowledge, profiles, social relationships, events, and dialogues. This dataset is collected to investigate the use of personalized memories, focusing on social interactions and events in the QA task. PerLTQA features two types of memory and a comprehensive benchmark of 8,593 questions for 30 characters, facilitating the exploration and application of personalized memories in Large Language Models (LLMs). Based on PerLTQA, we propose a novel framework for memory integration and generation, consisting of three main components: Memory Classification, Memory Retrieval, and Memory Synthesis. We evaluate this framework using five LLMs and three retrievers. Experimental results demonstrate that BERT-based classification models significantly outperform LLMs such as ChatGLM3 and ChatGPT in the memory classification task. Furthermore, our study highlights the importance of effective memory integration in the QA task.

