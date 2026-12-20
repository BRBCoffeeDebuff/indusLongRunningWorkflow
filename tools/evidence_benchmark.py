"""Study 151. Run closed-corpus retrieval, constrain answer and citation separately."""
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import statistics
import time

DIR = Path(__file__).resolve().parents[1]/'docs/studies/151-evidence'
ARMS = ['text', 'table', 'graph']
LETTERS = 'ABCD'


def read(name):
    with (DIR/(name+'.csv')).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def tokens(s):
    return re.findall('[a-z0-9]+', s.lower())


def package(question, records, links, arm):
    """No access to keys, required IDs, answer options, caveats or scores."""
    docs = {r['id']: tokens(r['statement']) for r in records.values()}
    avg = statistics.mean(map(len,docs.values()))
    query = set(tokens(question))
    weights = {t: math.log((len(docs)+1)/(.5+sum(t in d for d in docs.values())))
               for t in query}
    def score(k):
        d = docs[k]
        bm = sum(weights[t]*2.2*d.count(t)/(d.count(t)+1.2*(.25+.75*len(d)/avg)) for t in query)
        if arm != 'text':
            meta = set(tokens(' '.join(records[k][f] for f in ('phase','domains','scope','locus'))))
            bm += .5*sum(weights[t] for t in query & meta)
        return round(bm,8)
    ranking = sorted(records, key=lambda k: (-score(k),k))
    candidates = ranking[:2]
    neighbors = []
    if arm == 'graph':
        for k in candidates:
            for a,b in links:
                if k in (a,b):
                    neighbors.append(b if k==a else a)
    keys = list(dict.fromkeys(candidates+sorted(neighbors,key=ranking.index)+ranking))[:4]
    # Mix display order independently of rank, identically for a shared ID.
    keys.sort(key=lambda k: hashlib.sha256((question+k).encode()).hexdigest())
    lines = []
    for label,k in zip(LETTERS,keys):
        r = records[k]
        meta = ''
        if arm != 'text':
            meta = r['phase']+' / '+r['scope']+' '+r['locus']+' / '+r['domains']+' / '
        if arm == 'graph':
            refs = [LETTERS[keys.index(b if k==a else a)] for a,b in links
                    if k in (a,b) and a in keys and b in keys]
            meta += r['role'] + (' linked to '+','.join(refs) if refs else '')+' / '
        lines.append(f'[{label}] {meta}'+r['statement'])
    return keys, '\n'.join(lines)


def trials():
    rows = {x['id']:x for x in read('records')}
    links = [(x['first'],x['second']) for x in read('comparisons')]
    links += [(r['id'],p) for r in rows.values() for p in r['premises'].split()]
    for repeat in (1,2):
        for i,q in enumerate(read('questions')):
            for j in range(3):
                arm = ARMS[(i+j+repeat-1)%3]
                start = time.perf_counter()
                keys,snippets = package(q['question'],rows,links,arm)
                base = snippets+'\n\nQuestion: '+q['question']+'\n'
                answer = base+'\n'.join(k+'. '+q[k] for k in LETTERS)+'\nChoose the best answer.'
                cite = base+'Which single record provides relevant evidence for this question? Choose its bracketed letter.'
                yield dict(repeat=repeat,question=q['id'],arm=arm,records=' '.join(keys)),(answer,cite),start


def run(model, encode, path):
    from qwen_pilot import logits
    with Path(path).open('x') as f:
        for i,(out,prompts,start) in enumerate(trials()):
            for name,body in zip(('answer','citation'),prompts):
                length, scores = logits(model,encode,body)
                out[name] = LETTERS[scores.index(max(scores))]
                out[name+'_tokens'] = length
                out[name+'_logits'] = ' '.join(f'{x:.6f}' for x in scores)
                out[name+'_sha256'] = hashlib.sha256(body.encode()).hexdigest()
            out['seconds'] = round(time.perf_counter()-start,4)
            if i == 0:
                writer = csv.DictWriter(f,fieldnames=list(out),lineterminator='\n')
                writer.writeheader()
            writer.writerow(out)
            f.flush()


def grade():
    qs = {q['id']:q for q in read('questions')}
    data = read('runs')
    pairs = {}
    for row,(meta,prompts,_) in zip(data,trials(),strict=True):
        if any(str(value)!=row[k] for k,value in meta.items()):
            raise ValueError('changed retrieval')
        for name,body in zip(('answer','citation'),prompts):
            scores = [float(x) for x in row[name+'_logits'].split()]
            if (hashlib.sha256(body.encode()).hexdigest()!=row[name+'_sha256']
                    or len(scores)!=4 or LETTERS[scores.index(max(scores))]!=row[name]
                    or not 0<int(row[name+'_tokens'])<=768):
                raise ValueError('changed prompt or prediction')
        q = qs[row['question']]
        required = set(q['requires'].split())
        context = row['records'].split()
        row['correct'] = q['key']==row['answer']
        row['relevant'] = context[LETTERS.index(row['citation'])] in required
        row['covered'] = len(required.intersection(context))
        row['complete'] = required.issubset(context)
        row['difference'] = q['category']=='difference'
        pairs.setdefault((row['arm'],row['question']),[]).append(row)
    for arm in ARMS:
        sample = [pairs[arm,k][0] for k in qs]
        def count(*fields):
            return sum(all(r[k] for k in fields) for r in sample)
        def repeat(k):
            return sum(a[k]==b[k] for (g,_),(a,b) in pairs.items() if g==arm)
        yield dict(arm=arm,n=len(sample),correct=count('correct'),relevant=count('relevant'),
                   both=count('correct','relevant'),covered=sum(r['covered'] for r in sample),
                   required=sum(len(r['requires'].split()) for r in qs.values()),complete=count('complete'),
                   difference_correct=count('difference','correct'),difference_n=count('difference'),
                   repeat_answer=repeat('answer'),repeat_citation=repeat('citation'),
                   median_seconds=round(statistics.median(float(r['seconds']) for r in sample),2))


if __name__=='__main__':
    import sys
    if len(sys.argv)==3 and sys.argv[1]=='--run':
        from qwen_pilot import weights, tokenizer
        run(weights(),tokenizer(),sys.argv[2])
    else:
        print(json.dumps(list(grade()),indent=2))
