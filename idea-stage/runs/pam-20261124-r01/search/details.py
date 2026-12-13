import argparse
import concurrent.futures
import json
import re
from html import unescape

from primaries import PaperHTML
from retrieve import HERE, get, load, normalized, query_url, save, stamp


FIELDS = {
    '2608.29455': ['shuffle', 'permut', 'swap', 'randomly assigned', 'other participants', 'matched', 'test-retest'],
    '2609.33321': ['wrong person','wrong-person','other-user','other person','swapped','mismatch','other respondent','shuffled','permut'],
    '2603.23840': ['on behalf','beneficiary','passenger seat','speaker','family member','another user','target user','individual user'],
    '2611.04867': ['on behalf','beneficiary','recipient','different user','target user','speaker','action'],
    '2601.16621': ['gift','on behalf','friend','tie-break','tie break','support intent','practical scenario'],
    '2610.39550': ['tie-break','tie break','tradeoff','strictly','compatible'],
    '2609.29095': ['handoff','compaction','checkpoint','operation id','name collision','lost acknowledgement'],
    '2606.06448': ['prefix cache','cache hit','locality','shuffle','query volume','arrival pattern'],
    '2610.30573': ['self-generated','own answer','oracle','intervention','draft'],
    '2610.18052': ['indirect','implicit','nonverbatim','multiple choice','control version'],
    '2410.06401': ['choice','rationale','feature','unseen','real user'],
}


def detailed(paper):
    aid = paper['id']
    url = paper.get('text_url')
    if not url:
        return {'id':aid,'status':'missing_html'}
    receipt, raw = get(url, timeout=14, limit=12_000_000)
    parser = PaperHTML()
    parser.feed(raw.decode('utf-8',errors='replace'))
    hitmap = {}
    for token in FIELDS[aid]:
        matches = [para for para in parser.paras if token in para['text'].lower()]
        def score(para):
            title = ' '.join(para['headings']).lower()
            return ('related work' not in title and 'background' not in title, len([term for term in FIELDS[aid] if term in para['text'].lower()]))
        samples=[]
        for match in sorted(matches, key=score, reverse=True)[:2]:
            text=match['text']; pos=text.lower().find(token)
            left=max(0,pos-100); right=min(len(text),pos+265)
            samples.append({'section':' / '.join(match['headings']),'url':url+'#'+match['anchor'],'excerpt':('…' if left else '')+text[left:right]+('…' if right<len(text) else '')})
        hitmap[token]={'located_paragraphs':len(matches),'samples':samples}
    return {'id':aid,'receipt':receipt,'original_paragraphs_examined':len(parser.paras),'term_hits':hitmap}


def scoped_names():
    urls={
        'N01_OpenAlex_STALE_title':query_url('https://api.openalex.org/works',{'filter':'title.search:stale,from_publication_date:2024-01-01,to_publication_date:2026-11-24','search':'memory agents','per_page':15,'select':'id,title,doi'}),
        'N01_HF_STALE':query_url('https://huggingface.co/api/papers/search',{'q':'STALE benchmark stale preferences memory long term personal assistants','limit':10}),
        'Memora_ACL':'https://aclanthology.org/2026.findings-acl.1337/',
        'unlearning_ICLR':'https://iclr.cc/virtual/2026/poster/10008567',
        'unlearning_OpenReview':'https://api2.openreview.net/notes?id=bqEnnzfhBZ',
        'language_feedback_CoRL':'https://api2.openreview.net/notes?id=1tCteNSbFH',
    }
    rows={}
    for key,url in urls.items():
        receipt,body=get(url,timeout=12)
        row={'receipt':receipt}
        if body:
            if key=='N01_OpenAlex_STALE_title':
                data=json.loads(body); row['hits']=[{field:v.get(field) for field in ('id','title','doi')} for v in data.get('results',[])]
            elif key=='N01_HF_STALE':
                row['hits']=[{'id':v['paper']['id'],'title':v['paper']['title'],'url':'https://arxiv.org/abs/'+v['paper']['id']} for v in json.loads(body)]
            elif 'OpenReview' in key or 'CoRL' in key:
                note=json.loads(body)['notes'][0]; values=note['content']
                row.update(title=values['title']['value'],venue=values.get('venue',{}).get('value'),venue_id=values.get('venueid',{}).get('value'),url='https://openreview.net/forum?id='+note['forum'])
            else:
                text=body.decode(errors='replace'); parser=PaperHTML(); parser.feed(text)
                row['title_tag']=unescape(' '.join(re.findall('<title>(.*?)</title>',text,re.I|re.S))).strip()
                for field in ['citation_title','citation_conference_title','citation_publication_date','citation_doi']:
                    if field in parser.meta: row[field]=parser.meta[field][0]
        rows[key]=row
    return rows


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',default='details-results.json')
    args=parser.parse_args(); output=HERE/args.output
    if output.exists(): raise SystemExit('Use a fresh output name; snapshots are immutable.')
    papers={p['id']:p for file in ['primary-results.json','primary-extra.json','primary-anchors.json'] if (HERE/file).is_file() for p in load(HERE/file)['papers']}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        formal=pool.submit(scoped_names)
        extra=list(pool.map(detailed,[papers[aid] for aid in FIELDS if aid in papers]))
        names=formal.result()
    save(output,{'finished_utc':stamp(),'scope':'Literal within-paper searches over named HTML paragraphs provide precise positive locators. A zero term count is NOT absence of a mechanism; tables, PDFs, synonyms and supplementary repositories may contain it. No participants, underlying user histories or datasets accessed.','candidate_and_venue_checks':names,'targeted_full_text':extra})
    print('program/lookup receipts',len(names),'focused primary articles',len(extra))
