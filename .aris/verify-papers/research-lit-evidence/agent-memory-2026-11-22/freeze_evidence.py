import hashlib
import json
import re
import stat
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from lxml import html


ROOT = Path(__file__).resolve().parent
RECORDS = [
    ('2304.03442', 'W4387835442', 2023, 'UIST 2023', 'https://doi.org/10.1145/3586183.3606763'),
    ('2305.16291', 'W4378505261', 2024, 'TMLR 2024', 'https://openreview.net/forum?id=ehfRiF0R3a'),
    ('2310.08560', 'W4387636003', 2023, 'arXiv 预印本', ''),
    ('2402.17753', 'W4402684150', 2024, 'ACL 2024', 'https://aclanthology.org/2024.acl-long.747/'),
    ('2410.10813', 'W4403571340', 2025, 'ICLR 2025', 'https://iclr.cc/virtual/2025/poster/28290'),
    ('2502.12110', 'W4407759090', 2025, 'NeurIPS 2025', 'https://neurips.cc/virtual/2025/poster/119020'),
    ('2504.19413', 'W4415428439', 2025, 'ECAI 2025', 'https://doi.org/10.3233/FAIA251160'),
    ('2507.05257', 'W4415971869', 2026, 'ICLR 2026', 'https://iclr.cc/virtual/2026/poster/10010781'),
    ('2601.01885', 'W7166825402', 2026, 'ACL 2026', 'https://aclanthology.org/2026.acl-long.981/'),
    ('2602.16313', 'W7130567193', 2026, 'ICML 2026', 'https://icml.cc/virtual/2026/poster/64842'),
    ('2605.12493', 'W7161017814', 2026, 'arXiv 版本；SCALE@ICML 2026 工作坊有对应版本', 'https://openreview.net/forum?id=WUU5KTwCq5'),
    ('2606.23127', 'W7165652918', 2026, 'arXiv 预印本', ''),
    ('2610.18052', 'W7221750226', 2026, 'arXiv 预印本', ''),
    ('2611.25673', 'W7237161028', 2026, 'arXiv 预印本', ''),
    ('2611.26361', 'W7237244485', 2026, 'arXiv 预印本；作者自报 IAAI 2027 口头录用', ''),
]
TABLES = {
    '2504.19413': ('https://arxiv.org/html/2504.19413', 'S4.T2', ['Full-context', 'OpenAI', 'Mem0']),
    '2602.16313': ('https://arxiv.org/html/2602.16313', 'S4.T3', ['Mem0 ', 'Text-Embedding-3-Small']),
    '2611.25673': ('https://arxiv.org/html/2611.25673v1', 'S3.T2', ['Claude Opus 5 (Max)']),
}


def get(url, **kwargs):
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=14, **kwargs)
            response.raise_for_status()
            return response
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2 + 2 * attempt)


def normalized(value):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKC', value).lower())


def flatten(node):
    return ' '.join(node.text_content().split())


def record(spec):
    identifier, oa_id, year, venue, publication_url = spec
    url = 'https://arxiv.org/abs/' + identifier
    page = html.fromstring(get(url).content.decode('utf-8'))
    def field(name):
        return page.xpath('//meta[@name=$name]/@content', name=name)
    title = field('citation_title')[0]
    abstract = field('citation_abstract')[0]
    assert field('citation_arxiv_id') == [identifier] and len(abstract) > 200
    authors = [' '.join(reversed(name.split(', ', 1))) for name in field('citation_author')]
    assert authors
    oa = get('https://api.openalex.org/works/' + oa_id, params={'select': 'id,display_name,doi,publication_year'}).json()
    assert normalized(title) == normalized(oa['display_name']), (title, oa['display_name'])
    extras = []
    if identifier in TABLES:
        table_url, anchor, prefixes = TABLES[identifier]
        paper = html.fromstring(get(table_url).content.decode('utf-8'))
        table = paper.xpath('//*[@id=$anchor]', anchor=anchor)[0]
        rows = [flatten(row) for row in table.xpath('.//tr')]
        selected = [row for row in rows if any(row.startswith(prefix) for prefix in prefixes)]
        assert all(any(row.startswith(prefix) for row in selected) for prefix in prefixes)
        extras.append({'locator': table_url + '#' + anchor, 'caption': ' '.join(table.xpath('string(./figcaption)').split()), 'rows': selected})
        if identifier == '2611.25673':
            protocol = [flatten(para) for para in paper.xpath('//*[@id="S3.SS1"]//p') if 'character-level' in flatten(para) and 'three independent' in flatten(para)]
            assert protocol
            extras.append({'locator': table_url + '#S3.SS1', 'passage': protocol[0]})
    stages = [flatten(node) for node in page.xpath('//div[contains(@class,"dateline")]')]
    s2 = {}
    if identifier == '2304.03442':
        endpoint = 'https://api.semanticscholar.org/graph/v1/paper/DOI:10.1145/3586183.3606763'
        s2 = get(endpoint, params={'fields': 'title,year,venue,externalIds'}).json()
        assert s2['externalIds']['ArXiv'] == identifier and normalized(s2['title']) == normalized(title)
    return {'paper_id': 'arxiv:' + identifier, 'title': title, 'authors': authors, 'year': year, 'venue': venue,
            'version_history': stages, 'primary_url': url, 'venue_url': publication_url or None,
            'openalex': oa, 's2': s2 or None, 'source_channels': ['web', 'openalex'] + (['semantic-scholar'] if s2 else []),
            'verification_status': 'ARXIV_ID_AND_OPENALEX_TITLE_MATCHED', 'abstract': abstract,
            'source_excerpt': extras or [{'locator': url, 'passage': re.split(r'(?<=[.!?])\s+', abstract)[-2:]}],
            'local_pdf_path': None, 'local_note_paths': [], 'evidence_status': 'READABLE_PRIMARY_EVIDENCE'}


if __name__ == '__main__':
    targets = [ROOT / f'shard-{idx:02d}.json' for idx in range(1, 4)]
    if any(target.exists() for target in targets):
        raise SystemExit('An evidence packet already exists; refusing to overwrite the freeze.')
    with ThreadPoolExecutor(max_workers=2) as pool:
        records = sorted(pool.map(record, RECORDS), key=lambda item: item['paper_id'])
    assert len(records) == len({item['paper_id'] for item in records}) == 15
    assert len({normalized(item['title']) for item in records}) == 15
    for index, target in enumerate(targets):
        batch = records[index * 5:(index + 1) * 5]
        payload = {'shard_id': target.stem, 'papers': batch}
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        target.chmod(stat.S_IREAD)
        print(target.stem, [item['paper_id'] for item in batch], hashlib.sha256(target.read_bytes()).hexdigest())
