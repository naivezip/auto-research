import hashlib
import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


BASE = Path('.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24')
QUERIES = {
    'persona': 'PersonaMem',
    'preferences': 'PrefEval personal preferences long conversations',
    'updates': 'evolving user profiles conflict temporal personalized assistant memory',
    'write': 'reflective memory management long-term personalized dialogue agents',
    'representation': 'episodic semantic memory personal long term dialogue user profile',
    'retrieval': 'on memory construction and retrieval for personalized conversational agents',
    'sensitivity': 'PrivacyBench conversational privacy personalized AI memory',
    'people': 'user perspectives ChatGPT memory privacy control qualitative interviews personalization',
    'people2': 'how users manage privacy with memory enabled AI assistants',
    'selectivity': 'benchmarking over-personalization memory augmented conversational agents',
    'recent': 'personal agent memory interaction preferences long-term personal assistants',
    'deletion': 'user requested forgetting unlearning agent memory delete long term memory',
}


def fetch(url, timeout=15):
    request = urllib.request.Request(url, headers={'User-Agent': 'ARIS-PersonalMemory-LitReview/1.0', 'Accept': '*/*'})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def dump(name, data):
    (BASE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def search(item):
    key, query = item
    result = {'query': query}
    apis = {
        'openalex': 'https://api.openalex.org/works?' + urllib.parse.urlencode({'search': query, 'filter': 'from_publication_date:2023-01-01,to_publication_date:2026-11-24', 'per_page': 7, 'select': 'id,doi,title,publication_date,primary_location'}),
        'hf': 'https://huggingface.co/api/papers/search?' + urllib.parse.urlencode({'q': query, 'limit': 7}),
    }
    for source, url in apis.items():
        try:
            body = fetch(url)
            raw = json.loads(body)
            if source == 'openalex':
                hits = [{field: row[field] for field in ('id', 'title', 'doi', 'publication_date')} for row in raw['results']]
            else:
                hits = [{field: row['paper'].get(field) for field in ('id', 'title', 'publishedAt')} for row in raw]
            result[source] = {'url': url, 'sha256': hashlib.sha256(body).hexdigest(), 'hits': hits}
        except Exception as err:
            result[source] = {'url': url, 'error': str(err)}
        time.sleep(0.4)
    return key, result


if __name__ == '__main__':
    if (BASE / 'discovery.json').exists():
        raise SystemExit('Discovery snapshot already exists; use a fresh run directory.')
    with ThreadPoolExecutor(max_workers=2) as pool:
        output = dict(pool.map(search, QUERIES.items()))
    dump('discovery.json', output)
    for key, result in output.items():
        print(key)
        for source in ('openalex', 'hf'):
            print(source, [(row['id'].split('/')[-1], ' '.join(row['title'].split())[:108]) for row in result[source].get('hits', [])[:5]] or result[source].get('error'))
