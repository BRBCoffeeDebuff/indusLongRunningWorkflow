"""Development-only retrieval from the verified graph. Dense retrieval is opt-in."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import log
from pathlib import Path
from typing import Any
import re
from urllib.request import urlopen

from knowledge_graph import load
from postgres_graph import snapshot_hash

MODEL = 'Xenova/multilingual-e5-small'
VERSION = '761b726dd34fb83930e26aab4e9ac3899aa1fa78'
FILES = {
    'tokenizer.json':'0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39',
    'onnx/model_quantized.onnx':'f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193'
}
WORD = re.compile(r'[^\W_]+(?:[.-]\d+)*',re.UNICODE)


def passages(db):
    """Select the permitted population before indexing, scoring or returning any text."""
    sql = """
    SELECT n.id,n.kind,n.properties,json_extract(c.properties,'$.site'),
           s.id,s.properties
    FROM nodes n
    JOIN nodes c ON c.id='kg:case:150:'||json_extract(n.properties,'$.site_id')
        AND c.kind='archaeological_case' AND json_extract(c.properties,'$.split')='development'
    JOIN edges e ON e.src=n.id AND e.kind='cites'
    JOIN nodes s ON e.dst=s.id AND s.kind='published_reference'
        AND coalesce(json_extract(s.properties,'$.split'),'shared') IN ('shared','development')
    WHERE n.kind IN ('context_observation','interpretation')
      AND json_extract(n.properties,'$.split')='development'
    ORDER BY n.id,s.id"""
    docs = {}
    for uid,kind,data,site,source,meta in db.execute(sql):
        p,ref = json.loads(data),json.loads(meta)
        if uid not in docs:
            line = p.get('line',{})
            codes = [r.get('sequence','') for r in p.get('fields',[]) if isinstance(r,dict)]
            terms = [p.get(x) for x in ('locus','phase','domains','scope','sequence','lexeme')]
            main = p.get('statement') or p.get('finding') or p['title']
            parts = [site,main,*terms,*codes,p.get('limit')]
            body = ' · '.join(dict.fromkeys(str(x) for x in parts if x and x!='-'))
            docs[uid] = dict(id=uid,kind=kind,site_id=p['site_id'],site=site,
                             text=body,statement=main,caveat=p.get('limit',''),
                             edition=line.get('url',''),citations=[])
        docs[uid]['citations'].append(dict(id=source,publication=ref.get('publication',''),
                                          locator=ref.get('location',''),url=ref.get('url','')))
    for d in docs.values():
        d.update(premises=[],comparisons=[])
    for a,b,kind in db.execute("""SELECT src,dst,kind FROM edges
                 WHERE kind IN ('interprets_observation','compare_accounts') ORDER BY src,dst"""):
        if a not in docs or b not in docs or docs[a]['site_id']!=docs[b]['site_id']:
            continue
        if kind=='interprets_observation':
            docs[a]['premises'].append(b)
        else:
            docs[a]['comparisons'].append(b)
            docs[b]['comparisons'].append(a)
    return list(docs.values())


def corpus():
    snapshot_hash()
    db=load()
    try:
        return passages(db)
    finally:
        db.close()


class Encoder:
    """Pinned multilingual E5, CPU ONNX. Only public weights are downloaded."""
    def __init__(self,directory=None):
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
        def fetch(name):
            if directory is None:
                with urlopen(f'https://huggingface.co/{MODEL}/resolve/{VERSION}/{name}',timeout=180) as r:
                    raw=r.read()
            else:
                raw=(Path(directory)/name).read_bytes()
            if sha256(raw).hexdigest()!=FILES[name]:
                raise ValueError('Unexpected model file '+name)
            return raw
        self.np=np
        self.tokenizer=Tokenizer.from_str(fetch('tokenizer.json').decode())
        self.tokenizer.enable_truncation(max_length=512)
        self.tokenizer.enable_padding(pad_token='<pad>',pad_id=self.tokenizer.token_to_id('<pad>'))
        cfg=ort.SessionOptions()
        cfg.intra_op_num_threads=2
        cfg.inter_op_num_threads=1
        self.session=ort.InferenceSession(fetch('onnx/model_quantized.onnx'),cfg,
                                         providers=['CPUExecutionProvider'])

    def encode(self,texts,query=False):
        np=self.np
        result=[]
        prefix='query: ' if query else 'passage: '
        for i in range(0,len(texts),1 if query else 8):
            batch=self.tokenizer.encode_batch([prefix+t for t in texts[i:i+(1 if query else 8)]])
            ids=np.array([x.ids for x in batch],dtype=np.int64)
            mask=np.array([x.attention_mask for x in batch],dtype=np.int64)
            inp={'input_ids':ids,'attention_mask':mask,'token_type_ids':np.zeros_like(ids)}
            states=self.session.run(None,{x.name:inp[x.name] for x in self.session.get_inputs()})[0]
            keep=mask[:,:,None].astype(np.float32)
            pooled=(states*keep).sum(axis=1)/keep.sum(axis=1)
            result.append(pooled/np.linalg.norm(pooled,axis=1,keepdims=True))
        return np.vstack(result)


def words(text):
    return WORD.findall(text.casefold())


def fuse(*lists):
    scores=Counter()
    for hits in lists:
        for rank,key in enumerate(hits[:30],1):
            scores[key]+=1/(60+rank)
    return sorted(scores,key=lambda k:(-scores[k],k))


class Search:
    def __init__(self,docs,encoder=None):
        self.docs={d['id']:d for d in docs}
        if not docs or len(docs)!=len(self.docs):
            raise ValueError('empty or duplicate evidence')
        self.keys=list(self.docs)
        self.terms={k:Counter(words(d['text'])) for k,d in self.docs.items()}
        self.df=Counter(w for c in self.terms.values() for w in c)
        self.avg=sum(c.total() for c in self.terms.values())/len(docs)
        self.encoder=encoder
        self.matrix=encoder.encode([d['text'] for d in docs]) if encoder else None

    def rank(self,query,site_id='',kind='',vector=None):
        if not query.strip() or len(query)>1024:
            raise ValueError('Expected a query of 1–1024 characters')
        allow=[i for i,k in enumerate(self.keys) if
               (not site_id or self.docs[k]['site_id']==site_id) and
               (not kind or self.docs[k]['kind']==kind)]
        tokens=set(words(query))
        n=len(self.docs)
        idf={t:log(1+(n-self.df[t]+.5)/(self.df[t]+.5)) for t in tokens}
        lexical={}
        for i in allow:
            k=self.keys[i]
            c=self.terms[k]
            length=1.2*(.25+.75*c.total()/self.avg)
            score=sum(idf[t]*2.2*c[t]/(c[t]+length) for t in sorted(tokens) if t in c)
            if score:
                lexical[k]=score
        ranks={'lexical':sorted(lexical,key=lambda k:(-lexical[k],k))}
        if self.encoder:
            if vector is None:
                vector=self.encoder.encode([query],query=True)[0]
            scores=self.matrix@vector
            ranks['dense']=[self.keys[i] for i in sorted(allow,key=lambda i:(-scores[i],self.keys[i]))]
            ranks['hybrid']=fuse(ranks['lexical'],ranks['dense'])
        return ranks

    def expand(self,ranked,kind=''):
        position={k:i for i,k in enumerate(ranked)}
        seen=set()
        for key in ranked:
            for group in ([key],self.docs[key]['premises'],self.docs[key]['comparisons']):
                for k in sorted(group,key=lambda k:(position.get(k,len(ranked)),k)):
                    if k in seen or (kind and self.docs[k]['kind']!=kind):
                        continue
                    seen.add(k)
                    yield k

    def lookup(self,query,site_id='',kind='',limit=5,exact=False,mode=None,expand=False):
        if not 1<=limit<=20:
            raise ValueError('limit must be 1–20')
        if exact:
            q=query.casefold().strip()
            if not q or len(q)>1024:
                raise ValueError('Empty or oversized identifier')
            pattern=re.compile(r'(?<!\w)'+re.escape(q)+r'(?!\w|[.-]\d)')
            keys=[k for k,d in self.docs.items() if (not site_id or d['site_id']==site_id)
                  and (not kind or d['kind']==kind)
                  and (k.casefold()==q or pattern.search(d['text'].casefold()))]
            mode='exact'
        else:
            ranks=self.rank(query,site_id,kind)
            mode=mode or ('dense' if self.encoder else 'lexical')
            keys=ranks[mode]
            if expand:
                mode+='_graph'
                keys=list(self.expand(keys,kind))
        return dict(split='development',method=mode,results=[self.docs[k] for k in keys[:limit]])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query',nargs='?')
    parser.add_argument('--site',default='')
    parser.add_argument('--kind',choices=['context_observation','interpretation'],default='')
    parser.add_argument('--exact',action='store_true')
    parser.add_argument('--mode',choices=['lexical','dense','hybrid'],default='lexical',
                        help='Dense and hybrid load the pinned model into memory')
    parser.add_argument('--expand',action='store_true',help='Include linked premises and comparisons')
    parser.add_argument('--model-dir',type=Path,help='Read model and tokenizer locally instead of downloading')
    parser.add_argument('--mcp',action='store_true')
    args=parser.parse_args()
    if not args.mcp and not args.query:
        parser.error('provide a query or --mcp')
    if args.exact and (args.expand or args.mode!='lexical'):
        parser.error('choose one retrieval method')
    index=Search(corpus(),Encoder(args.model_dir) if args.mode!='lexical' else None)
    if args.mcp:
        from mcp.server.fastmcp import FastMCP
        app=FastMCP('Indus · development evidence')
        @app.tool()
        def find_evidence(query: str, site_id: str='',kind: str='',exact: bool=False) -> dict[str,Any]:
            """Five cited observations or interpretations. Use exact for literal IDs. No holdout.
            A result's rank measures retrieval, not confidence. Check its scope and caveats."""
            return index.lookup(query,site_id,kind,exact=exact,mode=args.mode,expand=args.expand)
        app.run(transport='stdio')
    else:
        print(json.dumps(index.lookup(args.query,args.site,args.kind,exact=args.exact,mode=args.mode,expand=args.expand),
                         ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
