import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ElementTree
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
STAGE1 = HERE.parents[3] / '.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24/records'
WINDOWS = {'full': ('2024-01-01', '2026-11-24'), 'recent': ('2026-05-24', '2026-11-24')}
AGENT = 'PAM-Stage2-Public-Literature/1.0'
ATOM = {'a': 'http://www.w3.org/2005/Atom', 'os': 'http://a9.com/-/spec/opensearch/1.1/'}
ARXIV = re.compile(r'(?<!\d)((?:2[0-9]|1[0-9])\d{2}\.\d{4,5})(?:v\d+)?(?!\d)', re.I)


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def stamp():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def tidy(text):
    return ' '.join((text or '').split())


def normalized(text):
    return ''.join(letter for letter in (text or '').casefold() if letter.isalnum())


def context():
    default = ssl.create_default_context()
    if not default.get_ca_certs() and not os.environ.get('SSL_CERT_FILE'):
        candidate = Path('D:/msys64/usr/ssl/cert.pem')
        if candidate.is_file():
            default.load_verify_locations(cafile=str(candidate))
    return default


TLS = context()


def get(url, timeout=13, limit=6_000_000):
    receipt = {'url': url, 'utc': stamp()}
    try:
        request = urllib.request.Request(url, headers={'User-Agent': AGENT, 'Accept': '*/*'})
        with urllib.request.urlopen(request, timeout=timeout, context=TLS) as response:
            content = response.read(limit + 1)
            receipt.update(status='ok', http=response.status, final_url=response.geturl(),
                           content_type=response.headers.get('Content-Type'), bytes=len(content),
                           sha256=hashlib.sha256(content).hexdigest())
            if len(content) > limit:
                receipt.update(status='size_limit', limit=limit)
                return receipt, b''
            return receipt, content
    except urllib.error.HTTPError as error:
        receipt.update(status='http_error', http=error.code, retry_after=error.headers.get('Retry-After'))
    except (OSError, ValueError) as error:
        receipt.update(status='transport_error', detail=str(error)[:360])
    return receipt, b''


def query_url(base, params):
    return base + '?' + urllib.parse.urlencode(params)


def extract_id(text):
    match = ARXIV.search(text or '')
    return match.group(1) if match else None


def plan(clusters):
    jobs = []
    for cluster in clusters:
        if len(cluster['queries']) < 3 or len(set(cluster['queries'])) != len(cluster['queries']):
            raise ValueError('Each claim cluster requires three or more distinct query formulations')
        search_id = cluster['id']
        formulations = cluster['queries']
        for index, text in enumerate(formulations, 1):
            jobs.append((search_id, index, 'hf', 'both_postfilter', text, query_url('https://huggingface.co/api/papers/search', {'q': text, 'limit': 8})))
        for index, window in [(1, 'recent'), (1, 'full'), (2, 'full'), (3, 'recent')]:
            start, end = WINDOWS[window]
            text = formulations[index - 1]
            url = query_url('https://api.openalex.org/works', {'search': text, 'filter': f'from_publication_date:{start},to_publication_date:{end}', 'per_page': 7, 'select': 'id,title,doi,publication_date,primary_location,type'})
            jobs.append((search_id, index, 'openalex', window, text, url))
        for window in ('recent', 'full'):
            start, end = WINDOWS[window]
            expression = '(' + cluster['arxiv'] + ') AND submittedDate:[' + start.replace('-', '') + '0000 TO ' + end.replace('-', '') + '2359]'
            url = query_url('https://export.arxiv.org/api/query', {'search_query': expression, 'start': 0, 'max_results': 8, 'sortBy': 'relevance'})
            jobs.append((search_id, 'boolean', 'arxiv', window, expression, url))
        text = formulations[2]
        start, end = WINDOWS['recent']
        url = query_url('https://api.crossref.org/works', {'query.bibliographic': text, 'filter': f'from-pub-date:{start},until-pub-date:{end}', 'rows': 5, 'select': 'title,DOI,URL,published,type,container-title'})
        jobs.append((search_id, 3, 'crossref', 'recent', text, url))
        text = formulations[0]
        url = query_url('https://api.semanticscholar.org/graph/v1/paper/search', {'query': text, 'year': '2024-2026', 'limit': 6, 'fields': 'title,year,publicationDate,url,externalIds,venue,publicationTypes'})
        jobs.append((search_id, 1, 's2', 'full_years_then_postfilter', text, url))
    return jobs


def parse_response(source, content):
    if source == 'arxiv':
        root = ElementTree.fromstring(content)
        total = root.findtext('os:totalResults', namespaces=ATOM)
        rows = [{'title': tidy(entry.findtext('a:title', namespaces=ATOM)), 'url': entry.findtext('a:id', namespaces=ATOM), 'date': (entry.findtext('a:published', namespaces=ATOM) or '')[:10]} for entry in root.findall('a:entry', ATOM)]
        if any(row['title'].lower() == 'error' for row in rows):
            raise ValueError('arXiv returned an error entry, not bibliographic hits')
        return int(total) if total else None, rows
    data = json.loads(content)
    if source == 'hf':
        return None, [{'title': tidy(row['paper'].get('title')), 'arxiv_id': row['paper'].get('id'), 'url': 'https://arxiv.org/abs/' + row['paper']['id'], 'date': (row['paper'].get('publishedAt') or '')[:10]} for row in data if row.get('paper', {}).get('id')]
    if source == 'openalex':
        return data['meta'].get('count'), [{'title': tidy(row.get('title')), 'url': row['id'], 'doi': row.get('doi'), 'date': row.get('publication_date'), 'venue': ((row.get('primary_location') or {}).get('source') or {}).get('display_name'), 'type': row.get('type')} for row in data['results']]
    if source == 'crossref':
        rows = []
        for row in data['message']['items']:
            parts = (row.get('published') or {}).get('date-parts', [[]])[0]
            date_value = '-'.join(str(number) if index == 0 else f'{number:02d}' for index, number in enumerate(parts))
            rows.append({'title': tidy((row.get('title') or [''])[0]), 'url': row.get('URL'), 'doi': row.get('DOI'), 'date': date_value, 'venue': (row.get('container-title') or [''])[0], 'type': row.get('type')})
        return data['message'].get('total-results'), rows
    rows = [{'title': tidy(row.get('title')), 'url': row.get('url'), 'arxiv_id': (row.get('externalIds') or {}).get('ArXiv'), 'doi': (row.get('externalIds') or {}).get('DOI'), 'date': row.get('publicationDate') or str(row.get('year') or ''), 'venue': row.get('venue'), 'type': row.get('publicationTypes')} for row in data['data']]
    return data.get('total'), rows


def window_membership(value, bounds):
    if not value or len(value) != 10:
        return None
    return bounds[0] <= value <= bounds[1]


def search(clusters, filename):
    all_jobs = plan(clusters)
    stage_titles = {normalized(record['title']): record['paper_id'][6:] for record in map(load, sorted(STAGE1.glob('*.json')))}
    bucket = {source: [job for job in all_jobs if job[2] == source] for source in ['openalex', 'hf', 'arxiv', 'crossref', 's2']}

    def source_batch(pair):
        source, jobs = pair
        circuit = None
        results = []
        for index, (cluster, formulation, _, window, text, url) in enumerate(jobs):
            item = {'cluster': cluster, 'formulation': formulation, 'source': source, 'window': window, 'query': text, 'url': url}
            if circuit:
                item.update(status='not_sent_after_rate_limit', blocked_after=circuit)
            else:
                if index:
                    time.sleep(3.1 if source == 'arxiv' else 0.6)
                receipt, content = get(url)
                item.update(receipt)
                if receipt.get('http') in (403, 429):
                    circuit = url
                if content:
                    try:
                        total, hits = parse_response(source, content)
                        for rank, hit in enumerate(hits, 1):
                            hit['rank'] = rank
                            identifier = hit.get('arxiv_id') or extract_id(hit.get('doi')) or (extract_id(hit.get('url')) if source == 'arxiv' else None)
                            known = stage_titles.get(normalized(hit['title']))
                            hit['arxiv_id'] = identifier or known
                            hit['stage1_identity_match'] = bool(known or identifier and (STAGE1 / (identifier + '.json')).is_file())
                            hit['date_in_window'] = {name: window_membership(hit['date'], bounds) for name, bounds in WINDOWS.items()}
                        item.update(index_total=total, returned=len(hits), hits=hits, status='ok' if hits else 'empty')
                    except (ValueError, TypeError, KeyError, ElementTree.ParseError) as error:
                        item.update(status='parse_error', detail=str(error)[:350])
            results.append(item)
        return results

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        results = [entry for batch in pool.map(source_batch, bucket.items()) for entry in batch]
    save(filename, {'utc_finished': stamp(), 'windows_inclusive': WINDOWS, 'stage1_title_count': len(stage_titles), 'policy': '1 request per URL without retries; one outstanding request per source; stop source on 403/429. HF is a ranked discovery list locally postfiltered, not a complete dated index. Index totals are not screened paper counts. Dates are index-specific; arXiv filters by first submission. Only bibliographic metadata is retained.', 'queries': results})
    for source in bucket:
        rows = [row for row in results if row['source'] == source]
        print(source, 'sent', sum(row['status'] != 'not_sent_after_rate_limit' for row in rows), 'nonempty', sum(row['status'] == 'ok' for row in rows), 'empty', sum(row['status'] == 'empty' for row in rows), flush=True)


def probe(filename):
    urls = {'openalex': 'https://api.openalex.org/works?search=LongMemEval&per_page=1&select=id,title', 'hf': 'https://huggingface.co/api/papers/search?q=LongMemEval&limit=1', 's2': 'https://api.semanticscholar.org/graph/v1/paper/search?query=LongMemEval&limit=1&fields=title', 'arxiv_id': 'https://export.arxiv.org/api/query?id_list=2410.10813&max_results=1', 'arxiv_html': 'https://arxiv.org/html/2410.10813v1', 'crossref': 'https://api.crossref.org/works?query.bibliographic=LongMemEval&rows=1&select=title,DOI', 'acl': 'https://aclanthology.org/2025.acl-long.413/'}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        receipts = dict(pool.map(lambda item: (item[0], get(item[1])[0]), urls.items()))
    save(filename, {'purpose': 'transport probes on known historical titles, not candidate novelty searches', 'receipts': receipts})
    print({name: (record['status'], record.get('http')) for name, record in receipts.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['probe', 'search'])
    parser.add_argument('--input', default='claims.json')
    parser.add_argument('--output')
    args = parser.parse_args()
    output = HERE / (args.output or ('source-probes.json' if args.action == 'probe' else 'results.json'))
    if output.exists():
        raise SystemExit('Existing snapshot; use --output with a new filename.')
    if args.action == 'probe':
        probe(output)
    else:
        search(load(HERE / args.input)['clusters'], output)
