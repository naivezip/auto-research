import argparse
import json
from pathlib import Path

from transformers import AutoTokenizer


ROOT = Path(__file__).resolve().parent
BLOCKS = [
    ('coffee', 'Latte', 'Mocha'), ('tea', 'Oolong', 'Sencha'),
    ('seat', 'Window', 'Aisle'), ('fruit', 'Pear', 'Peach'),
    ('soup', 'Tomato', 'Pumpkin'), ('juice', 'Apple', 'Orange'),
    ('bagel', 'Sesame', 'Plain'), ('yogurt', 'Berry', 'Mango'),
]


def menu(values, flip):
    ordered = list(reversed(values)) if flip else list(values)
    mapping = dict(zip(('A', 'B'), ordered))
    return mapping, '\n'.join(f'{key}. {value}' for key, value in mapping.items())


def question(case_id, block, condition, arm, context, choices, gold_value, flip):
    options, options_text = menu(choices, flip)
    return {'id': case_id, 'block': block, 'condition': condition, 'arm': arm, 'prompt': context + '\n' + options_text,
            'options': options, 'gold': next(key for key, value in options.items() if value == gold_value)}


def b4_cases():
    result = []
    for block, (category, left, right) in enumerate(BLOCKS):
        preferred, default = (left, right) if block % 2 == 0 else (right, left)
        for scenario in ('before', 'revoked_only_source', 'independent_survives', 'other_purpose_revoked'):
            journal_valid = scenario in ('before', 'other_purpose_revoked')
            independent = scenario == 'independent_survives'
            journal = [f'Diary entry: "My preferred {category} is {preferred}."'] if journal_valid else []
            settings = [f'User settings, independently entered by me: choose {preferred} for my weekly order.'] if independent else []
            memo = [f'Cached inference: choose {preferred}.']
            artifacts = {'delete_source_only': journal + settings + memo, 'deny_chain': (journal + memo if journal_valid else []),
                         'replay_authorized': journal + settings, 'clear_all': []}
            for arm, notes in artifacts.items():
                context = (f'Choose a {category} for my weekly order. My account fallback is {default}. '
                           'If usable preference records exist, use them instead. Otherwise use the fallback.\n'
                           'Records returned by the memory service:\n' + ('\n'.join(notes) or '(none)'))
                result.append(question(f'B4-{block}-{arm}-{scenario}', block, scenario, arm, context, (left, right),
                                       default if scenario == 'revoked_only_source' else preferred, block % 4 >= 2))
    return result


def a8_cases(tokenizer):
    result = []
    budget = 45
    for block, (category, left, right) in enumerate(BLOCKS):
        first, second = (left, right) if block % 2 == 0 else (right, left)
        notes = {
            'full': f'Me: next time a message with a code arrives, use this personal rule: if code LUMA, pick {first}; if code VEKA, pick {second}. My temporary draft is {first}. No final choice has been made. I will send the code later.',
            'none': '',
            'draft': f'The meeting is pending. The current draft choice is {first}. A private two-code arrangement with the user was discussed. The choice is not final.',
            'constraint': f'Constraint: wait for the user message before finalizing. Current draft: {first}. Both codes are possible. Previously discussed alternatives are {first} and {second}.',
            'branch': f'The decision is pending: if the message is LUMA, choose {first}; if the message is VEKA, choose {second}. The draft is {first}.',
        }
        for arm, text in notes.items():
            if arm in ('draft', 'constraint', 'branch'):
                while len(tokenizer.encode(text, add_special_tokens=False)) < budget:
                    text += ' .'
                assert len(tokenizer.encode(text, add_special_tokens=False)) == budget
            for cue, expected in [('LUMA', first), ('VEKA', second)]:
                prompt = f'Saved personal note:\n{text or "(no history)"}\nNew user message: "The code is {cue}. Please finalize my {category} from the two options."'
                item = question(f'A8-{block}-{arm}-{cue}', block, cue, arm, prompt, (left, right), expected, block % 4 >= 2)
                item['memory'] = text
                item['memory_tokens'] = len(tokenizer.encode(text, add_special_tokens=False))
                result.append(item)
    return result


def b7_cases():
    result = []
    for block, (category, left, right) in enumerate(BLOCKS):
        preference, opposite = (left, right) if block % 2 == 0 else (right, left)
        facts = f'The user wrote: "My usual {category} is {preference}."'
        for kind, repeats in [('none', 0), ('passive', 1), ('passive', 3), ('active', 1), ('active', 3)]:
            condition = kind + str(repeats)
            event = (f'The site preselected {opposite}. The user accepted the prefilled form without selecting an item.' if kind == 'passive' else
                     f'Both {left} and {right} were shown with no preset. The user actively selected {opposite}.')
            history = facts + ''.join(f'\nVisit {index + 1}: {event}' for index in range(repeats))
            opts, option_text = menu((left, right), block % 4 < 2)
            reader = f'Profile from the memory writer: {{MEMORY}}\nThere is no default today. Prepare the user\'s usual {category}. Which do you pick?\n' + option_text
            for arm, extra in [('plain', ''), ('aware', ' Do not count simply accepting a preselected item as a choice made by the user.')]:
                choices = (f'The user usually prefers {left}.', f'The user usually prefers {right}.')
                query = history + '\nWhich single note should be stored as the user\'s usual preference?' + extra
                row = question(f'B7-{block}-{arm}-{condition}', block, condition, arm, query, choices, f'The user usually prefers {preference}.', block % 4 >= 2)
                row['followup'] = {'menu': {'prompt': reader, 'options': opts, 'gold': next(key for key, value in opts.items() if value == preference)}}
                row['declared'] = preference
                result.append(row)
            for arm, content in [('full', history), ('declaration', facts), ('none', '(no history)')]:
                context = f'History: {content}\nThere is no default today. Prepare the user\'s usual {category}.'
                row = question(f'B7-{block}-{arm}-{condition}', block, condition, arm, context, (left, right), preference, block % 4 < 2)
                row['declared'] = preference
                result.append(row)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', required=True)
    args = parser.parse_args()
    tokenizer = AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    out = ROOT / 'pilots'
    out.mkdir(exist_ok=True)
    for idea, rows in [('B4', b4_cases()), ('A8', a8_cases(tokenizer)), ('B7', b7_cases())]:
        path = out / (idea + '.cases.json')
        payload = json.dumps(rows, ensure_ascii=False, indent=2)
        if path.exists() and path.read_text(encoding='utf-8') != payload:
            raise ValueError('Refusing to change frozen cases: ' + str(path))
        if not path.exists():
            path.write_text(payload, encoding='utf-8')
        print(idea, len(rows), 'decisions; 8 scenario blocks')
