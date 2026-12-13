from pathlib import Path
import datetime, re, json
proj=Path.cwd(); groups=['RESEARCH_BRIEF.md','LIT_LANDSCAPE.md','idea-stage','refine-logs','review-traces','research-wiki','.aris/runs','.aris/traces']; paths=[]
for g in groups:
 p=proj/g;paths.extend(([p] if p.is_file() else [f for f in p.rglob('*') if f.is_file() and '__pycache__' not in f.parts]));
def classify(k):
 if k.startswith('.aris/traces/'):
  a=k.split('/')[2];return a,'review','主机回合回执、完整请求/答复或元数据'
 if k.startswith('refine-logs/'):
  return ('experiment-plan' if 'EXPERIMENT_' in k else 'research-refine-pipeline'),'implementation','实验设计、精炼稿或评审过程记录'
 if k.startswith('research-wiki/'):
  return 'research-wiki','idea-discovery','知识节点、索引或关系记录'
 if k.startswith('review-traces/') or k.startswith('.aris/runs'):
  return 'idea-discovery','idea-discovery','路由、状态或可复核的本地主机追踪工具'
 if '/evidence/' in k:
  a='idea-creator' if 'generat' in k else ('research-review' if 'critical' in k or 'edit-' in k or 'reviewed-design' in k else 'research-lit');return a,'idea-discovery','检索、输入快照、候选或来源证据'
 if k.endswith('.html'):return 'render-html','idea-discovery','自包含报告阅读版'
 return ('research-lit' if k=='LIT_LANDSCAPE.md' else 'idea-discovery'),'idea-discovery','核心交付或阶段快照'
head='# Research Output Manifest\n\n本轮 `harness-evolution-20261201` 的产物。时间为 Asia/Shanghai 文件最后写入时间。预装工具、技能链接、既有配置和 AGENTS.md 不计入本轮产物。\n\n| Timestamp | Skill | File | Stage | Description |\n|---|---|---|---|---|\n'
rows=[]
for p in sorted(paths):
 rel=p.relative_to(proj).as_posix();a,stage,desc=classify(rel);stamp=datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S');rows.append(f'| {stamp} | /{a} | [{rel}]({rel}) | {stage} | {desc} |')
rows.append('| '+datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')+' | /idea-discovery | [MANIFEST.md](MANIFEST.md) | idea-discovery | 本清单 |');(proj/'MANIFEST.md').write_text(head+'\n'.join(rows)+'\n',encoding='utf8');print('Manifest rows',len(rows))
