# AWM / ASI 谱系的 Harness & Skill Evolution 研究简报

## Problem Statement
LLM Agent 如何在**不频繁重训底层模型权重**的前提下，通过在线/离线交互轨迹自动诱导、验证、组织并持续演化可复用的**工作流（Workflows）与可执行程序技能（Programmatic Skills）**，从而在长程任务（Web / GUI / Coding / Tool-Use）中同时实现**高成功率、低推理成本、强跨任务迁移与长期持续学习稳定性**？

## Core Lineage Anchors
- **AWM** (*Agent Workflow Memory*, Wang et al., ICML 2025, `arXiv:2409.07429`)：从交互轨迹中在线/离线诱导自然语言工作流作为程序性记忆。
- **ASI** (*Inducing Programmatic Skills for Agentic Tasks*, Wang et al., CoLM 2025, `arXiv:2504.06821`)：在线诱导、程序化验证并执行 Python 技能函数，形成可执行技能库。

## Survey Coverage & Provenance
- **时间窗口**：2023-05 至 2026-12-08（arXiv API 5 路查询去重 111 篇 + 精读 47 篇核心与前沿论文完整摘要，证据保存于 `lit-evidence/arxiv_merged.json` 与 `lit-evidence/core_corpus_full.json`）。
- **五大覆盖维度**：(1) 轨迹→工作流/程序性记忆诱导；(2) 程序化技能/工具诱导与验证 Harness；(3) 技能库长期演化、压缩与生命周期管理；(4) 技能检索、组合、跨任务/跨模型迁移；(5) 评测基准、失败模式、持续学习冲突与安全性。
- **硬件与验证边界**：本地 RTX 5060 Laptop (8 GB VRAM)，本阶段仅做文献梳理与原创 Idea 生成（0 项实证实验）；优先筛选**可在小规模 API + 本地轻量环境中低成本证伪**的机制型研究方案。
