import pathlib, requests, json, concurrent.futures,re
from xml.etree import ElementTree as E
queries=['"agent memory" AND rollback','"agent memory" AND "versioning"','agent AND "state migration" AND memory','"agent harness" AND "rollback"','"memory" AND "selective rollback"','"agent memory" AND (unlearning OR deletion)','"regression test selection" AND sampling','"agent harness" AND (sampling OR calibration) AND verification','"canary" AND "language models" AND rollback','"harness evolution" AND (evaluation OR selection)','"agent" AND "memory provenance"','"agent memory" AND "counterfactual"'];ns={'a':'http://www.w3.org/2005/Atom'}
def check(t):
 q=t
 u='https://export.arxiv.org/api/query'; d={'query':q}
 try:
  r=requests.get(u,params={'search_query':q,'max_results':10},timeout=18);r.raise_for_status();d['url']=r.url;d['hits']=[dict(id=e.findtext('a:id','',ns),title=' '.join(e.findtext('a:title','',ns).split()),summary=' '.join(e.findtext('a:summary','',ns).split())) for e in E.fromstring(r.content).findall('a:entry',ns)]
 except Exception as e:d['error']=str(e)
 return d
with concurrent.futures.ThreadPoolExecutor(3) as ex:d=list(ex.map(check,queries))
p=pathlib.Path('idea-stage/evidence/adjacent-search.json');p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8');
for x in d:print(x['query'],[(y['id'].split('/')[-1],y['title'][:70]) for y in x.get('hits',[])[:3]])
