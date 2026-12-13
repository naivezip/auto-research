import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / 'research-wiki'
RUN = ROOT / '.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24'
HEADINGS = ['One-line thesis', 'Problem / Gap', 'Method', 'Key Results', 'Assumptions', 'Limitations / Failure Modes', 'Reusable Ingredients', 'Open Questions', 'Claims', 'Connections', 'Relevance to This Project']


def text(path):
    return path.read_text(encoding='utf-8-sig')


def read(path):
    return json.loads(text(path))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def norm(value):
    return ''.join(char for char in unicodedata.normalize('NFKD', value).casefold() if char.isalnum())


def main():
    coverage = read(RUN/'coverage.json')
    assert coverage['coverage_complete'] and not coverage['uncovered_unit_ids'] and not coverage['failed_shard_ids']
    units = coverage['planned_unit_ids']
    assignments = []
    for shard in coverage['shards']:
        packet = RUN/(shard['shard_id']+'.json')
        assert shard['input_sha256'] == sha(packet)
        records = read(packet)['papers']
        assert [record['paper_id'] for record in records] == shard['assigned_unit_ids'] == shard['covered_unit_ids']
        for record in records:
            assert read(RUN/'records'/(record['paper_id'][6:]+'.json')) == record
        assignments.extend(shard['covered_unit_ids'])
    assert units == assignments == sorted(set(units)) == coverage['covered_unit_ids']
    mapping = read(RUN/'wiki-nodes.json')
    pages = sorted((WIKI/'papers').glob('*.md'))
    ideas = sorted((WIKI/'ideas').glob('*.md'))
    index = text(WIKI/'index.md')
    topic = text(WIKI/'personal-agent-memory.zh.md')
    assert set(mapping.values()) == {path.stem for path in pages} and len(mapping) == len(pages)
    assert set('arxiv:'+aid for aid in mapping) == set(units)
    assert len(re.findall(r'^\| \[[^\n]+?\]\(papers/[^)]+\.md\) ·',topic,re.M)) == len(pages)
    assert len(ideas) == coverage['prior_idea_pages'] == 4
    assert not list((WIKI/'claims').glob('*.md')) and not list((WIKI/'experiments').glob('*.md'))
    count_sections = 0
    for aid, slug in mapping.items():
        path = WIKI/'papers'/(slug+'.md')
        page = text(path)
        record = read(RUN/'records'/(aid+'.json'))
        meta = page.split('---\n',2)[1]
        field = lambda name: re.search('^'+name+r': (.+)$',meta,re.M)[1]
        assert field('node_id') == 'paper:'+slug and f'`paper:{slug}`' in index
        assert norm(json.loads(field('title'))) == norm(record['title']) and int(field('year')) == record['year']
        assert [norm(name) for name in json.loads(field('authors'))] == [norm(name) for name in record['authors']]
        assert re.search(r'^  arxiv: "'+re.escape(aid)+'"$',meta,re.M)
        assert record['authors'] and len(record['abstract']) > 200 and record['secondary']['title']
        assert all(page.count('## '+name+'\n') == 1 for name in HEADINGS)
        assert not re.search(r'^_TODO',page,re.M)
        for heading in HEADINGS:
            content = page.split('## '+heading+'\n',1)[1].split('\n## ',1)[0].strip()
            assert content, (slug, heading)
        assert '_No claims tracked yet — populate via /proof-checker._' in page
        if '## Abstract (original)\n' in page:
            assert page.split('## Abstract (original)\n',1)[1].strip() == '> '+record['abstract']
        assert f'(papers/{slug}.md)' in topic
        count_sections += len(HEADINGS)-1
    edges = [json.loads(line) for line in text(WIKI/'graph/edges.jsonl').splitlines() if line.strip()]
    assert len(edges) == len({(edge['from'],edge['to'],edge['type']) for edge in edges})
    gaps = re.findall(r'^- \*\*(G\d+)：',text(WIKI/'gap_map.md'),re.M)
    assert gaps[:3] == coverage['prior_gap_ids'] and gaps == ['G'+str(num) for num in range(1,8)]
    nodes = {'paper:'+page.stem for page in pages} | {'idea:'+page.stem for page in ideas} | {'gap:'+gap for gap in gaps}
    linked = set()
    for edge in edges:
        source, target, kind = edge['from'], edge['to'], edge['type']
        assert source in nodes and target in nodes
        assert (source.split(':')[0],target.split(':')[0],kind) in {('idea','paper','inspired_by'),('idea','gap','addresses_gap'),('paper','paper','extends'),('paper','gap','addresses_gap')}
        if source.startswith('paper:'):
            assert 'https://' in edge['evidence']
        linked.update([source,target])
    assert linked == nodes and not (WIKI/'graph/quarantine.log').exists()
    pack = text(WIKI/'query_pack.md')
    assert len(pack) <= 8000 and all(f'**{gap}：' in pack for gap in gaps) and '## Project Direction' in pack
    assert f'Key Papers ({len(pages)} total)' in pack and f'Recent Relationships ({len(edges)} total)' in pack
    documents = [ROOT/'LIT_LANDSCAPE.md',ROOT/'RESEARCH_BRIEF.md',ROOT/'MANIFEST.md',WIKI/'gap_map.md',WIKI/'personal-agent-memory.zh.md',WIKI/'agent-memory.zh.md',WIKI/'query_pack.md',*pages]
    for document in documents:
        for dest in re.findall(r'\[[^\]\n]*\]\(([^)\n]+)\)',text(document)):
            if dest.startswith(('https://','http://','#')):
                continue
            assert (document.parent/dest.split('#')[0]).exists(), (document.name,dest)
    local_pdfs = read(RUN/'local-pdf-screen.json')
    assert all(sha(ROOT/row['path']) == row['sha256'] for row in local_pdfs)
    archive = ROOT/'LIT_LANDSCAPE.llm-agents.2026-11-22.md'
    assert sha(archive) == '17ae7ce4524d6480a11b2c502eb9131d21424bf751aacfe07e47b44eb77ab7e6'
    section_logs = re.findall(r'wiki-enrich: enriched paper:(\S+) .*?\(filled (\d+)/10 sections;',text(WIKI/'log.md'))
    assert set(mapping.values()) == {slug for slug,_ in section_logs} and len(section_logs) == len(pages)
    counts = Counter(edge['type'] for edge in edges)
    official = read(RUN/'verify-individual.json')
    doi_results = read(RUN/'verify-doi.json')
    cli_verified = {row['paper_id'] for row in official if row.get('paper',{}).get('status')=='verified'} | {row['id'] for row in doi_results['papers'] if row['status']=='verified'}
    results = dict(scope='Stage-1 snapshot, 2026-11-24; identity and structural checks, not empirical replication',verified_primary_records=len(units),individual_cli_verified_unique=len(cli_verified),all_fillable_sections=count_sections,newly_filled_sections=sum(int(count) for _,count in section_logs),paper_pages=len(pages),new_paper_pages=len(pages)-coverage['paper_pages_at_start'],topic_pages_maintained=2,historical_idea_pages=len(ideas),new_ideas=0,experiments=0,claims=0,edges=len(edges),new_edges=len(edges)-coverage['prior_edges'],edge_types=dict(counts),gaps=gaps,dangling_endpoints=0,duplicate_edges=0,orphan_nodes=0,remaining_paper_todo_markers=0,query_pack_chars=len(pack),original_landscape_sha256=sha(archive),screened_local_pdfs=len(local_pdfs),validation='PASS')
    print(json.dumps(results,ensure_ascii=False,indent=2))
    if '--write-receipt' in sys.argv:
        (RUN/'wiki-check.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
