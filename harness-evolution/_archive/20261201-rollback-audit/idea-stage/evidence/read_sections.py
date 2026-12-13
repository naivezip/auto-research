import pathlib,requests,json,concurrent.futures,re,html
from html.parser import HTMLParser
p=pathlib.Path('idea-stage/evidence'); papers=sum([json.loads(f.read_text('utf8')) for f in sorted(p.glob('shard-*.json'))],[])
class Reader(HTMLParser):
 def __init__(self):super().__init__();self.tag=None;self.buf=[];self.out=[]
 def handle_starttag(self,t,a):
  if t in ('h2','p'):self.tag=t;self.buf=[]
 def handle_data(self,d):
  if self.tag:self.buf.append(d)
 def handle_endtag(self,t):
  if t==self.tag:self.out.append((t,' '.join(''.join(self.buf).split())));self.tag=None
def grab(x):
 u='https://arxiv.org/html/'+x['id'];d=dict(id=x['id'],url=u)
 try:
  r=requests.get(u,timeout=15);d['status']=r.status_code
  if r.ok:
   a=Reader();a.feed(r.text);sections={};key='';
   for t,s in a.out:
    if t=='h2':key=s;sections.setdefault(key,[])
    elif key and re.search('introduction|related work|limitation|discussion',key,re.I) and sum(map(len,sections[key]))<5000:sections[key].append(s)
   d['excerpts']={k:v for k,v in sections.items() if v}
 except Exception as e:d['error']=str(e)
 return d
with concurrent.futures.ThreadPoolExecutor(6) as ex:res=list(ex.map(grab,papers))
(p/'paper-sections.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf8');print('HTML',sum(bool(d.get('excerpts')) for d in res))
try:
 r=requests.get('https://api.openalex.org/works',params={'search':'meta-harness','per_page':5},timeout=15);r.raise_for_status(); data=[dict(title=x['title'],id=x['id'],doi=x['doi'],date=x['publication_date']) for x in r.json()['results']];(p/'openalex-web.json').write_text(json.dumps(dict(url=r.url,items=data),ensure_ascii=False,indent=2),encoding='utf8');print(data[:1])
except Exception as e:print(e)
