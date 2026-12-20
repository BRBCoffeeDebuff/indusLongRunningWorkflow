"""Pinned Qwen2.5-0.5B-Instruct, CPU reference scorer for a single A-D token.

No model code downloaded. Uses ~1 GB transfer and ~3 GB RAM. See Study 151.
"""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import hashlib
import json
import re
import time
import urllib.request

import numpy as np

BASE = 'https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/'
REV = '7ae557604adf67be50417f59c2c2f167def9a775'
SIZE = 988097824
DIGEST = 'fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe'


def fetch(name, a=0, b=None):
    for trial in range(5):
        try:
            url = BASE + (REV if trial % 2 else 'main') + '/' + name
            headers = {} if b is None else {'Range': f'bytes={a}-{b-1}'}
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=90) as response:
                if b and response.headers.get('Content-Range') != f'bytes {a}-{b-1}/{SIZE}':
                    raise ValueError('unexpected byte range')
                data = response.read(b-a+1 if b else 12000000)
                if b and len(data) != b-a:
                    raise ValueError('short response')
                return data
        except (OSError, ValueError):
            if trial == 4:
                raise
            time.sleep(1+trial)


def weights():
    raw = bytearray(SIZE)
    step = 8388608

    def part(a):
        b = min(SIZE, a+step)
        raw[a:b] = fetch('model.safetensors', a, b)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(part, range(0, SIZE, step)))
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('unverified model')
    start = int.from_bytes(raw[:8], 'little')+8
    meta = json.loads(raw[8:start])
    arrays = {}
    for k, v in meta.items():
        if k == '__metadata__':
            continue
        if v['dtype'] != 'BF16':
            raise ValueError(k)
        a, b = v['data_offsets']
        arr = np.frombuffer(raw, '<u2', (b-a)//2, start+a).reshape(v['shape'])
        arrays[k] = arr if k == 'model.embed_tokens.weight' else expand(arr)
    return arrays


def expand(bfloat):
    return (bfloat.astype('<u4') << 16).view('<f4')


def tokenizer():
    data = fetch('tokenizer.json')
    if hashlib.sha1(b'blob %d\0' % len(data)+data).hexdigest() != '443909a61d429dff23010e5bddd28ff530edda00':
        raise ValueError('unverified tokenizer')
    t = json.loads(data)
    model = t['model']
    vocab = {**model['vocab'], **{x['content']: x['id'] for x in t['added_tokens']}}
    ranks = {tuple(m.split()): i for i, m in enumerate(model['merges'])}
    chars = [i for i in range(256) if not (33 <= i <= 126 or 161 <= i <= 172 or i >= 174)]
    remap = {i: 256+j for j, i in enumerate(chars)}
    # Pilot uses ASCII prompts. The alternatives reproduce Qwen's split for that alphabet.
    pieces = re.compile(r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\nA-Za-z0-9]?[A-Za-z]+|[0-9]| ?[^\sA-Za-z0-9]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+")

    @lru_cache(None)
    def encode_piece(s):
        tokens = list(s.translate(remap))
        while len(tokens) > 1:
            i = min(range(len(tokens)-1), key=lambda j: ranks.get(tuple(tokens[j:j+2]), 10**9))
            if tuple(tokens[i:i+2]) not in ranks:
                break
            tokens[i:i+2] = [''.join(tokens[i:i+2])]
        return [vocab[k] for k in tokens]

    def encode(s):
        if not s.isascii():
            raise ValueError('ASCII pilot only')
        return [i for part in re.split(r'(<\|im_(?:start|end)\|>)',s)
                for ids in ([[vocab[part]]] if part.startswith('<|im_') else
                            [encode_piece(word) for word in pieces.findall(part)]) for i in ids]
    return encode
def chat(body):
    return ('<|im_start|>system\nYou are a careful researcher. Use only the supplied records. '
            'Reply with one letter, A, B, C or D.<|im_end|>\n<|im_start|>user\n'
            + body + '<|im_end|>\n<|im_start|>assistant\n')


def logits(w, encode, prompt):
    ids = encode(chat(prompt))
    length = len(ids)
    if length > 768:
        raise ValueError('over token cap')
    emb = w['model.embed_tokens.weight']
    x = expand(emb[ids])
    freq = 1e6 ** (-np.arange(32, dtype='f') / 32)
    angle = np.arange(length, dtype='f')[:, None] * freq
    cos, sin = np.cos(angle), np.sin(angle)
    mask = np.triu_indices(length, 1)

    def norm(x, name):
        return x / np.sqrt((x*x).mean(axis=-1, keepdims=True)+1e-6) * w[name+'.weight']

    def rotary(matrix):
        a, b = np.split(matrix, 2, axis=-1)
        return np.concatenate((a*cos-b*sin, b*cos+a*sin), axis=-1)

    for layer in range(24):
        prefix = f'model.layers.{layer}.'
        attn = prefix + 'self_attn.'
        y = norm(x, prefix+'input_layernorm')

        def proj(t):
            key = attn + t+'_proj'
            z = y @ w[key+'.weight'].T + w[key+'.bias']
            return z.reshape(length, -1, 64).transpose(1, 0, 2)

        q = rotary(proj('q'))
        k = np.repeat(rotary(proj('k')), 7, axis=0)
        v = np.repeat(proj('v'), 7, axis=0)
        scores = (q @ k.transpose(0, 2, 1)) / 8
        scores[:, mask[0], mask[1]] = -np.inf
        prob = np.exp(scores-scores.max(axis=-1, keepdims=True))
        z = ((prob/prob.sum(axis=-1, keepdims=True)) @ v).transpose(1, 0, 2)
        x = x + z.reshape(length, -1) @ w[attn+'o_proj.weight'].T
        y = norm(x, prefix+'post_attention_layernorm')
        mlp = prefix+'mlp.'
        g = y @ w[mlp+'gate_proj.weight'].T
        u = y @ w[mlp+'up_proj.weight'].T
        x = x + ((g/(1+np.exp(-g)))*u) @ w[mlp+'down_proj.weight'].T
    last = norm(x[-1], 'model.norm')
    labels = [encode(letter) for letter in 'ABCD']
    assert all(len(seq) == 1 for seq in labels)
    scores = expand(emb[[seq[0] for seq in labels]]) @ last
    if not np.isfinite(scores).all():
        raise ValueError('non-finite scores')
    return length, scores.tolist()
