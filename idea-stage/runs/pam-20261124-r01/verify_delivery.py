"""Read-only, offline integration check for pam-20261124-r01; stdout is one JSON receipt."""

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path, PureWindowsPath
from urllib.parse import unquote, urlsplit
from uuid import UUID


PROJECT = Path(__file__).resolve().parents[3]
RUN = 'pam-20261124-r01'
WORK = f'idea-stage/runs/{RUN}'
INPUT = WORK + '/inputs'
REPORT = 'idea-stage/IDEA_REPORT.md'
SNAPSHOT = 'idea-stage/IDEA_REPORT_20261124_162919.md'
ARCHIVE = 'idea-stage/IDEA_REPORT_20261122_135802.md'
STAGE1 = '.aris/verify-papers/research-lit-evidence/personal-agent-memory-2026-11-24'
TRACE_RUN = '2026-11-24_run01'
ENTRY_SHA = '565f11c91ea10e54fcd6698df3d81d4005a2b853de0c7e40882f940f57a4fe07'
ROOT_THREAD = '01a20ca9-b0e3-7dc3-9549-5a6a23036526'
NEW = {f'idea:{RUN}-n{number:02d}' for number in range(1, 9)}
GAPS = {f'gap:G{number}' for number in range(1, 8)}
PHASES = {
    'research-lit': REPORT + '#literature-landscape',
    'idea-creator': REPORT + '#ranked-ideas',
    'novelty-check': REPORT + '#novelty-verification',
    'research-review': REPORT + '#external-critical-review',
    'research-refine-pipeline': 'refine-logs/FINAL_PROPOSAL.md',
}
REVIEWS = ('novelty-check', 'research-review')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def text(path):
    return path.read_text(encoding='utf-8-sig')


def load(path):
    return json.loads(text(path))


def records(path):
    return [json.loads(line) for line in text(path).splitlines() if line.strip()]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def local(root, base, name):
    foreign = PureWindowsPath(name)
    need(not foreign.drive and not foreign.root and not Path(name).is_absolute(), f'not a relative path: {name}')
    target = (base / name).resolve()
    need(target.is_relative_to(root), f'path leaves project: {name}')
    return target


def frozen_inputs(root):
    entry = root / INPUT / 'at-entry.json'
    need(sha(entry.read_bytes()) == ENTRY_SHA, 'entry manifest fingerprint changed')
    hashes = {item['path']: item['sha256'] for item in load(entry)}
    ideas = {name for name in hashes if name.startswith('research-wiki/ideas/')}
    snapshots = {'research-wiki/' + name for name in ('index.md', 'query_pack.md', 'graph/edges.jsonl', 'gap_map.md')}
    changing = snapshots - {'research-wiki/gap_map.md'}
    need(len(ideas) == 4 and set(hashes) == ideas | snapshots | {ARCHIVE, 'LIT_LANDSCAPE.md', 'RESEARCH_BRIEF.md'}, 'unexpected entry inventory')
    for name in sorted(set(hashes) - changing):
        need(sha(local(root, root, name).read_bytes()) == hashes[name], f'protected file changed: {name}')
    for name in snapshots:
        need(sha((root / INPUT / Path(name).name).read_bytes()) == hashes[name], f'entry copy changed: {name}')
    receipt = load(root / INPUT / 'stage1-recheck.json')
    need(receipt == load(root / STAGE1 / 'wiki-check.json'), 'entry recheck differs from stage-1 receipt')
    need((receipt['validation'], receipt['historical_idea_pages'], receipt['paper_pages'], receipt['edges'], receipt['experiments'], receipt['claims']) == ('PASS', 4, 27, 53, 0, 0), 'unexpected stage-1 baseline')
    need(sha((root / 'LIT_LANDSCAPE.llm-agents.2026-11-22.md').read_bytes()) == receipt['original_landscape_sha256'], 'previous landscape changed')
    return {'protected_entry_files': len(hashes) - len(changing), 'historical_ideas': len(ideas), 'entry_copies': len(snapshots)}


def frontmatter(path):
    lines = text(path).splitlines()
    need(lines and lines[0] == '---' and '---' in lines[1:], f'missing frontmatter: {path.name}')
    fields = {}
    for line in lines[1:lines.index('---', 1)]:
        match = re.fullmatch(r'([a-z_]+):\s*(.*)', line)
        if match:
            key, value = match.groups()
            need(key not in fields, f'duplicate frontmatter field {path.name}:{key}')
            fields[key] = json.loads(value) if value.startswith(('"', '[')) else value
    return fields


def declarations(root, kind):
    result = {}
    for page in sorted((root / 'research-wiki' / (kind + 's')).glob('*.md')):
        fields = frontmatter(page)
        node = kind + ':' + page.stem
        need(fields.get('type') == kind and fields.get('node_id') == node, f'page/identity mismatch: {page.name}')
        result[node] = fields
    return result


def indexed_nodes(index, kind):
    return re.findall(r'^- `(' + kind + r':[^`]+)` — ', index, re.M)


def wiki(root):
    directory = root / 'research-wiki'
    papers, ideas = declarations(root, 'paper'), declarations(root, 'idea')
    old_index = text(root / INPUT / 'index.md')
    old_ideas = set(indexed_nodes(old_index, 'idea'))
    need(len(old_ideas) == 4 and set(ideas) == old_ideas | NEW, 'expected exactly 4 historical and 8 run-specific idea IDs')
    need(len(papers) == 27 and set(indexed_nodes(old_index, 'paper')) == set(papers), 'stage-1 paper inventory changed')
    for folder in ('experiments', 'claims'):
        need((directory / folder).is_dir() and not any((directory / folder).rglob('*.md')), f'{folder}: expected existing directory with zero wiki pages')
    gaps = re.findall(r'^- \*\*(G\d+)：', text(directory / 'gap_map.md'), re.M)
    need(Counter('gap:' + gap for gap in gaps) == Counter(GAPS), 'gap declarations are not exactly G1–G7')
    nodes = set(ideas) | set(papers) | GAPS
    original = records(root / INPUT / 'edges.jsonl')
    edges = records(directory / 'graph/edges.jsonl')
    key = lambda edge: (edge['from'], edge['type'], edge['to'])
    graph = {key(edge): edge for edge in edges}
    need(len(original) == len({key(edge) for edge in original}) == 53, 'invalid baseline edges')
    need(len(edges) == len(graph), 'duplicate graph triple')
    baseline_rows = Counter((root / INPUT / 'edges.jsonl').read_bytes().splitlines())
    need(not baseline_rows - Counter((directory / 'graph/edges.jsonl').read_bytes().splitlines()), 'historical graph record text changed or disappeared')
    for edge in original:
        need(graph.get(key(edge)) == edge, f'historical edge removed or changed: {key(edge)}')
    for source, relation, target in graph:
        need(source in nodes and target in nodes, f'dangling edge: {source} --{relation}--> {target}')
    expected_new = set()
    mapping = load(root / WORK / 'wiki-map.json')
    declared = {'idea:' + RUN + '-' + row['id'].lower(): row for row in mapping['ideas']}
    need(mapping['run_id'] == RUN and len(mapping['ideas']) == len(declared) == 8 and set(declared) == NEW, 'wrong run wiki map')
    for node in sorted(NEW):
        page, row = ideas[node], declared[node]
        need(page.get('outcome') == 'pending', f'{node}: frontmatter outcome is not pending')
        for field, map_key, relation, prefix, targets in [('based_on', 'papers', 'inspired_by', 'paper:', papers), ('target_gaps', 'gaps', 'addresses_gap', 'gap:', GAPS)]:
            values = page.get(field)
            need(isinstance(values, list) and values and len(values) == len(set(values)) and set(values) <= set(targets), f'{node}: invalid {field}')
            need(Counter(values) == Counter(prefix + item for item in row[map_key]), f'{node}: {field} disagrees with wiki-map')
            expected_new.update((node, relation, target) for target in values)
    need(graph.keys() - {key(edge) for edge in original} == expected_new, 'graph delta differs from frontmatter relationships')
    need(len(expected_new) == 26 and len(edges) == 79, 'this delivery expects 26 new edges, 79 in all')
    need({target for _, relation, target in expected_new if relation == 'addresses_gap'} == GAPS, 'new ideas do not cover all seven gaps')
    index, pack = text(directory / 'index.md'), text(directory / 'query_pack.md')
    for kind, pages in [('paper', papers), ('idea', ideas)]:
        need(f'## {kind.capitalize()}s ({len(pages)})\n' in index and Counter(indexed_nodes(index, kind)) == Counter(pages.keys()), f'stale {kind} index')
    recent = '\n'.join(f"  {edge['from']} --{edge['type']}--> {edge['to']}" for edge in edges[-20:])[:900]
    need(len(pack) <= 8000 and f'## Key Papers ({len(papers)} total)' in pack and all(f'**{gap}：' in pack for gap in gaps), 'query pack lost stage-1 inputs')
    need(f'## Recent Relationships ({len(edges)} total)\n{recent}\n' in pack and pack != text(root / INPUT / 'query_pack.md'), 'query pack lacks the current truncated graph projection')
    return {'papers': len(papers), 'ideas': len(ideas), 'new_pending': len(NEW), 'gaps': len(GAPS), 'edges': len(edges), 'historical_edges_preserved': len(original), 'wiki_experiments': 0, 'wiki_claims': 0}


class Html(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.anchors, self.links, self.meta = set(), [], defaultdict(list)
        self.feed(content)
        self.close()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        for field in ('id', 'name') if tag == 'a' else ('id',):
            if values.get(field):
                self.anchors.add(values[field])
        for field in ('href', 'src'):
            if values.get(field) is not None:
                self.links.append(values[field])
        if tag == 'meta' and values.get('name'):
            self.meta[values['name']].append(values.get('content'))


def markdown_body(content):
    result, fence = [], ''
    for line in content.splitlines():
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})', line)
        if marker and not fence:
            fence = marker[1]
        elif fence and re.fullmatch(r' {0,3}' + fence[0] + '{' + str(len(fence)) + r',}\s*', line):
            fence = ''
        elif not fence:
            result.append(line)
    return '\n'.join(result)


def headings(content):
    lines = content.splitlines()
    sections = {}
    for index, line in enumerate(lines):
        match = re.fullmatch(r' {0,3}#{1,6}\s+(.+?)\s*#*\s*', line)
        if match:
            slug = re.sub(r'[\s-]+', '-', re.sub(r'[^\w\s-]', '', match[1].lower())).strip('-')
            unique = slug
            count = 1
            while unique in sections:
                unique = f'{slug}-{count}'
                count += 1
            sections[unique] = index
    return sections


@lru_cache(maxsize=None)
def document(path):
    content = text(path)
    if path.suffix.lower() in ('.htm', '.html'):
        html = Html(content)
        return html.anchors, html.links, html.meta
    content = markdown_body(content)
    visible = re.sub(r'(`+)([^\n]*?)\1', '', content)
    html = Html(visible)
    dest = r'(?:<([^>\n]+)>|((?:\\.|[^()\s\\]|\([^()\s]*\))+))'
    inline = re.compile(r'(?<!\\)\]\(\s*' + dest + r'''(?:\s+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?\s*\)''')
    definitions = re.compile(r'^ {0,3}\[[^\]\n]+\]:[ \t]*' + dest, re.M)
    links = [match[1] or match[2] for pattern in (inline, definitions) for match in pattern.finditer(visible)]
    return html.anchors | headings(content).keys(), links + html.links, html.meta


def local_links(root, path):
    count = 0
    for value in document(path)[1]:
        url = urlsplit(value)
        if url.scheme in ('http', 'https', 'mailto', 'tel', 'ftp') or (not url.scheme and url.netloc):
            continue
        need(not url.scheme and not url.netloc, f'{path.name}: non-relative local URL {value}')
        target = local(root, path.parent, unquote(url.path)) if url.path else path
        need(target.exists(), f'{path.name}: missing target {value}')
        fragment = unquote(url.fragment)
        if fragment and target.suffix.lower() in ('.md', '.html', '.htm'):
            need(fragment in document(target)[0], f'{path.name}: missing anchor {value}')
        count += 1
    return count


def report(root):
    source, snapshot = root / REPORT, root / SNAPSHOT
    raw = source.read_bytes()
    need(raw == snapshot.read_bytes() and RUN in text(source), 'latest and run report are not identical or run-scoped')
    html = source.with_suffix('.html')
    meta = document(html)[2]
    renderer_sha = sha(source.read_text(encoding='utf-8').encode('utf-8'))
    need(meta['aris:source-sha256'] == [renderer_sha], 'HTML source hash does not match renderer-normalized canonical Markdown')
    need(len(meta['aris:source-path']) == 1 and (meta['aris:source-path'][0] or '').replace('\\', '/') in (REPORT, source.name), 'HTML does not identify canonical source')
    return {'raw_sha256': sha(raw), 'render_source_sha256': renderer_sha, 'markdown_local_links': local_links(root, source), 'html_local_links': local_links(root, html)}


def deliverables(root):
    directory = root / 'refine-logs'
    files = [directory / (name + '.md') for name in ('FINAL_PROPOSAL', 'EXPERIMENT_PLAN', 'EXPERIMENT_TRACKER', 'REVIEW_SUMMARY', 'REFINEMENT_REPORT', 'PIPELINE_SUMMARY', 'score-history', 'round-0-initial-proposal')]
    files.extend([root / 'idea-stage/docs/research_contract.md', root / 'MANIFEST.md'])
    state = load(directory / 'REFINE_STATE.json')
    rounds = state['round']
    need(state.get('phase') == 'done' and state.get('status') == 'completed' and type(rounds) is int and 1 <= rounds <= 5, 'incomplete refinement state')
    files.extend(directory / f'round-{number}-review.md' for number in range(1, rounds + 1))
    files.extend(directory / f'round-{number}-refinement.md' for number in range(1, rounds))
    for path in files:
        need(path.is_file() and text(path).strip(), f'missing or empty deliverable: {path.relative_to(root).as_posix()}')
    return {'required_files': len(files) + 1, 'recorded_refine_rounds': rounds}


def phase_state(root):
    return load(root / '.aris/runs' / (RUN + '.json'))


def gate(root):
    state = phase_state(root)
    need(state['run_id'] == RUN and state['policy']['provisional_advances'] is True and state.get('created') and state.get('updated'), 'wrong or incomplete run header/provisional policy')
    need([phase['phase'] for phase in state['phases']] == list(PHASES), 'wrong ordered phase inventory')
    source = markdown_body(text(root / REPORT))
    lines, sections = source.splitlines(), headings(source)
    for phase in state['phases']:
        name = phase['phase']
        need(phase['status'] == ('provisional' if name in REVIEWS else 'done'), f'{name}: non-terminal or wrong acceptance class: {phase["status"]}')
        need(phase['executor_model'] == state['executor_model'] and phase['executor_family'] == state['executor_family'], f'{name}: executor mismatch')
        need(phase.get('updated') and phase.get('artifact') == PHASES[name], f'{name}: artifact or timestamp missing')
        relative, _, anchor = phase['artifact'].partition('#')
        need((root / relative).is_file(), f'{name}: missing {relative}')
        if anchor:
            need(anchor in sections, f'{name}: missing #{anchor}')
            start = sections[anchor]
            stop = min((index for index in sections.values() if index > start), default=len(lines))
            need(any(line.strip() for line in lines[start + 1:stop]), f'{name}: empty #{anchor}')
    result = state['gates'].get('idea-discovery-evidence', {})
    need(result.get('verdict') == 'PASS' and result.get('reasons') == [] and result.get('updated'), 'absent or blocked persisted idea-discovery evidence gate')
    gate_text = re.findall(r'<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:START -->(.*?)<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:END -->', source, re.S)
    need(len(gate_text) == 1 and re.findall(r'^\*\*Status:\*\* (\S+)\s*$', gate_text[0], re.M) == ['PASS'], 'canonical report has no matching PASS gate block')
    return {'recorded_gate': 'PASS', 'phases': len(state['phases'])}


def unique_uuid(value):
    return isinstance(value, str) and str(UUID(value)) == value


def review(root, name):
    state = phase_state(root)
    phase, = (row for row in state['phases'] if row['phase'] == name)
    verdict_id = phase.get('verdict_id')
    need(unique_uuid(verdict_id), f'{name}: missing or invalid verdict_id (must be the actual turn UUID)')
    base = root / '.aris/traces' / name / TRACE_RUN
    trace_run = load(base / 'run.meta.json')
    need((trace_run['skill'], trace_run['workflow_run_id'], trace_run['run_id'], trace_run['root_thread']) == (name, RUN, TRACE_RUN, ROOT_THREAD), f'{name}: wrong trace run')
    selections = [(path, meta) for path in base.glob('*.meta.json') if path.name != 'run.meta.json' and (meta := load(path)).get('turn_id') == verdict_id]
    need(len(selections) == 1, f'{name}: verdict_id does not identify exactly one trace turn')
    path, meta = selections[0]
    request = load(path.with_name(path.name.replace('.meta.json', '.request.json')))
    response = path.with_name(path.name.replace('.meta.json', '.response.md')).read_bytes()
    for key, value in meta.items():
        if key not in ('evidence', 'timestamp', 'dispatched_at', 'duration_ms'):
            need(request[key] == value, f'{name}: request/trace mismatch for {key}')
    need(request['timestamp'] == meta['dispatched_at'] <= meta['timestamp'], f'{name}: timestamps inconsistent')
    need(response.strip() and sha(response) == meta['response_sha256'] and sha(request['prompt'].encode('utf-8')) == meta['prompt_sha256'] and request['native_request']['message'] == request['prompt'], f'{name}: missing response or prompt/response digest mismatch')
    evidence, thread = meta['evidence'], meta['thread_id']
    need(unique_uuid(thread) and thread == meta['agent_id'] == evidence['child_thread'] and verdict_id == evidence['turn_id'] and len({ROOT_THREAD, thread, verdict_id}) == 3, f'{name}: thread/turn evidence mismatch')
    need(unique_uuid(meta['parent_turn_id']) and ROOT_THREAD == meta['parent_thread_id'] == evidence['root_thread'] and meta['parent_call_id'] == evidence['tool_call_id'] and evidence['host_context_source'] == 'turn_context.model, turn_context.effort', f'{name}: parent identity or host context mismatch')
    expected = {'skill': name, 'role': 'reviewer', 'status': 'ok', 'backend': 'codex', 'root_spawn_fork_turns': 'none', 'reviewer_model_source': 'host-session-event', 'agent_model_source': 'child_turn_context', 'effort_source': 'child_turn_context', 'executor_model_source': 'parent_turn_context', 'completion_signal': 'event_msg.task_complete', 'response_source': 'task_complete.last_agent_message == response_item.message[phase=final_answer]', 'skill_gate_source': 'executor-explicit', 'acceptance_status': 'provisional', 'review_independence': 'same-family'}
    for key, value in expected.items():
        need(meta.get(key) == value, f'{name}: incorrect trace {key}')
    need(all(meta.get(key) is True for key in ('review_completed', 'review_scope_complete', 'review_positive')) and evidence.get('final_crosschecked') is True and str(meta.get('verdict') or '').strip(), f'{name}: missing positive completed in-scope verdict')
    need(meta.get('independence_verified') is False and meta.get('provider_attestation') is False, f'{name}: trace overstates identity assurance')
    reviewer, executor = meta['reported_reviewer_model'], meta['executor_model']
    need(reviewer == meta['reported_model'] == meta['reviewer_model'] == phase['reviewer'] and executor == phase['executor_model'] == state['executor_model'] == trace_run['executor_model'], f'{name}: actual model mismatch')
    need(all(re.fullmatch(r'(?:[a-z0-9.-]+/)?gpt-[a-z0-9.-]+', model) for model in (reviewer, executor)) and phase['reviewer_family'] == phase['executor_family'] == state['executor_family'] == trace_run['executor_family'] == meta['executor_family'] == meta['model_family'] == 'openai', f'{name}: not the recorded OpenAI same-family review')
    need(phase['status'] == phase['acceptance_status'] == 'provisional' and phase['review_independence'] == 'same-family', f'{name}: dishonest phase classification')
    route = meta['route']
    route_path = local(root, root, route['path'])
    need(route_path.parent == root / WORK / 'routes' and sha(route_path.read_bytes()) == route['sha256'], f'{name}: route fingerprint mismatch')
    settings = load(route_path)
    need(all(route[key] == settings[key] for key in ('backend', 'transport', 'model', 'effort')) and (route['backend'], route['transport']) == ('codex', 'native') and route['model'] == meta['requested_reviewer_model'] and route['effort'] == meta['requested_effort'] and meta.get('effort'), f'{name}: route mismatch or unreported effort')
    refs = meta['files_referenced']
    need(isinstance(refs, list) and refs and len(set(refs)) == len(refs) and all(local(root, root, ref).is_file() for ref in refs), f'{name}: source scope missing, duplicate or dangling')
    if name == 'novelty-check':
        need(WORK + '/candidates.md' in refs and any(ref.startswith(WORK + '/search/') for ref in refs), f'{name}: no frozen candidates/search sources in scope')
    else:
        need({REPORT, WORK + '/critical-brief.md', WORK + '/critical-revision.md'}.intersection(refs), f'{name}: no run-specific critical brief, revision or report in scope')
    relative = path.relative_to(root).as_posix()
    events = [row for row in records(root / '.aris/meta/events.jsonl') if row.get('workflow_run_id') == RUN and row.get('trace_meta') == relative]
    need(len(events) == 1 and events[0].get('event') == 'review_trace' and events[0].get('review_positive') is True and all(events[0].get(key) == meta[key] for key in ('skill', 'purpose', 'role', 'agent_path', 'agent_id', 'turn_id', 'parent_call_id', 'status', 'verdict', 'acceptance_status')), f'{name}: missing or contradictory trace event')
    return {'thread_id': thread, 'turn_id': verdict_id, 'actual_reviewer': reviewer, 'family': 'openai', 'acceptance': 'same-family/provisional', 'source_files': len(refs), 'trace': relative}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=PROJECT, help='project root (default: derived from this script)')
    root = parser.parse_args().root.resolve()
    checks, errors = {}, {}
    tasks = {'entry': frozen_inputs, 'wiki': wiki, 'report': report, 'deliverables': deliverables, 'run_state': gate}
    tasks.update({name: (lambda base, stage=name: review(base, stage)) for name in REVIEWS})
    for name, task in tasks.items():
        try:
            checks[name] = task(root)
        except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as error:
            errors[name] = str(error)
    if all(name in checks for name in REVIEWS) and len({checks[name]['thread_id'] for name in REVIEWS}) != len(REVIEWS):
        errors['review_threads'] = 'required reviews reused the same thread'
    result = {'run_id': RUN, 'status': 'FAIL' if errors else 'PASS', 'scope': 'offline artifact consistency; not semantic review, empirical validation or provider attestation', 'checks': checks, 'errors': errors}
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8'))
    return int(bool(errors))


if __name__ == '__main__':
    raise SystemExit(main())
