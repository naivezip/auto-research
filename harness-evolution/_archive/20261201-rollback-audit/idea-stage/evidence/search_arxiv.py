import requests, concurrent.futures, json, pathlib
from xml.etree import ElementTree as E
queries={'harness':'ti:harness AND (abs:agent OR abs:scaffold)','transfer':'(ti:harness OR ti:scaffold) AND (abs:transfer OR abs:portability OR abs:generalization) AND abs:agent','recent':'(ti:harness OR ti:scaffold) AND abs:agent AND submittedDate:[202606010000 TO 202612012359]','evolution':'(ti:harness OR ti:scaffold) AND (ti:evolution OR ti:evolving OR ti:optimizing OR ti:engineering OR ti:meta)','workflow':'ti:"automated design of agentic systems" OR ti:"automating agentic workflow generation" OR ti:"darwin godel machine" OR ti:"agent scaffolding"','credit':'(ti:harness OR ti:scaffold) AND (abs:attribution OR abs:regression OR abs:counterfactual OR abs:interaction) AND abs:agent','memory':'ti:"agentic context engineering" OR ti:"evolving agent" OR ti:"research agents" OR ti:"agent company"','baseline':'ti:"SWE-agent" OR ti:"Agentless" OR ti:"AI Agents That Matter" OR ti:"The Agent Company"'}
ns={'a':'http://www.w3.org/2005/Atom','o':'http://a9.com/-/spec/opensearch/1.1/'}
def f(pair):
 key,q=pair
 try:
  r=requests.get('https://export.arxiv.org/api/query',params={'search_query':q,'max_results':70,'sortBy':'submittedDate' if key=='recent' else 'relevance','sortOrder':'descending'},timeout=24);r.raise_for_status(); root=E.fromstring(r.content); papers=[]
  for e in root.findall('a:entry',ns):
   def field(k):return ' '.join(e.findtext('a:'+k,'',ns).split())
   papers.append(dict(id=field('id').split('/')[-1],title=field('title'),abstract=field('summary'),date=field('published')[:10],authors=[x.text for x in e.findall('a:author/a:name',ns)]))
  data=dict(query=q,url=r.url,total=root.findtext('o:totalResults','',ns),papers=papers);print(key, len(papers),[(p['id'],p['title'][:85]) for p in papers[:4]])
 except Exception as e:data=dict(query=q,error=str(e));print(key,e)
 pathlib.Path('idea-stage/evidence/query-'+key+'.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
with concurrent.futures.ThreadPoolExecutor(3) as ex:list(ex.map(f,queries.items()))
