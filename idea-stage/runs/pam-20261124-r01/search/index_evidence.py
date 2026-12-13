import argparse
import json

from primaries import PaperHTML
from retrieve import HERE, WINDOWS, get, load, normalized, query_url, save, stamp


def make_index():
    lookup=load(HERE/'details-results.json')['candidate_and_venue_checks']
    locators=load(HERE/'exact-locators.json')
    fine=load(HERE/'combined-results.json')['per_claim_actual_search_coverage']
    assert all(len(claim['distinct_strings_with_nonempty_index_hits'])>=3 for group in fine.values() for claim in group)
    receipts={}
    records=[]
    for filename in ['primary-results.json','primary-extra.json','primary-anchors.json']:
        for paper in load(HERE/filename)['papers']:
            aid=paper['id']; status=paper['publication_status']; source=paper.get('publication_url')
            override={'2604.20006':('Memora_ACL','citation_conference_title')}.get(aid)
            if override:
                doc=lookup[override[0]]
                assert normalized(doc.get('citation_title') or doc['title'])==normalized(paper['title'])
                status=doc[override[1]]; source=doc.get('url') or doc['receipt']['url']
            elif aid=='2506.14003':
                doc=lookup['unlearning_ICLR']
                if normalized(paper['title']) in normalized(doc.get('title_tag','')):
                    status='ICLR 2026 poster (official program)'; source=doc['receipt']['url']
            elif aid=='2410.06401':
                url=query_url('https://api2.openreview.net/notes/search',{'term':paper['title'],'content':'title','limit':4})
                receipt,body=get(url); receipts[aid]={'receipt':receipt}
                if body:
                    for note in json.loads(body).get('notes',[]):
                        item=note.get('content',{}); venue_id=item.get('venueid',{}).get('value'); title=item.get('title',{}).get('value')
                        if venue_id=='robot-learning.org/CoRL/2024/Conference' and normalized(title)==normalized(paper['title']) and note['forum']==note['id']:
                            status=item['venue']['value']; source='https://openreview.net/forum?id='+note['id'];receipts[aid].update(title=title,venue=status,venue_id=venue_id,forum=source); break
            elif aid=='2603.16557':
                url='https://aclanthology.org/2026.emnlp-main.1040/'
                receipt,body=get(url); parser=PaperHTML(); parser.feed(body.decode(errors='replace'))
                if normalized((parser.meta.get('citation_title') or [''])[0])==normalized(paper['title']):
                    status=(parser.meta.get('citation_conference_title') or ['verified ACL Anthology record'])[0]; source=url
                    receipts[aid]={'receipt':receipt,'title':parser.meta['citation_title'][0],'venue':status,'publisher_date':parser.meta.get('citation_publication_date')}
            if not source:
                status='arXiv primary verified; this pass did not verify formal proceedings/journal publication'
            locations={role:[passage['locator'] for passage in paper.get(field,[])] for role,field in [('related','related_work'),('method','method_or_evaluation'),('intro_fallback','intro_if_related_section_unlocated')]}
            if aid=='2411.10109':
                assert locators['versioned_pdf_fallback']['transcription_title_matches']
                locations['transcribed_method_and_prior_work']=[entry['url'] for entry in locators['versioned_pdf_fallback']['excerpts']]
            if aid=='2609.33321':
                assert locators['reviewer_locator']['matched']; locations['reviewer_appendix']=[locators['reviewer_locator']['url']]
            assert paper.get('abstract') and paper['abs_url'] and paper['first_submitted'] <= WINDOWS['full'][1]
            records.append({'arxiv':aid,'versioned_title':paper['title'],'abstract_url':paper['abs_url'],'first_submission':paper['first_submitted'], 'recent_first_submission':paper['first_submission_inside_recent'],'stage1_overlap':paper['in_stage1'],'candidate_mapping':paper['for'],'publication_status':status,'venue_url':source,'author_note':paper.get('author_venue_note'),'html_status_before_fallback':paper['source_status'],'passages':locations,'source_evidence_file':filename})
    assert len({r['arxiv'] for r in records}) == len(records)
    recent=[r['arxiv'] for r in records if r['recent_first_submission']]
    return {'utc':stamp(),'scope':'35 screened original papers, not all index hits. Numeric source statements are author-reported. Absence of venue confirmation is not a claim of nonpublication; revised titles use the arXiv version, not the discovery-index alias. Program lists do not certify acceptance of unrelated submissions.','full_window':WINDOWS['full'],'recent_first_submission_window':WINDOWS['recent'],'recent_first_submission_ids':recent,'paper_count':len(records),'outside_stage1_count':sum(not r['stage1_overlap'] for r in records),'recent_count':len(recent),'supplemental_publisher_receipts':receipts,'papers':records}


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--output',default='evidence-index.json'); args=parser.parse_args()
    output=HERE/args.output
    if output.exists():raise SystemExit('Use a fresh output name; snapshots are immutable.')
    result=make_index(); save(output,result); print('primary',result['paper_count'],'outside stage1',result['outside_stage1_count'],'recent first submissions',result['recent_count'])
