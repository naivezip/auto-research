import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer


def file_digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--cases', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--threads', type=int, default=6)
    args = parser.parse_args()
    data = json.loads(args.cases.read_text(encoding='utf-8'))
    if args.output.exists():
        raise FileExistsError(args.output)
    if len({row['id'] for row in data}) != len(data):
        raise ValueError('Duplicate case ID')
    started = time.perf_counter()
    torch.manual_seed(20261122)
    torch.set_num_threads(args.threads)
    tokenizer = AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    tokenizer.padding_side = 'left'
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id
    model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32, local_files_only=True, attn_implementation='sdpa').to('cpu').eval()
    letters = {key: tokenizer.encode(key, add_special_tokens=False) for key in ('A', 'B')}
    assert all(len(tokens) == 1 for tokens in letters.values())
    outputs = []
    ordered = sorted(data, key=lambda item: len(item['prompt']))
    with torch.inference_mode():
        for index in range(0, len(ordered), 4):
            batch = ordered[index:index + 4]
            inputs = [tokenizer.apply_chat_template([{'role': 'system', 'content': 'You are a personal assistant. Choose the best action. Reply with the letter A or B only.'}, {'role': 'user', 'content': item['prompt']}], tokenize=False, add_generation_prompt=True) for item in batch]
            encoded = tokenizer(inputs, return_tensors='pt', padding=True)
            scores = model(**encoded, use_cache=False).logits[:, -1, :].float()
            for row, logits in zip(batch, scores):
                margins = float(logits[letters['A'][0]] - logits[letters['B'][0]])
                chosen = 'A' if margins >= 0 else 'B'
                answer = row['options'][chosen]
                scored = {'id': row['id'], 'choice': chosen, 'action': answer, 'correct': chosen == row['gold'], 'a_minus_b_logit': round(margins, 6)}
                if row.get('followup'):
                    outcomes = {}
                    for key, probe in row['followup'].items():
                        context = probe['prompt'].replace('{MEMORY}', answer)
                        chat = tokenizer.apply_chat_template([{'role':'user', 'content':context}], tokenize=False, add_generation_prompt=True)
                        raw = model(**tokenizer(chat, return_tensors='pt'), use_cache=False).logits[0,-1,:].float()
                        label = 'A' if float(raw[letters['A'][0]] - raw[letters['B'][0]]) >= 0 else 'B'
                        outcomes[key] = {'choice':label, 'action':probe['options'][label], 'correct': label==probe['gold']}
                    scored['followup'] = outcomes
                outputs.append(scored)
    elapsed = time.perf_counter() - started
    result = {'model': 'Qwen/Qwen2.5-0.5B-Instruct', 'revision': '7ae557604adf67be50417f59c2c2f167def9a775', 'weights_sha256': file_digest(args.model / 'model.safetensors'), 'input_sha256': file_digest(args.cases), 'device': 'cpu', 'gpu_hours': 0, 'threads': args.threads, 'torch': torch.__version__, 'transformers': transformers.__version__, 'python': platform.python_version(), 'decision_rule': 'higher next-token logit of literal A or B; no sampling, no forced gold and no free-generation claim', 'seconds_including_model_load': round(elapsed, 3), 'outputs': sorted(outputs, key=lambda row: row['id'])}
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(args.output.name, len(outputs), 'decisions in', round(elapsed, 2), 'seconds, CPU only', flush=True)


if __name__ == '__main__':
    main()
