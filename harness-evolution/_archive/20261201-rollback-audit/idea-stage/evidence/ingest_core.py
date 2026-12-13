import json,pathlib,sys,re
p=pathlib.Path;sys.path.insert(0,'.aris/tools');import research_wiki as w
notes='''仓库导航、编辑、测试接口决定可执行动作。|强制相同工具可能改变被测系统。
固定三阶段修补管线提供简约基线。|题面质量和补丁泄露会影响比较。
联合评估成本、准确率、留出集及复现。|等预算评估有早期先例。
元代理读取设计档案并编写代理程序。|跨模型评估已有先例。
在可执行工作流空间用 MCTS 与执行反馈搜索。|需区分工作流级与单次修改级收益。
分支档案支持编码代理修改自身代码。|最终分数不能识别每个编辑的迁移效应。
生成、反思、整理并增量更新策略手册。|记忆更新不保证成功调用。
文件系统向外环公开历代代码、轨迹及得分。|留出模型和历史轨迹不构成独立创新。
可编辑组件与轨迹摘要配合编辑效果核对。|跨模型迁移已报告。
共享预算与环境下比较原生 harness、模型、结果与成本。|整体配置的对比不能识别具体父子修改。
分离产生更新的模型与受益模型。|须区分未激活和未遵循更新。
以细粒度科研场景评价判断与研究过程。|编码验证不能直接外推至科研。
以等反馈预算比较测试时搜索并评测留出任务。|终端与长时游戏的结论不同。
确定性微环境提供从未发生的故障作负对照。|虚构故障的诊断已有对照。
交替执行外部结构更新与模型微调。|权重变化增加归因维度。
限制任务无关编辑、分组件优化并合并。|迁移与组件解耦已有直接先例。
按编辑行为选择验证任务并检查证据。|针对性验证是必须比较的近邻。
反事实状态检验更新的撤销与恢复。|代码恢复后持久状态的语义仍需明确。
交叉比较模型与 harness 并分享已评分轨迹。|旧轨迹不能替代未执行编辑的反事实。
拆分过拟合、额外采样与残余增益。|残余只给上界。
比较从初始指令到独立审查的多层验证。|成本必须含验证推理。
按可核查公开证据分级比较 50 个系统的恢复机制。|公开故障报告存在选择偏差。
在 autoresearch 中消融历史保留和技能管理策略。|跨科研阶段的效应仍需检验。
成败对比提取干预并用跨任务重放、语义选择验证。|已直接覆盖编码场景迁移。'''.splitlines()
papers=sorted(sum([json.loads(f.read_text('utf8')) for f in p('idea-stage/evidence').glob('shard-*.json')],[]),key=lambda r:r['id']);assert len(notes)==len(papers)
with p('LIT_LANDSCAPE.md').open('a',encoding='utf8') as o:
 for x,n in zip(papers,notes):
  method,lim=n.split('|');u='https://arxiv.org/abs/'+x['id']; f=w.ingest_paper('research-wiki',arxiv_id=x['id'],title=x['title'],authors=x['authors'],year=int(x['date'][:4]),venue='arXiv',thesis=method,tags=['harness-evolution'],prefetched_meta={});s=f.read_text('utf8');s=s[:s.index('## Problem / Gap')]+f'## Method\n\n{method}\n\n## Limitations / Failure Modes\n\n{lim}\n\n## Relevance to This Project\n\n摘要级证据。{lim} [原文]({u})\n';f.write_text(s,encoding='utf8');o.write(f"\n- {x['authors'][0]} et al. ({x['date'][:4]}), *{x['title']}*. {method}{lim} [arXiv {x['id']}]({u})\n")
