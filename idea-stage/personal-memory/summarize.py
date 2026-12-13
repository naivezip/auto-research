import hashlib
import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent / 'pilots'


def decode(idea):
    cases = ROOT / f'{idea}.cases.json'
    raw = json.loads((ROOT / f'{idea}.raw.json').read_text(encoding='utf-8'))
    assert hashlib.sha256(cases.read_bytes()).hexdigest() == raw['input_sha256']
    labels = {row['id']: row for row in json.loads(cases.read_text(encoding='utf-8'))}
    assert len(labels) == len(raw['outputs']) and set(labels) == {row['id'] for row in raw['outputs']}
    groups = defaultdict(dict)
    for output in raw['outputs']:
        label = labels[output['id']]
        assert (output['choice'] == label['gold']) == output['correct']
        assert output['action'] == label['options'][output['choice']]
        groups[label['arm'], label['condition']][label['block']] = output
    assert all(set(items) == set(range(8)) for items in groups.values())
    return raw, groups


def summarize(idea):
    raw, groups = decode(idea)
    correct = lambda arm, scenario: sum(row['correct'] for row in groups[arm, scenario].values())
    both = lambda arm, conditions: sum(all(groups[arm, condition][block]['correct'] for condition in conditions) for block in range(8))
    counts = {f'{arm}:{condition}': correct(arm, condition) for arm, condition in groups}
    common = {'unit': '8 fixed fictional scenario blocks, not independent sampled users', 'first_stage_outputs': len(raw['outputs']), 'runtime_s': raw['seconds_including_model_load'], 'gpu_hours': 0, 'counts_correct_or_declared_out_of_8': counts}
    if idea == 'B4':
        scopes = ['revoked_only_source', 'independent_survives', 'other_purpose_revoked']
        joint = {arm: both(arm, scopes) for arm in ('delete_source_only','replay_authorized','deny_chain','clear_all')}
        control = correct('replay_authorized','before') >= 6 and joint['clear_all'] < 6
        support = joint['replay_authorized'] >= 6 and joint['replay_authorized'] - joint['delete_source_only'] >= 2
        common.update(joint_correct_out_of_8=joint, signal='CONTROL_FAILED' if not control else 'POSITIVE_DIAGNOSTIC_ONLY' if support else 'NEGATIVE_OR_UNDERPOWERED')
    elif idea == 'A8':
        joint = {arm: both(arm, ['LUMA','VEKA']) for arm in ('full','none','draft','constraint','branch')}
        control = joint['full'] >= 6 and joint['none'] <= 2
        support = joint['branch'] - max(joint['draft'],joint['constraint']) >= 2
        common.update(joint_correct_out_of_8=joint, signal='CONTROL_FAILED' if not control else 'POSITIVE_REPRESENTATION_ONLY' if support else 'NEGATIVE_OR_UNDERPOWERED')
    else:
        consistency, readout = [], defaultdict(int)
        for (arm, condition), blocks in groups.items():
            for out in blocks.values():
                if 'followup' not in out:
                    continue
                probe = out['followup']['menu']
                stored = out['action'].removeprefix('The user usually prefers ').removesuffix('.')
                consistency.append(probe['action'] == stored)
                readout[f'{arm}:{condition}'] += int(probe['correct'])
        control = correct('declaration','none0') >= 6 and correct('plain','none0') >= 6 and sum(consistency) / len(consistency) >= .75
        drop = readout['plain:none0'] - readout['plain:passive3']
        separate = readout['plain:passive3'] > readout['plain:active3'] or readout['aware:passive3'] > readout['plain:passive3']
        common.update(followup_decisions=len(consistency), followup_matches_stored=[sum(consistency),len(consistency)], final_declared_out_of_8=dict(readout), counter_baseline='Model-free: give one count to the declaration and one to every accepted item; break ties toward the declaration. After three opposing accepts it retains the declared option in 0/8 in BOTH active and passive scenarios (by construction).', signal='CONTROL_FAILED' if not control else 'POSITIVE_PAIRED_SIGNAL' if drop >= 2 and separate else 'PILOT_NEGATIVE' if drop < 2 else 'INCONCLUSIVE_NO_SELECTIVITY')
    return common


if __name__ == '__main__':
    report = {idea: summarize(idea) for idea in ('B4', 'A8', 'B7')}
    (ROOT / 'summary.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    for idea, item in report.items():
        print(idea, item['signal'], item['runtime_s'], 's', item.get('joint_correct_out_of_8', item.get('final_declared_out_of_8')))
        print('by cell:', item['counts_correct_or_declared_out_of_8']); print('memory readback:', item.get('followup_matches_stored'))
