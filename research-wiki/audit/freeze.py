import hashlib
import json
import re
import shutil
import stat
import unicodedata
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urlencode

from lxml import html
from pypdf import PdfReader

from discover import BASE, dump, fetch


PRIOR = BASE.parent / 'agent-memory-2026-11-22'
NEW = {
    '2305.10250': (2024, 'AAAI 2024', '10.1609/aaai.v38i17.29946'),
    '2402.16288': (2024, 'SIGHAN-10 @ ACL 2024 (workshop)', '10.18653/v1/2024.sighan-1.18'),
    '2502.09597': (2025, 'ICLR 2025', 'QWunLKbBGF'),
    '2503.08026': (2025, 'ACL 2025', '10.18653/v1/2025.acl-long.413'),
    '2504.14225': (2025, 'COLM 2025', '6ox8XZGOqP'),
    '2508.07664': (2025, 'HAIPS 2025 (workshop)', '10.1145/3733816.3760750'),
    '2512.06688': (2025, 'arXiv preprint', ''),
    '2601.13722': (2026, 'EMNLP 2026', '10.18653/2026.emnlp-main.1168'),
    '2603.23231': (2026, 'arXiv preprint', ''),
    '2608.16551': (2026, 'arXiv preprint', ''),
    '2608.21381': (2026, 'arXiv preprint', ''),
    '2611.25855': (2026, 'arXiv preprint', ''),
}


def clean(value):
    return ' '.join(value.split())


def norm(value):
    return ''.join(char for char in unicodedata.normalize('NFKD', value).casefold() if char.isalnum())


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def authors_from(doc):
    return [' '.join(reversed(name.split(', ', 1))) for name in doc.xpath('//meta[@name="citation_author"]/@content')]


def obtain(url):
    for attempt in range(2):
        try:
            return fetch(url, 14 + 4 * attempt)
        except Exception:
            if attempt:
                raise


def secondary(aid, title, authors, prior):
    if prior:
        info = prior['openalex']
        assert norm(info['display_name']) == norm(title)
        return dict(kind='archived-openalex-title + fresh arxiv author list', url=info['id'], title=info['display_name'], doi=info['doi'], checked_on='2026-11-22')
    reference = NEW[aid][2]
    if reference.startswith('10.'):
        info = json.loads(obtain('https://api.crossref.org/works/' + reference))['message']
        names = [entry['family'] for entry in info['author']]
        published_title = info['title'][0]
        acceptable = [title, title.replace('Retrieval, and Synthesis', 'Retrieval, and Fusion')] if aid == '2402.16288' else [title]
        assert norm(published_title) in {norm(value) for value in acceptable}, (aid, published_title)
        assert norm(authors[0]).endswith(norm(names[0])), (aid, authors, names)
        return dict(kind='crossref-publisher', url='https://doi.org/' + reference, doi=reference, title=published_title, authors=names, venue=info['container-title'], publication_date=info['published'])
    if reference:
        term = {'2502.09597':'Do LLMs Recognize Your Preferences?', '2504.14225':'Know Me, Respond to Me'}[aid]
        records = json.loads(obtain('https://api2.openreview.net/notes/search?' + urlencode({'term':term, 'content':'title','limit':4})))['notes']
        rec = next(note['content'] for note in records if note['forum'] == reference)
        assert norm(rec['title']['value']) == norm(title) and norm(authors[0]) == norm(rec['authors']['value'][0]), (aid, rec)
        return dict(kind='openreview-venue', url='https://openreview.net/forum?id=' + reference, title=rec['title']['value'], authors=rec['authors']['value'], venue=rec['venue']['value'])
    work = json.loads(obtain('https://api.openalex.org/works/https://doi.org/10.48550/arxiv.' + aid))
    assert norm(work['display_name']) == norm(title), (aid, work['display_name'])
    return dict(kind='openalex-preprint', url=work['id'], title=work['display_name'], doi=work['doi'], publication_date=work['publication_date'])


def enrich_source(aid, abstract, version):
    attempts = []
    for key, url in [('alphaxiv-overview', 'https://www.alphaxiv.org/overview/' + aid + '.md'), ('alphaxiv-abs', 'https://www.alphaxiv.org/abs/' + aid + '.md')]:
        try:
            body = fetch(url, 9).decode('utf-8')
            assert len(body.strip()) > 200 and not body.lstrip().startswith('<') and 'paper not found' not in body[:160].lower()
            attempts.append([key, 'ok'])
            return key, url, attempts
        except Exception as err:
            attempts.append([key, str(err) or 'non-paper response'])
    assert shutil.which('deepxiv') is None, 'DeepXiv available; consult before abstract fallback'
    attempts.append(['deepxiv-brief', 'CLI not installed'])
    for host in ('export.arxiv.org', 'arxiv.org'):
        url = 'https://' + host + '/api/query?id_list=' + aid
        try:
            atom = ET.fromstring(fetch(url, 9)).find('{http://www.w3.org/2005/Atom}entry')
            assert atom is not None and aid in atom.findtext('{http://www.w3.org/2005/Atom}id')
            assert len(atom.findtext('{http://www.w3.org/2005/Atom}summary').strip()) > 200
            attempts.append(['arxiv-api-abstract', 'ok: ' + host]); return 'arxiv-api-abstract', url, attempts
        except Exception as err:
            attempts.append(['arxiv-api-abstract', host + ': ' + str(err)])
    assert len(abstract) > 200
    return 'arxiv-primary-html-abstract', 'https://arxiv.org/abs/' + aid + version, attempts


def excerpts(aid, version, abstract, prior):
    output = list(prior['source_excerpt']) if prior else []
    url = 'https://arxiv.org/html/' + aid + version
    try:
        doc = html.fromstring(obtain(url).decode('utf-8'))
        paragraphs = doc.xpath('//section[not(contains(@class,"bibliography"))]//p[contains(@class,"ltx_p")]')
        selected = []
        for paragraph in paragraphs:
            value = clean(paragraph.text_content())
            if len(value) < 100 or len(value) > 2100:
                continue
            heads = paragraph.xpath('ancestor::section[1]/*[self::h2 or self::h3 or self::h4][1]')
            heading = clean(heads[0].text_content()) if heads else ''
            if re.search('limitations?|ablat|discussion|conclusion|main results|evaluation results|experimental results|overall performance', heading, re.I):
                anchor = paragraph.xpath('ancestor::*[@id][1]/@id')
                selected.append({'heading': heading, 'locator': url + ('#' + anchor[0] if anchor else ''), 'passage': value})
        for condition in ['main results|overall performance|evaluation results|experimental results|ablat', 'limitations?|discussion', 'conclusion']:
            matches = [fragment for fragment in selected if re.search(condition, fragment['heading'], re.I)]
            output.extend(matches[:2])
    except Exception:
        pass
    return output or [{'locator': 'https://arxiv.org/abs/' + aid + version, 'passage': abstract}]


def process(item):
    aid, spec = item
    url = 'https://arxiv.org/abs/' + aid
    raw = obtain(url)
    doc = html.fromstring(raw.decode('utf-8'))
    def field(name):
        return doc.xpath('//meta[@name=$name]/@content', name=name)[0]
    title, authors, abstract = field('citation_title'), authors_from(doc), clean(field('citation_abstract'))
    assert field('citation_arxiv_id') == aid and authors and len(abstract) > 200
    assert norm(title) in {norm(value) for value in spec['titles']}, (aid, title, spec['titles'])
    assert date.fromisoformat(field('citation_date').replace('/', '-')) <= date(2026,11,24)
    raw_history = clean(doc.xpath('string(//div[contains(@class,"dateline")])'))
    version = (re.findall(r'v\d+', raw_history) or ['v1'])[-1]
    prior = spec['prior']
    if prior:
        assert [norm(author) for author in authors] == [norm(author) for author in prior['authors']], (aid, authors, prior['authors'])
    other = secondary(aid, title, authors, prior)
    year, venue = (prior['year'], prior['venue']) if prior else NEW[aid][:2]
    kind, source, attempts = enrich_source(aid, abstract, version)
    link = prior['venue_url'] if prior else other['url'] if NEW[aid][2] else None
    record = dict(paper_id='arxiv:'+aid, dedup_key='arxiv:'+aid, title=title, authors=authors, year=year, venue=venue, venue_url=link, source_url=url+version, arxiv_version=version, arxiv_history=raw_history, arxiv_first_date=field('citation_date'), secondary=other, abstract=abstract, source_excerpt=excerpts(aid,version,abstract,prior), primary_sha256=hashlib.sha256(raw).hexdigest(), enrichment_source=kind, enrichment_url=source, enrichment_attempts=attempts, evidence_status='READABLE_PRIMARY_EVIDENCE', verification_status='PRIMARY_ID_TITLE_AUTHORS_AND_SECOND_RECORD_MATCH', local_note_paths=[], local_pdf_path=None)
    if aid == '2611.25673':
        record['local_pdf_path'] = 'papers/'+aid+'.pdf'
    (BASE/'records').mkdir(exist_ok=True)
    dump('records/'+aid+'.json',record)
    return record


def main():
    if list(BASE.glob('shard-*.json')):
        raise SystemExit('Evidence packets already frozen; use a fresh run directory.')
    old = {paper['paper_id'].split(':')[1]:paper for packet in sorted(PRIOR.glob('shard-*.json')) for paper in load(packet)['papers']}
    assert len(old) == 15
    results = load(BASE/'discovery.json')
    hits = [row for search in results.values() for source in ('hf','openalex') for row in search[source].get('hits',[])]
    specs = {aid:{'prior':val,'titles':[val['title']]} for aid,val in old.items()}
    for aid in NEW:
        found = [row['title'] for row in hits if row['id'] == aid or str(row.get('doi','')).lower().endswith('arxiv.'+aid)]
        if aid == '2508.07664':
            found.extend(row['title'] for row in hits if row['id'].endswith('W4416273051'))
        assert found, aid
        specs[aid] = {'prior':None, 'titles':found}
    papers = []
    def cached(item):
        path = BASE / 'records' / (item[0]+'.json')
        return load(path) if path.exists() else process(item)
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {aid:pool.submit(cached,(aid,specs[aid])) for aid in sorted(specs)}
        for aid, future in futures.items():
            try:
                papers.append(future.result()); print('matched', aid, flush=True)
            except Exception as err:
                print('NOT MATCHED', aid, repr(err), flush=True)
    assert len(papers) == len(specs), 'Resolve outstanding papers before freezing'
    assert len({norm(paper['title']) for paper in papers}) == len(papers) == 27
    versions = [{'id':paper['paper_id'], 'arxiv_id':paper['paper_id'][6:], 'title':paper['title']} for paper in papers]
    dump('verify-input.json', versions)
    pdfs = []
    for path in sorted(Path('papers').glob('*.pdf')):
        reader = PdfReader(path)
        pdfs.append(dict(path=path.as_posix(), pages=len(reader.pages), sha256=hashlib.sha256(path.read_bytes()).hexdigest(), first_three_page_leads=[clean(page.extract_text())[:320] for page in reader.pages[:3]], decision='included: working-context control' if path.stem == '2611.25673' else 'excluded: general agent/search/reliability, not personal memory'))
    dump('local-pdf-screen.json', pdfs)
    for shard in range(3):
        name = f'shard-{shard+1:02d}.json'
        path = BASE / name
        assert not path.exists(), 'Evidence packet is immutable: '+name
        dump(name, {'shard_id':path.stem,'papers':papers[9*shard:9*(shard+1)]})
        path.chmod(stat.S_IREAD)


if __name__ == '__main__':
    main()
