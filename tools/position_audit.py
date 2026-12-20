"""Post hoc Study 151 stress test. Swap A with C and B with D in both menus."""
import csv
import hashlib
from pathlib import Path
import re
import time

from evidence_benchmark import LETTERS, read, trials


def swap(letter):
    return LETTERS[(LETTERS.index(letter)+2)%4]


def rotate(prompt):
    lines = prompt.splitlines()
    head = []
    for i in (2,3,0,1):
        line = lines[i]
        if not line.startswith('['+LETTERS[i]+'] '):
            raise ValueError('expected bracketed record')
        line = re.sub(r'linked to ([A-D](?:,[A-D])*) / ',
                      lambda m: 'linked to '+','.join(map(swap,m[1].split(',')))+' / ',line)
        head.append('['+swap(line[1])+line[2:])
    tail = lines[4:]
    if tail[-1]=='Choose the best answer.':
        options = tail[-5:-1]
        assert all(line.startswith(k+'. ') for k,line in zip(LETTERS,options,strict=True))
        tail[-5:-1] = [swap(options[i][0])+options[i][1:] for i in (2,3,0,1)]
    return '\n'.join(head+tail)


def jobs():
    for info,prompts,start in trials():
        if info['repeat']==2:
            break
        rotated = [rotate(p) for p in prompts]
        if [rotate(p) for p in rotated]!=list(prompts):
            raise ValueError('non-invertible rotation')
        ids = info['records'].split()
        info['records'] = ' '.join(ids[2:]+ids[:2])
        yield info,rotated,start


def run(weights,encode,path):
    from qwen_pilot import logits
    with Path(path).open('x') as f:
        for i,(info,prompts,start) in enumerate(jobs()):
            for name,body in zip(('answer','citation'),prompts):
                length, scores = logits(weights,encode,body)
                info[name] = LETTERS[scores.index(max(scores))]
                info[name+'_tokens'] = length
                info[name+'_logits'] = ' '.join(f'{x:.6f}' for x in scores)
                info[name+'_sha256'] = hashlib.sha256(body.encode()).hexdigest()
            info['seconds'] = round(time.perf_counter()-start,4)
            if i==0:
                writer = csv.DictWriter(f,fieldnames=list(info),lineterminator='\n')
                writer.writeheader()
            writer.writerow(info)
            f.flush()


def results():
    keys = {q['id']:q for q in read('questions')}
    rows = []
    base = [r for r in read('runs') if r['repeat']=='1']
    for original,rotated,(info,prompts,_) in zip(base,read('rotated'),jobs(),strict=True):
        if any(rotated[k]!=str(v) for k,v in info.items()):
            raise ValueError('wrong records')
        q = keys[info['question']]
        out = dict(arm=info['arm'],correct=swap(rotated['answer'])==q['key'],
                   relevant=rotated['records'].split()[LETTERS.index(rotated['citation'])] in q['requires'].split())
        for name,prompt in zip(('answer','citation'),prompts):
            scores = list(map(float,rotated[name+'_logits'].split()))
            if (hashlib.sha256(prompt.encode()).hexdigest()!=rotated[name+'_sha256']
                    or LETTERS[scores.index(max(scores))]!=rotated[name]):
                raise ValueError('check prompt or scores')
            out[name+'_same_letter'] = rotated[name]==original[name]
            out[name+'_same_content'] = swap(rotated[name])==original[name]
        rows.append(out)
    for arm in ['text','table','graph','all']:
        subset = [r for r in rows if arm in ('all',r['arm'])]
        yield dict(arm=arm,n=len(subset),**{k:sum(r[k] for r in subset) for k in subset[0] if k!='arm'})


if __name__=='__main__':
    import sys
    if len(sys.argv)==3 and sys.argv[1]=='--run':
        from qwen_pilot import weights, tokenizer
        run(weights(),tokenizer(),sys.argv[2])
    else:
        for r in results():
            print(r)
