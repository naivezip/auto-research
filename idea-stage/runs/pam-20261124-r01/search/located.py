import argparse
import re

from primaries import PaperHTML
from retrieve import HERE, get, load, normalized, save, stamp, tidy


def exact_locator():
    identifier = '2609.33321'
    base = f'https://arxiv.org/html/{identifier}v2'
    target = 'A11.SS0.SSS0.Px1.p3.1'
    receipt, body = get(base)
    doc = PaperHTML()
    doc.feed(body.decode('utf-8', errors='replace'))
    found = [para for para in doc.paras if para['anchor'] == target]
    query = next(row for row in load(HERE/'combined-results.json')['queries'] if row['cluster']=='N07' and row['source']=='openalex' and row['formulation']==4)
    hit = next(hit for hit in query['hits'] if hit.get('arxiv_id') == identifier)
    return {'paper_discovery': {'route': 'independently observed OpenAlex combined search N07 Q4', 'url':query['url'], 'utc':query['utc'], 'rank':hit['rank']}, 'exact_locator_origin':'independent novelty reviewer supplied exact Appendix K paragraph after the primary paper had been selected; not a new query hit', 'receipt':receipt, 'url':base+'#'+target, 'section':found[0]['headings'] if found else None, 'text':found[0]['text'] if found else None, 'matched':bool(found)}


def park():
    identifier='2411.10109v4'
    primary='https://arxiv.org/pdf/'+identifier
    mirror='https://www.alphaxiv.org/abs/'+identifier+'.md'
    receipt, pdf=get(primary, limit=8_000_000)
    trans_receipt, markdown=get(mirror, limit=2_000_000)
    title=next(p for p in load(HERE/'primary-results.json')['papers'] if p['id']=='2411.10109')['title']
    text=tidy(markdown.decode('utf-8',errors='replace'))
    result={'id':identifier,'expected_title':title,'primary_pdf':receipt,'primary_pdf_signature':pdf[:5].decode(errors='replace'),'transcription':trans_receipt,'transcription_title_matches': normalized(title) in normalized(text[:300]), 'excerpts':[], 'policy':'Author paper text as transcribed by AlphaXiv, not AlphaXiv overview; arXiv PDF identity fetched. Only aggregate methods/rationale for comparison, no participant or individual answer content. Direct PDF page anchors depend on the PDF viewer.'}
    if result['transcription_title_matches']:
        for role,pattern in [('method','test-retest consistency, our benchmark for predictive accuracy'),('discussion of prior work','Prior work provides frameworks for understanding the limits of survey data'),('prior-work context','Prior work suggests that a model given a record')]:
            idx=text.find(pattern)
            if idx >= 0:
                prev=text.rfind('. ',max(0,idx-380),idx); start=prev+2 if prev>=0 else idx
                end=text.find('. ',idx+len(pattern)); end=end+1 if end>=0 else min(len(text),idx+350)
                snippet=text[start:end]
                result['excerpts'].append({'role':role,'verbatim_fragment':' '.join(snippet.split())[:610],'text_offset_in_whitespace_normalized_transcription':start,'url':mirror,'primary_url':primary})
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',default='exact-locators.json')
    args=parser.parse_args(); output=HERE/args.output
    if output.exists():raise SystemExit('Use a fresh output name; snapshots are immutable.')
    saved={'utc':stamp(),'reviewer_locator':exact_locator(),'versioned_pdf_fallback':park()}
    save(output,saved)
    print('Appendix K found',saved['reviewer_locator']['matched'],'PDF text match',saved['versioned_pdf_fallback']['transcription_title_matches'],'transcribed excerpts',len(saved['versioned_pdf_fallback']['excerpts']))
