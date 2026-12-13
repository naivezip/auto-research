import argparse
import concurrent.futures
import re
import time

from retrieve import HERE, STAGE1, WINDOWS, extract_id, get, load, normalized, parse_response, query_url, save, stamp, window_membership


def run_source(source, extra):
    rows, stop = [], None
    known = {normalized(record['title']): record['paper_id'][6:] for record in map(load, STAGE1.glob('*.json'))}
    for key, formulations in extra.items():
        if not re.fullmatch(r'N\d{2}', key):
            continue
        for index, text in enumerate(formulations, 4):
            if source == 'hf':
                url = query_url('https://huggingface.co/api/papers/search', {'q': text, 'limit': 6})
                window = 'both_postfilter'
            elif source == 'openalex':
                window = 'recent' if index == 4 else 'full'
                start, end = WINDOWS[window]
                url = query_url('https://api.openalex.org/works', {'search': text, 'filter': f'from_publication_date:{start},to_publication_date:{end}', 'per_page': 5, 'select': 'id,title,doi,publication_date,primary_location,type'})
            else:
                if index != 5:
                    continue
                window = 'recent_arxiv_first_submission'
                start, end = WINDOWS['recent']
                phrase = {'N01':'"agent memory" "action"','N02':'"compaction" "agents"','N03':'"selective forgetting"','N04':'"multi-party" "memory"','N05':'"over-personalization"','N06':'"prefix caching"','N07':'"human simulation"','N08':'"preference learning" "rationales"'}[key]
                text = phrase
                url = query_url('https://arxiv.org/search/advanced', {'advanced':'','terms-0-operator':'AND','terms-0-term':phrase,'terms-0-field':'all','date-filter_by':'date_range','date-from_date':start,'date-to_date':end,'date-date_type':'submitted_date','abstracts':'hide','size':25,'order':'-announced_date_first'})
            item = {'cluster': key, 'formulation': index if source != 'arxiv_web' else 'recent_html', 'source': source, 'window': window, 'query': text, 'url': url}
            if stop:
                item.update(status='not_sent_after_source_unavailable', previous=stop)
            else:
                if rows:
                    time.sleep(3.2 if source == 'arxiv_web' else 0.65)
                receipt, body = get(url, timeout=13)
                item.update(receipt)
                if receipt.get('http') in (403, 429) or source == 'arxiv_web' and receipt['status'] == 'transport_error':
                    stop = url
                if body:
                    if source == 'arxiv_web':
                        from html import unescape
                        text_page = body.decode(errors='replace')
                        articles = re.findall(r'<li\s+class="arxiv-result"[^>]*>(.*?)</li>', text_page, re.S)
                        hits = []
                        for article in articles:
                            ident = re.search(r'https?://arxiv.org/abs/(\d{4}\.\d{4,5})',article)
                            title = re.search(r'<p\s+class="title[^"]*"[^>]*>(.*?)</p>',article,re.S)
                            if ident and title:
                                hits.append({'arxiv_id':ident.group(1),'title':' '.join(unescape(re.sub('<[^>]+>',' ',title.group(1))).split()),'url':'https://arxiv.org/abs/'+ident.group(1)})
                        item.update(hits=hits, returned=len(hits), status='ok' if hits else ('empty' if re.search(r'no results|returned no', text_page, re.I) else 'unusable_html'))
                    else:
                        try:
                            total, hits = parse_response(source, body)
                            for rank, hit in enumerate(hits, 1):
                                hit.update(rank=rank, arxiv_id=hit.get('arxiv_id') or extract_id(hit.get('doi')) or known.get(normalized(hit['title'])), date_in_window={name: window_membership(hit['date'], bounds) for name, bounds in WINDOWS.items()})
                            item.update(index_total=total, hits=hits, returned=len(hits), status='ok' if hits else 'empty')
                        except (ValueError, TypeError, KeyError) as error:
                            item.update(status='parse_error', detail=str(error)[:220])
            rows.append(item)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', default='combined-results.json')
    args = parser.parse_args()
    output = HERE / args.output
    if output.exists():
        raise SystemExit('Use a fresh output name; snapshots are immutable.')
    extra = load(HERE/'combined.json')
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        rows = [row for batch in pool.map(lambda source:run_source(source, extra), ['hf','openalex','arxiv_web']) for row in batch]
    base = load(HERE/'results.json')['queries']
    claims = load(HERE/'claims.json')['clusters']
    mapping = {}
    for cluster in claims:
        key = cluster['id']
        mapping[key] = []
        for claim in cluster['claims']:
            ids = sorted(set(claim['formulations']) | {4})
            usable = [item for item in base + rows if item['cluster'] == key and item['formulation'] in ids and item['status'] in ('ok','empty')]
            mapping[key].append({'claim': claim['claim'], 'distinct_strings_sent': sorted(set(item['query'] for item in usable)), 'distinct_strings_with_nonempty_index_hits': sorted(set(item['query'] for item in usable if item['status'] == 'ok')), 'ids': ids, 'sources_returning_lists': sorted(set(item['source'] for item in usable)), 'scope': 'actual query coverage; a result does not mean its full text covers the claim'})
    save(output, {'utc_finished': stamp(), 'windows': WINDOWS, 'queries': rows, 'per_claim_actual_search_coverage': mapping})
    for key, values in mapping.items():
        print(key,[len(claim['distinct_strings_sent']) for claim in values],flush=True)
