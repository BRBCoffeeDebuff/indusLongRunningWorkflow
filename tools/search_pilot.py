"""Reproduce the small, paired search comparison on explicitly development-tagged evidence."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path

from evidence_search import Encoder, Search, corpus
from knowledge_graph import ROOT

DIR=ROOT/'graph/search'
ORIGINAL=ROOT/'docs/studies/151-evidence/questions.csv'


def pilot_docs():
    """Preserve the original comparison as new cited evidence enters the graph."""
    keys=('kg:evidence:150:', 'kg:evidence:151:', 'kg:evidence:153:', 'kg:reading:153:')
    docs=[d for d in corpus() if d['id'].startswith(keys)]
    if sha256(json.dumps(docs,sort_keys=True).encode()).hexdigest()!=(
            'e81fb05e7c7418385bfff7c16cf6dc8f7eb6a70cb4c07f0d108442930c427867'):
        raise ValueError('The original search comparison passages have changed')
    return docs


def questions():
    with ORIGINAL.open(encoding='utf8') as f:
        english=list(csv.DictReader(f))
    with (DIR/'queries.csv').open(encoding='utf8') as f:
        other=list(csv.DictReader(f))
    assert [r['id'] for r in english]==[r['id'] for r in other]
    keys={r['id']:{'kg:evidence:151:'+s for s in r['requires'].split()} for r in english}
    return [(r['id'],r.get('language','en'),r['question'],keys[r['id']]) for r in english+other]


def measure(s,qs,vectors):
    for (qid,lang,q,gold),v in zip(qs,vectors,strict=True):
        if not gold or not gold<=s.docs.keys():
            raise ValueError('Required evidence missing')
        ranks=s.rank(q,vector=v)
        ranks.update({m+'_graph':list(s.expand(hits)) for m,hits in ranks.items()})
        for method,ranked in ranks.items():
            hits=ranked[:5]
            yield dict(id=qid,language=lang,method=method,required=len(gold),
                       top1=int(bool(hits) and hits[0] in gold),found=len(gold.intersection(hits)),
                       all5=int(gold.issubset(hits)),top5=' '.join(hits),
                       missing=' '.join(sorted(gold.difference(hits))))


def summarize(rows):
    for group in ['English','other']:
        for method in ['lexical','dense','hybrid','lexical_graph','dense_graph','hybrid_graph']:
            batch=[r for r in rows if (r['language']=='en')==(group=='English') and r['method']==method]
            stats={key:sum(int(r[key]) for r in batch) for key in ('top1','found','required','all5')}
            print(group,method,len(batch),stats)


def result(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    p.add_argument('--model-dir',type=Path)
    p.add_argument('--vectors',type=Path,help='save local scratch input for database timing')
    args=p.parse_args()
    docs=pilot_docs()
    qs=questions()
    print('passages',len(docs),sha256(json.dumps(docs,sort_keys=True).encode()).hexdigest())
    e=Encoder(args.model_dir)
    s=Search(docs,e)
    query=[r[2] for r in qs]
    vectors=e.encode(query,True)
    rows=list(measure(s,qs,vectors))
    summarize(rows)
    if args.vectors:
        e.np.savez(args.vectors,passages=s.matrix,questions=vectors,keys=s.keys,
                   texts=[d['text'] for d in docs],query=query)
    target=DIR/'ranks.csv'
    if args.write:
        target.write_text(result(rows),encoding='utf8')
    elif result(rows)!=target.read_text(encoding='utf8'):
        raise ValueError('Ranks differ. Check model/runtime, snapshot and batch order.')


if __name__=='__main__':
    main()
