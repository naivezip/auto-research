import argparse
import concurrent.futures
import html
import re
import urllib.parse

from retrieve import HERE, get, query_url, save, stamp, tidy


PATTERNS = {
    'N01': [r'(preference|personali[sz]|agent memory).{0,70}(agentic|actions?|execution|tools?|updates?)', r'(self.condition|error propagation|anchoring).{0,70}(reasoning|language models?|agents?)', r'(knowledge.action gap|reasoning.action gap|stale memory|memoryarena|memoryagentbench|longmemeval)'],
    'N02': [r'(agent|context|memory).{0,70}(compaction|transaction recover|idempotenc|exactly.once|uncertain execution)', r'(compaction|recover|failure|replay).{0,50}(tool calls?|agentic workflows|agent transactions)', r'conpact|compact.bench'],
    'N03': [r'(unlearning|forgetting).{0,64}(canar|behavior|behaviour|indirect|indistinguish|latent knowledge|residu|privacy audit|verification)', r'(behavior|behaviour|indistinguish|canar|residu|latent|black.box).{0,55}(unlearning|forgetting)', r'can agents forget|relearn.{0,35}unlearn'],
    'N04': [r'(multi.party|multi.user|group|multi.speaker|entity.centric).{0,42}(personaliz|recommen|conversat|agent memory|dialogue memory)', r'(personalized|memory|attribution).{0,48}(multi.user|multi.party|beneficiar|preference owner)', r'preference attribution|recipient preferences'],
    'N05': [r'(hard and soft constraints|lexicographic|over.personaliz|preference conflict|conflicting preferences|task.preference conflict)', r'(preference|personalization).{0,42}(instruction hierarch|constraint priorit|tie.break)', r'(personaliz|preference following).{0,32}(constraint|instruction conflict)'],
    'N06': [r'prefix cach|prompt cach|request schedul.{0,37}(LLM|language model)|cache.augmented generation', r'(long.context|retrieval).{0,64}(break.even|amortiz|prefix cach|economic|cost.effective)', r'(cache|caching).{0,45}(agentic|rag serv|long.context llm|rag system|retrieval.augmented|llm serving)'],
    'N07': [r'(individual|human behavior|human preferences).{0,39}(persona|simulat|generative agent)', r'(simulat|predict|replicat).{0,32}(individual human|human behavior|human behaviour|individuals|individual preferences|individual people)', r'(faithful|fidelity|validat).{0,32}(user simulat|generative agent|persona simulat)'],
    'N08': [r'(preference|recommend).{0,52}(critiqu|natural language feedback|rationale|user corrections|personal explanations|interactive preference elicitation)', r'(critiqu|natural language feedback|reasoned feedback|rationales).{0,48}(preference|recommen|personaliz|generaliz)', r'learning from (human explanations|language feedback)|why feedback'],
}
TERMS = {'N01': 'preference updates agentic tasks', 'N02': 'working-context compaction', 'N03': 'machine unlearning verification', 'N04': 'multi-user conversational memory', 'N05': 'over-personalization', 'N06': 'prefix caching', 'N07': 'predict individual human behavior', 'N08': 'preference learning from language feedback'}


def site(item):
    conference, year = item
    url = f'https://{conference}.cc/virtual/{year}/papers.html'
    receipt, raw = get(url)
    page = raw.decode('utf-8', errors='replace')
    entries = {}
    for match in re.finditer(r'''<a\b[^>]*?href\s*=\s*['"]([^'"]*/(?:poster|oral|spotlight)/\d+)['"][^>]*>(.*?)</a>''', page, re.I | re.S):
        link, element = match.groups()
        title = tidy(html.unescape(re.sub(r'<[^<>]+>', ' ', element)))
        if title:
            entries[urllib.parse.urljoin(url, link)] = title
    matches = {}
    for key, rules in PATTERNS.items():
        hits = [{'title': title, 'url': link} for link, title in entries.items() if any(re.search(rule, title, re.I) for rule in rules)]
        matches[key] = hits
    return {'conference_site': conference, 'year': year, 'receipt': receipt, 'unique_title_links_screened': len(entries), 'matches_by_candidate': matches}


def auxiliary():
    from json import loads
    scholar = query_url('https://scholar.google.com/scholar', {'q': 'LongMemEval', 'as_ylo': 2024, 'as_yhi': 2026})
    receipt, raw = get(scholar)
    text = raw.decode('utf-8', errors='replace')
    titles = re.findall(r'<title>(.*?)</title>', text, re.I | re.S)
    classes = any(token in text for token in ['class="gs_rt"', 'class="gs_ri"'])
    scholar_result = {'receipt': receipt, 'page_title': titles[:1], 'contains_scholar_result_markup': classes, 'interpretation': 'no usable results; do not treat challenge, redirect or empty document as paper evidence' if not classes else 'probe exposed result markup'}
    records = []
    import time
    blocked = False
    for key, term in TERMS.items():
        url = query_url('https://api2.openreview.net/notes/search', {'term': term, 'content': 'title', 'limit': 6})
        if blocked:
            records.append({'candidate': key, 'term': term, 'status': 'not_sent_after_rate_limit', 'url': url})
            continue
        if records:
            time.sleep(0.65)
        result, content = get(url)
        entry = {'candidate': key, 'term': term, 'receipt': result, 'hits': []}
        if result.get('http') in (403, 429):
            blocked = True
        if content:
            try:
                data = loads(content)
                entry['index_count_including_nonpapers'] = data.get('count')
                for row in data.get('notes', []):
                    fields = row.get('content', {})
                    if row.get('forum') != row.get('id') or not fields.get('title'):
                        continue
                    entry['hits'].append({'url': 'https://openreview.net/forum?id=' + row['id'], 'title': fields['title'].get('value'), 'venue_as_listed': fields.get('venue', {}).get('value'), 'venue_id': fields.get('venueid', {}).get('value'), 'cdate_ms': row.get('cdate')})
            except (ValueError, TypeError, KeyError) as error:
                entry['error'] = str(error)[:200]
        records.append(entry)
    return scholar_result, records


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', default='venues-results.json')
    args = parser.parse_args()
    output = HERE / args.output
    if output.exists():
        raise SystemExit('Use a fresh output name; snapshots are immutable.')
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        extra = pool.submit(auxiliary)
        sites = list(pool.map(site, [('iclr', 2025), ('iclr', 2026), ('neurips', 2025), ('icml', 2025), ('icml', 2026)]))
        scholar_note, review_notes = extra.result()
    save(output, {'utc_finished': stamp(), 'policy': 'bounded official conference PROGRAM title-screen (not abstracts; poster indexes may include parallel tracks; verify exact track and status on the specific paper). OpenReview notes are restricted to top-level forums; submissions are not evidence of acceptance. Scholar probe is availability only.', 'title_rules': PATTERNS, 'official_sites': sites, 'scholar_probe': scholar_note, 'openreview': review_notes})
    print('program counts', [(row['conference_site'], row['year'], row['unique_title_links_screened']) for row in sites])
