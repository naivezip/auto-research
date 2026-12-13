import csv
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from lxml import html


ROOT = Path(__file__).resolve().parent
AREAS = list(csv.DictReader((ROOT / 'nearest_work.tsv').open(encoding='utf-8'), delimiter='\t'))
ADDITIONAL = ['2603.23231', '2610.18052', '2605.06527', '2605.27141', '2611.25855', '2604.17886']
CLASSICS = {'copying': 'Integrating Conflicting Data The Role of Source Dependence', 'regret': 'Constraint-based optimization and utility elicitation using the minimax decision criterion', 'interruption': 'Principles of mixed-initiative user interfaces', 'exposure': 'Recommendations as Treatments Debiasing Learning and Evaluation', 'bitemporal': 'A consensus glossary of temporal database concepts', 'privacy': 'Purpose-Based Access Control for Privacy Protection in Relational Database Systems', 'default_effect': 'Do defaults save lives'}


def request(url, **kwargs):
    for attempt in range(2):
        try:
            response = requests.get(url, timeout=10, **kwargs)
            response.raise_for_status()
            return response
        except requests.RequestException:
            if attempt:
                raise
            time.sleep(1)


def search(area):
    answers = []
    for service, query in [('web', area['search_terms_1']), ('web', area['search_terms_2']), ('openalex', area['search_terms_2'])]:
        try:
            if service == 'web':
                response = request('https://huggingface.co/api/papers/search', params={'q': query, 'limit': 3})
                hits = [{'title': item['paper']['title'], 'url': 'https://arxiv.org/abs/' + item['paper']['id']} for item in response.json()[:3]]
            else:
                response = request('https://api.openalex.org/works', params={'search': query, 'per_page': 3, 'select': 'id,display_name,doi'})
                hits = [{'title': item['display_name'], 'url': item.get('doi') or item['id']} for item in response.json().get('results', [])]
            answers.append({'service': service, 'query': query, 'url': response.url, 'hits': hits})
        except Exception as error:
            answers.append({'service': service, 'query': query, 'error': str(error)[:240]})
    return area['id'], answers


def primary(identifier):
    record = {'url': 'https://arxiv.org/abs/' + identifier}
    try:
        doc = html.fromstring(request(record['url']).content.decode('utf-8'))
        meta = lambda field: doc.xpath('string(//meta[@name=$key]/@content)', key=field)
        if meta('citation_arxiv_id') != identifier:
            raise ValueError('arXiv identifier mismatch')
        record.update(title=meta('citation_title'), first_author=meta('citation_author'), abstract=meta('citation_abstract'))
        page = html.fromstring(request('https://arxiv.org/html/' + identifier).content.decode('utf-8'))
        for field, label in [('introduction', 'introduction'), ('related_work', 'related work')]:
            node = next((section for section in page.xpath('//section') if label in ' '.join(section.xpath('./h2//text() | ./h3//text()')).lower()), None)
            if node is not None:
                paras = [' '.join(para.text_content().split()) for para in node.xpath('.//p') if len(para.text_content()) > 120]
                record[field] = '\n'.join(paras)[:18000]
    except Exception as error:
        record['fetch_note'] = str(error)[:240]
    return identifier, record


def classic(item):
    key, query = item
    try:
        result = request('https://api.crossref.org/works', params={'query.bibliographic': query, 'rows': 2}).json()['message']['items']
        return key, [{'title': work['title'][0], 'doi': work.get('DOI'), 'url': work.get('URL'), 'year': work.get('published', {}).get('date-parts')} for work in result if work.get('title')]
    except Exception as error:
        return key, {'error': str(error)[:220]}


if __name__ == '__main__':
    ids = sorted(set(ADDITIONAL).union(*[set(row['nearby_arxiv'].split(';')) for row in AREAS]))
    with ThreadPoolExecutor(max_workers=5) as pool:
        queries = dict(pool.map(search, AREAS))
        papers = dict(pool.map(primary, ids))
        classics = dict(pool.map(classic, CLASSICS.items()))
    (ROOT / 'search-evidence.json').write_text(json.dumps({'date': '2026-11-22', 'queries': queries, 'primary': papers, 'adjacent_fields': classics}, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Queries / nonempty:', sum(map(len, queries.values())), sum(bool(q.get('hits')) for qset in queries.values() for q in qset), 'known primaries:', len(papers))
    for label, result in classics.items():
        print(label, str(result)[:290])
    for label, answers in queries.items():
        print(label, [(answer['hits'][0]['title'][:100], answer['hits'][0]['url']) for answer in answers if answer.get('hits')])
