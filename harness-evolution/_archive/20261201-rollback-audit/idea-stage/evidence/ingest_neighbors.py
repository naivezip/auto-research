import requests,concurrent.futures,sys,json,pathlib
from html.parser import HTMLParser
sys.path.insert(0,'.aris/tools');import research_wiki as w
items={'2607.27773v2':'全局快照回滚与事后问答。固定运行时回滚历史记忆，已经覆盖回滚后的行为评估。','2610.21170v1':'检查代码、轨迹和存量记忆，局部修改记忆架构。历史兼容约束已有研究，可重放版本对仍需核实。','2609.08279v1':'恢复被驱逐条目并重新回答同一问题。其对照量是驱逐损害。','2608.03699v6':'在同一初始记忆与输入下执行替代更新，评估操作选择及其结果。','2607.21404v1':'在 ALFWorld 比较 AWM 原配置与混合组件配置，组件交叉已有直接先例。','2609.24928v2':'真实 agent 更新上以父级轨迹选择基准子集，验证全量结果，是 A3 的强基线。'}
class Meta(HTMLParser):
 def __init__(self):super().__init__();self.meta={}
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='meta' and 'name' in a:self.meta.setdefault(a['name'],[]).append(a.get('content',''))
def f(id):
 u='https://arxiv.org/abs/'+id;sess=requests.Session();sess.mount('https://',requests.adapters.HTTPAdapter(max_retries=3));r=sess.get(u,timeout=12);r.raise_for_status();m=Meta();m.feed(r.text);v=m.meta;return dict(id=id,title=v['citation_title'][0],authors=v['citation_author'],date=v['citation_date'][0],abstract=v.get('description',[''])[0],scope=items[id],url=u)
with concurrent.futures.ThreadPoolExecutor(5) as ex:rows=list(ex.map(f,items))
p=pathlib.Path('idea-stage/evidence/near-neighbors.json');p.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
with pathlib.Path('LIT_LANDSCAPE.md').open('a',encoding='utf8') as o:
 o.write('\n## 候选形成后追加的近邻\n\n围绕回滚、反事实更新和验证选样补查 12 组相邻术语，并纳入独立评审找到的直接近邻。以下六篇另建卡，不计入初始 24 篇。24 篇核心工作的引言、相关工作或局限节摘录及版本历史已存档。Semantic Scholar、OpenAlex 的宽查询返回 429，定题 OpenAlex Web 请求成功，见 `source-access.json`。\n')
 for x in rows:
  n=x['scope'];page=w.ingest_paper('research-wiki',arxiv_id=x['id'],title=x['title'],authors=x['authors'],year=int(x['date'][:4]),venue='arXiv',thesis=n,prefetched_meta={});page.write_text(page.read_text('utf8').split('## Problem / Gap')[0]+f"## Relevance to This Project\n\n{n} [原文]({x['url']})\n",encoding='utf8');o.write(f"\n- {x['authors'][0]} et al., *{x['title']}*. {n} [原文]({x['url']})\n")
