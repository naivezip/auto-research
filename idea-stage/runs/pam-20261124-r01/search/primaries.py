import argparse
import concurrent.futures
import re
import time
from datetime import date, datetime
from html.parser import HTMLParser
from threading import Lock

from retrieve import HERE, STAGE1, WINDOWS, get, load, normalized, query_url, save, stamp, tidy


VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
RELATED = re.compile(r'related (?:work|literature|research)|prior work|background|literature review|positioning|precedents', re.I)
EXCLUDED = re.compile(r'introduction|related work|conclusion|discussion|bibliography|reference[s:]|acknowledg|abstract|ethic|limitations?', re.I)
METHOD = re.compile(r'method|benchmark|design|evaluat|protocol|experiment|metric|setting|implement|construction|task|procedure|approach|dataset|framework|model|materials|data collection|result|empirical|systems?|measure|failure|execution|operation', re.I)
SEMAPHORE = Lock()
NEXT_REQUEST = 0.0


def primary_get(url):
    global NEXT_REQUEST
    with SEMAPHORE:
        time.sleep(max(0, NEXT_REQUEST - time.monotonic()))
        NEXT_REQUEST = time.monotonic() + 0.55
    return get(url, timeout=13, limit=14_000_000)


class PaperHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.meta = {}
        self.paras = []
        self.fields = {}

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == 'meta' and data.get('name') and data.get('content'):
            self.meta.setdefault(data['name'], []).append(tidy(data['content']))
        if tag in VOID:
            return
        flags = set((data.get('class') or '').split())
        role = next((field for field in ['dateline', 'comments', 'jref', 'journal-ref', 'submission-history'] if field in flags), None)
        keep = role or tag in ('p', 'h2', 'h3', 'h4', 'h5', 'h6')
        self.stack.append({'tag': tag, 'id': data.get('id'), 'role': role, 'text': [] if keep else None, 'heading': ''})

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_data(self, data):
        if not data.strip():
            return
        for node in self.stack:
            if node['text'] is not None:
                node['text'].append(data)

    def handle_endtag(self, tag):
        if not self.stack or tag in VOID:
            return
        idx = next((index for index in range(len(self.stack) - 1, -1, -1) if self.stack[index]['tag'] == tag), -1)
        if idx < 0:
            return
        node = self.stack[idx]
        if node['text']:
            text = tidy(''.join(node['text']))
            if node['role']:
                self.fields[node['role']] = text
            sections = [element for element in self.stack[:idx] if element['tag'] == 'section']
            if tag.startswith('h') and sections:
                sections[-1]['heading'] = text
            elif tag == 'p' and sections and 85 <= len(text) <= 6500:
                anchor = next((element['id'] for element in reversed(self.stack[:idx + 1]) if element['id']), '')
                self.paras.append({'headings': [element['heading'] for element in sections if element['heading']], 'anchor': anchor, 'text': text})
        del self.stack[idx:]


def select(paras, keywords, base):
    def rank(row):
        body = row['text'].lower()
        return sum(min(2, body.count(term.lower())) for term in keywords)

    def take(rows):
        out, headings = [], set()
        for row in sorted(rows, key=rank, reverse=True):
            grouping = ' / '.join(row['headings'])
            if len(out) and grouping in headings:
                continue
            text = row['text']
            cut = re.search(r'[.!?](?:\s+|$)', text[280:690]) if len(text) > 700 else None
            if cut:
                text = text[:280 + cut.end()].rstrip()
            if len(text) > 720:
                text = text[:715].rsplit(' ', 1)[0] + ' […]'
            out.append({'section': grouping, 'locator': base + ('#' + row['anchor'] if row['anchor'] else ''), 'excerpt': text})
            headings.add(grouping)
            if len(out) == 2:
                break
        return out

    related = [row for row in paras if RELATED.search(' / '.join(row['headings']))]
    method = [row for row in paras if not EXCLUDED.search(' / '.join(row['headings'])) and METHOD.search(' / '.join(row['headings']))]
    if not method:
        method = [row for row in paras if row['headings'] and not EXCLUDED.search(' / '.join(row['headings']))]
    intro = [row for row in paras if re.search(r'(?:introduction|overview)', ' / '.join(row['headings']), re.I)]
    return {'related_work': take(related), 'method_or_evaluation': take(method), 'intro_if_related_section_unlocated': take(intro)[:1] if not related else []}


def dated_version(history, dateline):
    dated = re.findall(r'\[v(\d+)\]\s*(?:[A-Za-z]{3},\s*)?(\d{1,2}\s+[A-Za-z]{3}\s+\d{4})', history)
    cutoff = date.fromisoformat(WINDOWS['full'][1])
    valid = [int(number) for number, value in dated if datetime.strptime(value, '%d %b %Y').date() <= cutoff]
    if valid:
        return f'v{max(valid)}'
    current = re.findall(r'\bv(\d+)\b', dateline)
    return 'v' + (current[-1] if current else '1')


def crossref(primary_title, doi):
    import json
    url = ('https://api.crossref.org/works/' + doi) if doi else query_url('https://api.crossref.org/works', {'query.bibliographic': primary_title, 'rows': 2, 'select': 'title,DOI,URL,type,container-title,published'})
    receipt, body = primary_get(url)
    out = {'receipt': receipt, 'exact_title_formal_records': []}
    if body:
        try:
            data = json.loads(body)['message']
            records = [data] if doi else data.get('items', [])
            for row in records:
                record_title = (row.get('title') or [''])[0]
                if normalized(record_title) == normalized(primary_title) and row.get('type') in ('proceedings-article', 'journal-article', 'book-chapter'):
                    parts = row.get('published', {}).get('date-parts', [[]])[0]
                    date_string = '-'.join(str(num) if index == 0 else f'{num:02d}' for index, num in enumerate(parts))
                    out['exact_title_formal_records'].append({'title': record_title, 'type': row.get('type'), 'venue': (row.get('container-title') or [''])[0], 'date': date_string, 'doi': row.get('DOI'), 'url': row.get('URL'), 'no_later_than_cutoff': len(date_string) == 10 and date_string <= WINDOWS['full'][1] or bool(parts) and parts[0] < 2026})
        except (KeyError, ValueError, TypeError) as error:
            out['error'] = str(error)[:180]
    return out


def primary(spec):
    aid = spec['id']
    path = STAGE1 / (aid + '.json')
    cached = load(path) if path.is_file() else None
    base = 'https://arxiv.org/abs/' + aid
    receipt, body = primary_get(base)
    result = dict(spec, in_stage1=bool(cached), abs_fetch=receipt)
    doc = PaperHTML()
    if body:
        doc.feed(body.decode('utf-8', errors='replace'))
    def field(name):
        return (doc.meta.get(name) or [''])[0]
    if field('citation_arxiv_id') != aid:
        if cached:
            result.update(title=cached['title'], abstract=cached['abstract'], abs_url=cached['source_url'], first_submitted=cached['arxiv_first_date'].replace('/', '-'), publication_status=cached['venue'], archived_source=cached['source_url'])
            version = cached['arxiv_version']
        else:
            return dict(result, source_status='NO_PRIMARY_ABSTRACT_OR_ID_MISMATCH')
    else:
        version = dated_version(doc.fields.get('submission-history', ''), doc.fields.get('dateline', ''))
        first_date = field('citation_date').replace('/', '-')
        result.update(abs_url=base + version, title=field('citation_title'), abstract=field('citation_abstract'), first_submitted=first_date,
                      arxiv_version=version, dateline=doc.fields.get('dateline'), author_venue_note=doc.fields.get('comments'), journal_ref=doc.fields.get('jref') or doc.fields.get('journal-ref'),
                      doi_as_reported=field('citation_doi') or None, initial_title_match=normalized(field('citation_title')) == normalized(spec['title']) if spec.get('title') else None)
        if first_date and first_date > WINDOWS['full'][1]:
            return dict(result, source_status='AFTER_CUTOFF')
    result['first_submission_inside_recent'] = WINDOWS['recent'][0] <= result['first_submitted'] <= WINDOWS['recent'][1]
    if result.get('dateline') and re.search(r'\bv(\d+)\b', result['dateline']) and version != 'v' + re.findall(r'\bv(\d+)\b', result['dateline'])[-1]:
        old_receipt, old_body = primary_get(base + version)
        old = PaperHTML()
        old.feed(old_body.decode('utf-8', errors='replace'))
        if not (old.meta.get('citation_abstract') and old.meta.get('citation_arxiv_id') == [aid]):
            return dict(result, source_status='AS_OF_VERSION_UNAVAILABLE', versioned_abs_receipt=old_receipt, abstract=None)
        result.update(abstract=old.meta['citation_abstract'][0], title=old.meta['citation_title'][0], versioned_abs_receipt=old_receipt)
    result['crossref'] = crossref(result['title'], result.get('doi_as_reported'))
    formal = [row for row in result['crossref']['exact_title_formal_records'] if row['no_later_than_cutoff']]
    if cached:
        result['publication_status'] = cached['venue']
        result['publication_url'] = cached['venue_url']
    elif formal:
        result['publication_status'] = 'publisher record: ' + str(formal[0]['venue'])
        result['publication_url'] = formal[0]['url']
    else:
        result['publication_status'] = 'arXiv preprint verified; formal publication not confirmed by this check'
        result['publication_url'] = None
    result['text_attempts'] = []
    for url in [f'https://arxiv.org/html/{aid}{version}', f'https://ar5iv.labs.arxiv.org/html/{aid}']:
        text_receipt, text_body = primary_get(url)
        result['text_attempts'].append(text_receipt)
        if not text_body:
            continue
        article = PaperHTML()
        article.feed(text_body.decode('utf-8', errors='replace'))
        if not article.paras:
            continue
        result['text_url'] = url
        result['paragraphs_detected'] = len(article.paras)
        result.update(select(article.paras, spec['terms'], url))
        break
    if result.get('related_work') and result.get('method_or_evaluation'):
        result['source_status'] = 'ABSTRACT_RELATED_AND_METHOD_LOCATED'
    elif result.get('method_or_evaluation'):
        result['source_status'] = 'METHOD_LOCATED_RELATED_SECTION_UNLOCATED'
    else:
        result['source_status'] = 'ABSTRACT_ONLY_OR_TEXT_UNAVAILABLE'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default='selection.json')
    parser.add_argument('--output', default='primary-results.json')
    args = parser.parse_args()
    output = HERE / args.output
    if output.exists():
        raise SystemExit('Use a fresh output name; snapshots are immutable.')
    specs = load(HERE / args.input)['papers']
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        papers = []
        for record in pool.map(primary, specs):
            papers.append(record)
            print(record['id'], record['source_status'], (record.get('title') or '')[:75], flush=True)
    save(output, {'utc_finished': stamp(), 'policy': 'Exact arXiv identity; primary abstract plus ranked excerpts from named original sections. Crossref requires exact normalized title and publisher record; unverified publication, abstract-only, and missing related sections remain explicit. Program membership and author comments are separate evidence.', 'papers': papers})
