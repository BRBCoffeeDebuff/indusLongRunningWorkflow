"""Study 154. Can equations on different objects recover the same weights?"""
import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from itertools import combinations, product
from math import gcd
import re

from grain import ROOT, GOOD, eligible, fields_by_object, records, render
from inventory_access import Inventory, ATF, DIR as INVENTORY, select_editions

DIR = ROOT/'docs/studies/154-totals'
STROKES = re.compile(r'00[1-9]|01[2-9]|03[1-9]|899|900')
SUM = r'(?:szunigin2?|szu-nigin2)'
NUMBER = r'(?:[1-9]\((?:disz|u|gesz2)\) )+'
LINE = re.compile(r'(\d+)\. ('+SUM+' )?('+NUMBER+r')(\S+)( .*)?')
BAD = re.compile(r'[\[\]#!?<>*;:/+]|\.\.|(?:^|[- ])x(?:[- ]|$)')


def entries(text):
    """Stop at the first overt total. Reject other numerical lines before it."""
    face = column = ''
    out = []
    for loc,raw in enumerate(text.splitlines(),1):
        line = ' '.join(raw.split())
        if line.startswith('@column '):
            column = line[8:]
        elif line.startswith('@'):
            face,column = line[1:],''
        if face not in ('obverse','reverse'):
            continue
        if line.startswith('$') and re.search('broken|missing|illegible',line):
            return []
        if not re.match(r"^\d+'?\.",line):
            continue
        if '(' not in line and not re.search(SUM,line):
            continue
        m = LINE.fullmatch(line)
        if not m or BAD.search(line) or line.count('(')!=m[3].count('('):
            return []
        units = re.findall(r'(\d)\((\w+)\)',m[3])
        val = {k:int(n) for n,k in units}
        if len(val)!=len(units):
            return []
        counts = [val.get(k,0) for k in ('disz','u','gesz2')]
        out.append(dict(atf_row=loc,face=face,column=column,line=m[1],marker=(m[2] or '').strip(),
                        expression=m[3].strip(),word=m[4],disz=counts[0],u=counts[1],gesz2=counts[2]))
        if m[2]:
            return out if len(out)>=3 else []
    return []


def control(index):
    ids = {}
    for r in records(index,'cdli'):
        if eligible(r):
            for p in r['pids']:
                pid = f'P{p:06d}'
                if pid in ids:
                    raise ValueError(pid)
                ids[pid] = r
    with gzip.open(INVENTORY/'development.atf.gz') as f:
        content = f.read()
    if sha256(content).hexdigest()!=ATF['development']:
        raise ValueError('Bad ATF checksum')
    texts = defaultdict(list)
    for pid,s in select_editions(ids,content):
        texts[pid].append(s)
    if ids.keys()!=texts.keys():
        raise ValueError('Incomplete retrieval')
    rows,controls = [],[]
    for pid,versions in sorted(texts.items()):
        if len(versions)!=1:
            continue
        items = entries(versions[0].decode('utf8'))
        if not items:
            continue
        ref = dict(pid=pid,site_id=ids[pid]['site_id'],url='https://cdli.earth/artifacts/'+pid[1:])
        rows.extend(dict(**ref,**r) for r in items)
        delta = [sum(r[k] for r in items[:-1])-items[-1][k] for k in ('disz','u','gesz2')]
        values = [r['disz']+r['u']*10+r['gesz2']*60 for r in items]
        controls.append(dict(**ref,word=items[-1]['word'],entries=' + '.join(map(str,values[:-1])),
                             total=values[-1],diff_units=delta[0],diff_tens=delta[1],diff_sixties=delta[2],
                             constrains=int(bool(delta[1] or delta[2])),
                             agrees=int(sum(values[:-1])==values[-1])))
    return rows,controls


def scored(rows,weights):
    a,b = weights
    return sum(r['diff_units']+a*r['diff_tens']+b*r['diff_sixties']==0 for r in rows)


def best(rows):
    score = {pair:scored(rows,pair) for pair in product(range(1,21),range(1,121))}
    top = max(score.values())
    return top,[k for k,v in score.items() if v==top]


def recovery(controls):
    for site in ['all']+sorted({r['site_id'] for r in controls}):
        train = [r for r in controls if r['site_id']!=site]
        test = [r for r in controls if r['site_id']==site]
        score,pairs = best(train)
        checks = [scored(test,p) for p in pairs]
        yield dict(excluded_site=site,training=len(train),constraining=sum(r['constrains'] for r in train),
                   matches=score,winners=len(pairs),u_gesz2=' '.join(f'{a}/{b}' for a,b in pairs),
                   flat=scored(train,(1,1)),excluded=len(test),minimum=min(checks),maximum=max(checks))


def clean(r):
    seq = r['sequence'].strip()
    return (r['complete']=='Y' and bool(re.fullmatch(r'\+\d{3}([/-]\d{3})*\+',seq))
            and not re.search(r'000|999',seq))


def shape(r):
    return tuple(STROKES.findall(r['sequence']))


def balance(blocks,s,t,v):
    """All short strokes cost s, tall t, stacked 1. A pair of curves is not pre-removed."""
    def weight(code):
        if code in ('899','900'):
            return v
        return int(code[-1])*{'00':s,'03':t,'01':1}[code[:2]]
    amounts = [sum(map(weight,block)) for block in blocks if block]
    return len(amounts)>=2 and 2*max(amounts)==sum(amounts)


def curve_values(blocks,s,t):
    if sum(c in ('899','900') for b in blocks for c in b)!=1:
        return '-'
    return ' '.join(str(v) for v in range(1,121) if balance(blocks,s,t,v)) or 'none'


def designs(index):
    evidence,frames,items = [],[],[]
    objects = fields_by_object(records(index,'indus'))
    for key,group in sorted(objects.items()):
        group = sorted(group,key=lambda r:r['field'])
        blocks = [shape(r) for r in group]
        positive = sum(bool(x) for x in blocks)
        complete = all(map(clean,group))
        for r in group:
            for line in r['sequence'].strip().strip('[]+').split('/'):
                for hit in re.finditer(r'(?=(899|900)-(\d{3})-(\d{3})-(899|900))',line):
                    a,b,c,d = hit.groups()
                    frames.append(dict(start=1+line[:hit.start()].count('-'),segment=' '.join(hit.groups()),
                                       mirror=' '.join(('900' if x=='899' else '899' if x=='900' else x)
                                                       for x in (d,c,b,a)),**r))
        focus = any(c in ('899','900') for b in blocks for c in b)
        if focus or positive>=3 or key=='3615':
            evidence.extend(dict(clean=int(clean(r)),**r) for r in group)
        if positive<2 or not complete or (sum(map(len,blocks))<3 and not focus):
            continue
        pattern = ' | '.join(sorted(r['sequence'].strip() for r in group))
        items.append(dict(key=key,cisi=group[0]['cisi'],site_id=group[0]['site_id'],carrier=group[0]['carrier'],
                          fair=int(all(r['condition'] in GOOD for r in group)),pattern=pattern,
                          candidates=' | '.join(' '.join(b) or '-' for b in blocks),fields=positive,groups=sum(map(len,blocks)),
                          curves=sum(c in ('899','900') for b in blocks for c in b),
                          as_units=curve_values(blocks,1,1),as_places=curve_values(blocks,8,10),
                          flat5=int(balance(blocks,1,1,5)),flat6=int(balance(blocks,1,1,6)),
                          places6=int(balance(blocks,8,10,6)),blocks=blocks))
    return evidence,frames,items


def differences(blocks):
    """Equal totals on two fields. Orient the difference to give +1 curve."""
    if len(blocks)!=2 or sum(c in ('899','900') for b in blocks for c in b)!=1:
        raise ValueError(blocks)
    x = [0,0,0]
    for sign,block in zip((1,-1),blocks,strict=True):
        for code in block:
            if code in ('899','900'):
                x[2]+=sign
            else:
                x[{'00':0,'03':1}[code[:2]]]+=sign*int(code[-1])
    return tuple(i*x[2] for i in x)


def ratios(items):
    """Cross products solve pairs of homogeneous constraints without bounds on the values."""
    equations = {}
    for r in items:
        if r['curves']==1:
            key = r['pattern']
            if key not in equations:
                equations[key] = ([],differences(r['blocks']))
            equations[key][0].append(r['cisi'])
    cases = [(' '.join(sorted(names)),values) for names,values in equations.values()]
    cases.append(('M77 4520',differences([('900','005'),('033',)])))
    for (a,x),(b,y) in combinations(cases,2):
        if {a,b}=={'H-930','M77 4520'}:
            continue
        w = [x[i]*y[j]-x[j]*y[i] for i,j in ((1,2),(2,0),(0,1))]
        g = gcd(*w)
        if g and next(i for i in w if i)<0:
            g = -g
        triple = [i//g for i in w] if g else []
        yield dict(first=a,second=b,short1=x[0],tall1=x[1],short2=y[0],tall2=y[1],
                   ratio=' '.join(map(str,triple)),status='same equation' if not triple else
                   'positive' if min(triple)>0 else 'no positive solution')


def grid(items):
    broad = [r for r in items if r['curves']]
    items = [r for r in items if r['groups']>=3]
    for label,rows in [('including_pairs',broad),('all',items),('fair',[r for r in items if r['fair']]),
                       ('other',[r for r in items if r['cisi'] not in ('M-331','H-904')])]:
        forms = {r['pattern']:r for r in rows}.values()
        for s,t in ((1,1),(8,10)):
            for v in range(1,13):
                positives = [r for r in forms if balance(r['blocks'],s,t,v)]
                yield dict(sample=label,short=s,tall=t,curve=v,designs=len(forms),balanced=len(positives),
                           curve_designs=sum(r['curves']>0 for r in forms),
                           balanced_curve=sum(r['curves']>0 for r in positives),
                           examples=' '.join(sorted(r['cisi'] for r in positives)))


def exchanges(lines):
    """Exhaust all strictly different tablet assignments within each site. No grid refit."""
    groups = defaultdict(dict)
    for row in lines:
        a = groups[row['site_id']].setdefault(row['pid'],[0,0])
        a[bool(row['marker'])] += row['disz']+row['u']*10+row['gesz2']*60
    for site,group in sorted(groups.items()):
        for pid,(amount,total) in sorted(group.items()):
            yield dict(site_id=site,pid=pid,original=int(amount==total),alternates=len(group)-1,
                       matches=sum(amount==x[1] for p,x in group.items() if p!=pid))


def exceptional():
    """M-331 only. Fuls reads the isolated curve in tens and the single stroke as a unit."""
    for f in (0,6,60):
        for unit in (1,8):
            for v in (5,6):
                a,b,d = 4*8+5,10*v+unit,3*8
                flank = f//6*v
                yield dict(single=unit,curve=v,each_flank=flank,A=a,B=b,D=d,F=2*flank,
                           difference=b-(a+d+2*flank),equal=int(b==a+d+2*flank))


def compute():
    index=Inventory('development')
    lines,controls=control(index)
    evidence,frames,items=designs(index)
    scores=list(grid(items))
    pairs=list(ratios(items))
    for row in items:
        del row['blocks']
    return dict(lines=lines,controls=controls,exchanges=list(exchanges(lines)),recovery=list(recovery(controls)),fields=evidence,
                frames=frames,objects=items,ratios=pairs,scores=scores,choices=list(exceptional()))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    for name,rows in compute().items():
        data=render(rows)
        dest=DIR/(name+'.csv')
        if args.write:
            dest.write_bytes(data)
        elif data!=dest.read_bytes():
            raise ValueError(name)
        print(name,len(rows))


if __name__=='__main__':
    main()
