import argparse
import hashlib
import json
import re
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from uuid import UUID


PROJECT = Path(__file__).resolve().parents[3]
PAM_RUN = Path(__file__).resolve().parent.name
ROOT = '01a20ca9-b0e3-7dc3-9549-5a6a23036526'
DAY = '2026-11-24'
RUN = DAY + '_run01'
LOGS = Path.home() / '.codex' / 'sessions' / '2026' / '11' / '24'
TRACES = PROJECT / '.aris' / 'traces'
EVENTS = PROJECT / '.aris' / 'meta' / 'events.jsonl'
ROUTES = Path(__file__).resolve().parent / 'routes'


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def log_file(thread):
    require(str(UUID(thread)) == thread, 'Invalid thread UUID')
    matches = list(LOGS.glob('rollout-' + DAY + 'T*-' + thread + '.jsonl'))
    require(len(matches) == 1, 'No unique rollout for the selected thread on this date')
    require(matches[0].resolve().parent == LOGS.resolve(), 'Rollout escapes the session date')
    return matches[0]


def rows(thread, markers):
    with log_file(thread).open('rb') as stream:
        for line in stream:
            if not line.endswith(b'\n') or not any(marker in line for marker in markers):
                continue
            row = json.loads(line)
            yield row['timestamp'], row['type'], row['payload']


def agent_path(value):
    require(re.fullmatch(r'(?:/root/)?[a-z0-9_]+', value), 'Only a direct named root child is allowed')
    return '/root/' + value.removeprefix('/root/')


def parent_calls(agent):
    calls = []
    by_id = {}
    activity = {}
    executor = None
    matched_root = False
    for stamp, kind, data in rows(ROOT, (b'"session_meta"', b'"turn_context"', b'"function_call"', b'"function_call_output"', b'"SubAgentActivity"')):
        if kind == 'session_meta':
            require(data['id'] == ROOT, 'Root rollout identity mismatch')
            matched_root = True
        elif kind == 'turn_context':
            executor = {key: data.get(key) for key in ('model', 'effort', 'turn_id')}
        elif kind == 'response_item' and data.get('type') == 'function_call' and data.get('namespace') == 'collaboration' and data.get('name') in ('spawn_agent', 'followup_task', 'send_input'):
            args = json.loads(data['arguments'])
            name = args.get('task_name') or args.get('target')
            if name not in (agent, agent.rsplit('/', 1)[1]):
                continue
            require(executor is not None, 'Missing parent turn context')
            call = dict(stamp=stamp, tool=data['name'], call_id=data['call_id'], args=args, executor=executor)
            calls.append(call)
            by_id[call['call_id']] = call
        elif kind == 'response_item' and data.get('type') == 'function_call_output' and data.get('call_id') in by_id:
            call = by_id[data['call_id']]
            call['result'] = data['output']
            call['result_time'] = stamp
        elif kind == 'event_msg' and data.get('type') == 'item_completed':
            item = data.get('item', {})
            if item.get('type') == 'SubAgentActivity' and item.get('agent_path') == agent and item.get('kind') == 'started':
                activity[item['id']] = item['agent_thread_id']
    require(matched_root and calls, 'No matching parent call found')
    for call in calls:
        call['thread'] = activity.get(call['call_id'])
    return calls


def child_turns(thread, agent):
    turns = []
    active = None
    matched_child = False
    for stamp, kind, data in rows(thread, (b'"session_meta"', b'"turn_context"', b'"task_started"', b'"task_complete"', b'"type":"agent_message"', b'"phase":"final_answer"')):
        if kind == 'session_meta':
            require(data.get('id') == thread and data.get('agent_path') == agent and data.get('parent_thread_id') == ROOT, 'Child session identity or direct-parent mismatch')
            matched_child = True
        elif kind == 'event_msg' and data.get('type') == 'task_started':
            active = dict(turn_id=data['turn_id'], started=stamp, parent_turn_id=data.get('turn_attribution', {}).get('parent_turn_id'), incoming=[])
            turns.append(active)
        elif active and kind == 'turn_context':
            require(data.get('turn_id') == active['turn_id'], 'Unmatched child turn context')
            active.update(model=data.get('model'), effort=data.get('effort'))
        elif active and kind == 'response_item' and data.get('type') == 'agent_message' and data.get('author') == '/root' and data.get('recipient') == agent:
            active['incoming'].extend(block['text'] for block in data['content'] if block.get('type') == 'input_text')
        elif active and kind == 'response_item' and data.get('type') == 'message' and data.get('role') == 'assistant' and data.get('phase') == 'final_answer':
            active['final'] = ''.join(block['text'] for block in data['content'] if block.get('type') == 'output_text')
        elif active and kind == 'event_msg' and data.get('type') == 'task_complete':
            require(data.get('turn_id') == active['turn_id'], 'Unmatched child completion')
            active.update(completed=stamp, last=data.get('last_agent_message'), duration_ms=data.get('duration_ms'))
    require(matched_child, 'Missing child session metadata')
    return turns


def immutable_bytes(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(path.read_bytes() == value, 'Refusing to overwrite different trace: ' + str(path))
        return
    with path.open('xb') as stream:
        stream.write(value)


def select_turn(call, thread, agent, before=None):
    expected = call['args']['message']
    turns = child_turns(thread, agent)
    candidates = [turn for turn in turns if any(message.partition('\nPayload:\n')[2] == expected for message in turn['incoming']) and turn['parent_turn_id'] == call['executor']['turn_id'] and turn['started'] >= call['stamp'] and (before is None or turn['started'] < before)]
    require(len(candidates) == 1, 'Cannot attribute a unique child turn to this parent prompt')
    turn = candidates[0]
    require(turn.get('last') and turn.get('final') == turn['last'], 'No complete and matching task_complete/final_answer yet')
    return turn


def digest(data):
    return hashlib.sha256(data).hexdigest()


def as_json(data):
    return json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False).encode('utf-8') + b'\n'


def relative(path):
    return path.relative_to(PROJECT).as_posix()


def route_record(value, initial, agent):
    if not value:
        return None
    path = (PROJECT / value).resolve(strict=True)
    require(path.parent == ROUTES and path.suffix == '.json', 'Route must be this run’s routes/*.json')
    raw = path.read_bytes()
    route = json.loads(raw.decode('utf-8-sig'))
    require((route.get('backend'), route.get('host'), route.get('transport')) == ('codex', 'codex', 'native'), 'Not a resolved native Codex route')
    args = initial['args']
    require(args.get('fork_turns') == 'none', 'Reviewer did not start in a fresh context')
    require(isinstance(args.get('model'), str) and isinstance(args.get('reasoning_effort'), str), 'Missing explicit native reviewer model or effort')
    require(route.get('model') == args['model'] and route.get('effort') == args['reasoning_effort'], 'Resolved route does not match the selected spawn for ' + agent)
    return dict(path=relative(path), sha256=digest(raw), backend=route['backend'], transport=route['transport'], model=route['model'], effort=route['effort'])


def transport(call, agent):
    require('result' in call and isinstance(call['result'], str), 'No host tool result yet')
    if call['tool'] == 'spawn_agent':
        try:
            result = json.loads(call['result'])
        except ValueError:
            result = None
        if not isinstance(result, dict) or result.get('task_name') != agent:
            require(not call['thread'] and re.match(r'(Unknown model|Error\b|Failed\b)', call['result'], re.I), 'No verified explicit dispatch failure')
            return 'error'
        require(call['thread'], 'Spawn succeeded but no host activity/child ID yet')
    elif re.match(r'(Unknown (?:model|agent|target)|Error\b|Failed\b)', call['result'], re.I):
        return 'error'
    return 'ok'


def refs(inputs):
    values = []
    for item in inputs:
        path = (PROJECT / item).resolve(strict=True)
        require(path.is_relative_to(PROJECT) and path.is_file(), 'Reference must be an existing project file')
        values.append(relative(path))
    return values


def family(model):
    if not model:
        return 'unknown'
    sys.dont_write_bytecode = True
    helper = PROJECT / '.aris' / 'upstream' / 'tools'
    if str(helper) not in sys.path:
        sys.path.insert(0, str(helper))
    from review_gate import derive_model_family
    return derive_model_family(model)


def collect(args):
    agent = agent_path(args.agent)
    calls = parent_calls(agent)
    require(1 <= args.invocation <= len(calls), 'No such parent invocation for ' + agent)
    call = calls[args.invocation - 1]
    status = transport(call, agent)
    require(args.status == status, f'Caller status {args.status} contradicts dispatch {status}')
    spawn = next((entry for entry in reversed(calls[:args.invocation]) if entry['tool'] == 'spawn_agent'), None)
    require(spawn is not None, 'Missing original spawn for the selected turn')
    thread = spawn['thread'] if call['tool'] != 'spawn_agent' or status == 'ok' else None
    requested = spawn['args'].get('model')
    requested_effort = spawn['args'].get('reasoning_effort')
    is_review = args.role == 'reviewer'
    require(not args.positive or (is_review and args.scope_complete and status == 'ok'), 'Positive requires a completed in-scope reviewer call')
    require(not args.scope_complete or (is_review and status == 'ok'), 'Review scope completion requires a successful review')
    require(not is_review or args.route, 'Reviewer calls require a resolved route')
    if is_review and status == 'ok':
        require(args.verdict and args.verdict.lower() not in ('none', 'no-verdict'), 'Supply the actual verdict, not an unavailable marker')
    if status == 'error':
        require(args.verdict.lower() in ('no-verdict', 'none'), 'A dispatch error is not a verdict; use --verdict no-verdict')
    checked_route = route_record(args.route, spawn, agent) if is_review else None
    turn = None
    if status == 'ok':
        next_stamp = next((entry['stamp'] for entry in calls[args.invocation:] if entry.get('result') and not entry['result'].startswith('Unknown model')), None)
        require(thread, 'Cannot bind continuation to its original child session')
        turn = select_turn(call, thread, agent, next_stamp)
    reported = turn.get('model') if turn else None
    effort = turn.get('effort') if turn else None
    executor = call['executor']
    exec_family, agent_family = family(executor['model']), family(reported)
    relation = 'unknown'
    if is_review and 'unknown' not in (exec_family, agent_family):
        relation = 'same-family' if exec_family == agent_family else 'cross-family'
    raw = turn['last'] if turn else call['result']
    raw_bytes = raw.encode('utf-8')
    complete_time = turn['completed'] if turn else call['result_time']
    is_accepted = is_review and status == 'ok' and args.scope_complete and args.positive and relation == 'cross-family' and bool(reported and effort)
    prompt = call['args']['message']
    verdict = args.verdict if status == 'ok' else None
    base = dict(
        call_number=args.call, purpose=args.purpose, role=args.role, skill=args.skill, invocation=args.invocation,
        backend='codex', tool='collaboration.' + call['tool'], status=status,
        agent_path=agent, agent_id=thread, thread_id=thread, turn_id=turn['turn_id'] if turn else None,
        parent_thread_id=ROOT, parent_turn_id=executor['turn_id'], parent_call_id=call['call_id'],
        executor='codex', executor_model=executor['model'], executor_family=exec_family, executor_effort=executor['effort'], executor_model_source='parent_turn_context',
        model=reported or requested, model_family=agent_family, requested_model=requested, reported_model=reported, requested_effort=requested_effort, effort=effort,
        agent_model_source='child_turn_context' if reported else 'unknown', effort_source='child_turn_context' if effort else 'unknown', root_spawn_fork_turns=spawn['args'].get('fork_turns'),
        requested_reviewer_model=requested if is_review else None, reported_reviewer_model=reported if is_review else None, reviewer_model=(reported or requested) if is_review else None,
        reviewer_model_source=('host-session-event' if reported else 'requested' if requested else 'unknown') if is_review else 'not_applicable',
        model_evidence='Codex host-reported rollout events; not provider attestation.', provider_attestation=False,
        review_completed=bool(is_review and turn), review_scope_complete=args.scope_complete, review_positive=args.positive,
        review_independence=relation if is_review else 'not_applicable', independence_verified='unverified' if is_review and relation != 'same-family' else False,
        acceptance_status=('accepted' if is_accepted else 'provisional') if is_review else 'not_applicable',
        verdict=verdict if is_review else None, generation_outcome=verdict if not is_review else None,
        skill_gate_source='executor-explicit' if is_review else 'not_applicable', files_referenced=refs(args.ref), route=checked_route,
        completion_signal='event_msg.task_complete' if turn else None,
        response_source='task_complete.last_agent_message == response_item.message[phase=final_answer]' if turn else 'parent.function_call_output.output',
        response_sha256=digest(raw_bytes), prompt_sha256=digest(prompt.encode('utf-8')),
    )
    request = dict(base, timestamp=call['stamp'], prompt=prompt, native_request=dict(tool=call['tool'], **call['args']))
    meta = dict(base, timestamp=complete_time, dispatched_at=call['stamp'], duration_ms=turn.get('duration_ms') if turn else None)
    meta['evidence'] = dict(root_thread=ROOT, tool_call_id=call['call_id'], parent_tool_result=call['result'], spawn_call_id=spawn['call_id'], child_thread=thread, turn_id=base['turn_id'], host_context_source='turn_context.model, turn_context.effort' if turn else None, final_crosschecked=bool(turn))
    return request, meta, raw_bytes


@contextmanager
def lock_events(stream):
    import msvcrt
    stream.seek(0)
    for attempt in range(40):
        try:
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            break
        except OSError:
            if attempt == 39:
                raise
            time.sleep(0.05)
    try:
        yield
    finally:
        stream.seek(0)
        msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def save(args, request, meta, raw):
    require(re.fullmatch(r'[a-z][a-z0-9-]{0,60}', args.skill) and re.fullmatch(r'[a-zA-Z][a-zA-Z0-9_-]{0,80}', args.purpose), 'Invalid skill or purpose slug')
    require(1 <= args.call <= 999, 'Trace sequence must be 1–999')
    directory = TRACES / args.skill / RUN
    require(directory.resolve() == directory and EVENTS.resolve() == EVENTS, 'Refusing redirected trace/event paths')
    prefix = f'{args.call:03d}-{args.purpose}'
    request_file = directory / (prefix + '.request.json')
    meta_file = directory / (prefix + '.meta.json')
    response_file = directory / (prefix + '.response.md')
    initial = dict(skill=args.skill, run_id=RUN, workflow_run_id=PAM_RUN, started_at=request['timestamp'], executor='codex', executor_model=request['executor_model'], executor_family=request['executor_family'], executor_model_source='parent_turn_context', reviewer_backend='codex', project_dir=str(PROJECT), root_thread=ROOT)
    event = dict(event='review_trace' if args.role == 'reviewer' else 'generation_trace', workflow_run_id=PAM_RUN, skill=args.skill, purpose=args.purpose, role=args.role, call_number=args.call, parent_call_id=meta['parent_call_id'], agent_path=meta['agent_path'], agent_id=meta['agent_id'], turn_id=meta['turn_id'], trace_path=relative(directory) + '/', trace_meta=relative(meta_file), status=meta['status'], timestamp=meta['timestamp'], verdict=meta['verdict'], review_positive=meta['review_positive'], acceptance_status=meta['acceptance_status'])
    EVENTS.parent.mkdir(parents=True, exist_ok=True)
    with EVENTS.open('a+b') as stream, lock_events(stream):
        if directory.exists():
            require(not any(path.name not in (request_file.name, response_file.name, meta_file.name) for path in directory.glob(f'{args.call:03d}-*')), 'This trace sequence already has a different purpose')
        stream.seek(0)
        recorded = []
        separator = False
        for line in stream:
            separator = not line.endswith(b'\n')
            if RUN.encode() not in line or PAM_RUN.encode() not in line:
                continue
            prior = json.loads(line)
            if prior.get('parent_call_id') == event['parent_call_id'] and prior.get('workflow_run_id') == PAM_RUN:
                recorded.append(prior)
        require(not recorded or recorded == [event], 'The same host call already has a different trace event')
        run_file = directory / 'run.meta.json'
        if run_file.exists():
            stored = json.loads(run_file.read_bytes())
            require(all(stored.get(key) == initial[key] for key in ('skill', 'run_id', 'workflow_run_id', 'root_thread')), 'Unexpected existing run identity')
        outputs = ((response_file, raw), (request_file, as_json(request)), (meta_file, as_json(meta)))
        for path, value in outputs:
            require(not path.exists() or path.read_bytes() == value, 'Refusing to overwrite different trace: ' + str(path))
        if not run_file.exists():
            immutable_bytes(run_file, as_json(initial))
        for path, value in outputs:
            immutable_bytes(path, value)
        if not recorded:
            stream.seek(0, 2)
            stream.write((b'\n' if separator else b'') + json.dumps(event, ensure_ascii=False, separators=(',', ':')).encode('utf-8') + b'\n')
            stream.flush()
    return meta_file


def boolean(text):
    if text not in ('yes', 'no'):
        raise argparse.ArgumentTypeError('specify yes or no')
    return text == 'yes'


def main():
    parser = argparse.ArgumentParser(description='Capture one named native dispatch in pam-20261124-r01 from allowlisted host events, without provider attestation.')
    parser.add_argument('--skill', required=True)
    parser.add_argument('--agent', required=True, help='Direct task name or /root/<task>.')
    parser.add_argument('--call', type=int, required=True, help='Sequence number in this skill trace directory.')
    parser.add_argument('--invocation', type=int, required=True, help='One-based dispatch number for this agent, including failed spawns/continuations.')
    parser.add_argument('--purpose', required=True)
    parser.add_argument('--role', required=True, choices=('reviewer', 'generation'))
    parser.add_argument('--status', choices=('ok', 'error'), default='ok')
    parser.add_argument('--verdict', required=True, help='Actual skill verdict or generation outcome; no-verdict for dispatch errors.')
    parser.add_argument('--scope-complete', required=True, type=boolean)
    parser.add_argument('--positive', required=True, type=boolean)
    parser.add_argument('--route', help='Required for reviewers; this run’s resolved routes/*.json.')
    parser.add_argument('--ref', action='append', default=[], help='An actual referenced project file; repeat as needed.')
    args = parser.parse_args()
    try:
        request, meta, raw = collect(args)
        result = save(args, request, meta, raw)
    except (KeyError, OSError, ValueError) as error:
        parser.exit(2, f'trace not recorded: {error}\n')
    print(json.dumps(dict(trace=relative(result), role=meta['role'], status=meta['status'], agent_path=meta['agent_path'], thread_id=meta['thread_id'], turn_id=meta['turn_id'], reported_model=meta['reported_model'], effort=meta['effort'], response_sha256=meta['response_sha256']), ensure_ascii=False))


if __name__ == '__main__':
    main()
