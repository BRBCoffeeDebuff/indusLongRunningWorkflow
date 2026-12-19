"""Study 117. Tablet readings, the other face, and objects at the same location."""
import argparse
import csv
import io
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

from boundaries import GOOD, read
from metal import runs
from recount import STUDIES

ROOT = STUDIES / '117-companions'
START = ('740','690','435')
LINE = START + ('255',)
FISH = LINE + ('231',)
BACK = ('749','479')
DROP = {2465}  # Digital reconstruction from the C3 type drawing, with conflicting ID.


def string(seq):
    return ' '.join(seq)


def record(f, k):
    return f[k][0]['cisi']


def marks(q, n):
    return {seq[i:i+n] for seq in q for i in range(len(seq)-n+1)
            if not {'000','999'}.intersection(seq[i:i+n])}


def common(x,y):
    """Longest shared contiguous text, stopping at damage. Resolve ties lexically."""
    best = ()
    for n in range(1,1+min(max(map(len,x),default=0),max(map(len,y),default=0))):
        same = marks(x,n) & marks(y,n)
        if not same:
            break
        best = min(same)
    return best


def address(d):
    section = d.get('section','').strip()
    if section.startswith('G') and d.get('area')=='DK':
        section='G'
    return (d.get('area',''),section,*(d.get(s,'').strip() for s in ['block','house','room','depth']))


def colocated(a,b):
    return a[:3]==b[:3] and a[4]==b[4]


def level(a,b):
    if not a[5] or not b[5]:
        return None
    return round(abs(float(a[5])-float(b[5])),3)


def close(a,b):
    return (colocated(a,b) and a[2].isdigit() and a[4].isdigit()
            and (not a[3] or not b[3] or a[3]==b[3])
            and level(a,b) is not None and level(a,b)<=1)


def motif(r):
    m = r['symbol'].split(':')[0]
    return m if m in {'Gaur','Zebu','Goat','Bull1','Rhin','Elep','Hare','Tigr',
                     'Anth','Gavi','Comp','Buff','Bull','CompBull'} else ''


def both(x,y):
    return bool(x and y and x==y)


def room_test(f,c,t):
    copper = [k for k,rr in f.items() if rr[0]['site']=='Mohenjo-daro' and rr[0]['type']=='TAB:C']
    loc = {k:address(c.get(k,{})) for k in f if f[k][0]['site']=='Mohenjo-daro'}
    placed = {k for k,a in loc.items() if a[0] and a[2] and a[4]}
    seals = sorted(k for k in placed if f[k][0]['type'].startswith('SEAL'))
    tabs = sorted(placed.intersection(copper))
    images = {k:motif(f[k][0]) for k in placed}
    clean = defaultdict(list)
    for q,k,*_ in t:
        if len(q)>=2:
            clean[k].append(q)
    raw = {k:runs(f[k]) for k in placed}
    groups = {k:[j for j in seals if colocated(loc[k],loc[j])] for k in tabs}
    inventory, pairs, stats, other = [], [], [], []
    for k in copper:
        inventory.append([k,record(f,k),c.get(k,{}).get('excavation',''),*loc[k],int(k in placed),
                          len(groups.get(k,[])),f[k][0]['symbol'],string(r['text'] for r in f[k])])
    for k in tabs:
        for j in groups[k]:
            a,b=loc[k],loc[j]
            pairs.append([k,record(f,k),j,record(f,j),c[j].get('excavation',''),*b,level(a,b),int(close(a,b)),
                          f[j][0]['symbol'],int(both(images[k],images[j])),
                          string(common(clean[k],clean[j])),string(common(raw[k],raw[j])),
                          string(r['text'] for r in f[j])])
    for pool,seq in [('clean',clean),('inclusive',raw),('images',raw)]:
        for restricted in (False,True):
            def eligible(k):
                if pool=='images':
                    return bool(images[k])
                return bool(marks(seq[k],2))

            def matched(k,j):
                if pool=='images':
                    return int(both(images[k],images[j]))
                return len(common(seq[k],seq[j]))

            for k in tabs:
                near = [j for j in groups[k] if eligible(j) and (not restricted or close(loc[k],loc[j]))]
                if not near or not eligible(k):
                    continue
                # Sample the same number of legible seals in other rooms in this section.
                elsewhere = [j for j in seals if loc[k][:2]==loc[j][:2] and j not in groups[k] and eligible(j)]
                for n in ([1] if pool=='images' else [2,3]):
                    hits = sum(matched(k,j)>=n for j in near)
                    m = sum(matched(k,j)>=n for j in elsewhere)
                    a,b = len(near),len(elsewhere)
                    chance = round(1-comb(b-m,a)/comb(b,a),7) if b>=a else ''
                    stats.append([pool,int(restricted),n,k,record(f,k),a,hits,b,m,chance])
    # Additional comparison across rooms of one recorded house.
    for k in tabs:
        a = loc[k]
        if not a[3] or not a[2].isdigit() or not a[4].isdigit():
            continue
        for j in seals:
            b = loc[j]
            if a[:4]!=b[:4] or b[4]==a[4] or not b[4].isdigit():
                continue
            other.append([k,record(f,k),j,record(f,j),*b,level(a,b),string(common(clean[k],clean[j])),
                          string(common(raw[k],raw[j])),int(both(images[k],images[j]))])
    return inventory,pairs,stats,other


def witnesses(f,c):
    for k,rr in f.items():
        if not any(START in marks([q],3) or ('749',) in marks([q],1) or ('479',) in marks([q],1)
                   or ('255','231') in marks([q],2) for q in runs(rr)):
            continue
        d = c.get(k,{})
        r = rr[0]
        yield [k,r['cisi'],r['site'],r['type'],r['condition'],d.get('excavation',''),r['symbol'],
               int(k in DROP),string(x['text'] for x in rr),d.get('text_code','')]


def completions(t,coppers):
    for scope in ('all','fair_plus','seals','tablets','copper','outside_Mohenjo'):
        pool = {q for q,k,s,m,g in t if k not in DROP and (scope=='all' or
                scope=='fair_plus' and g in GOOD or scope=='seals' and m=='SEAL' or
                scope=='tablets' and m=='TAB' or scope=='outside_Mohenjo' and s not in ('Mohenjo-daro','Unknown')
                or scope=='copper' and m=='TAB' and k in coppers)}
        for prefix in [START,LINE]:
            xs = [q for q in pool if q[:len(prefix)]==prefix]
            choices = Counter(q[len(prefix)] if len(q)>len(prefix) else 'end' for q in xs)
            for z,n in sorted(choices.items()):
                yield [scope,string(prefix),len(xs),z,n]


def twins(t,f,coppers):
    fields = defaultdict(list)
    for q,k,s,m,g in t:
        if k not in DROP and m=='TAB' and len(f[k])==2:
            fields[k].append(q)
    for k,rr in sorted(fields.items()):
        if len(rr)!=2:
            continue
        for a,b in sorted(set([tuple(rr),tuple(reversed(rr))])):
            if (a[:3]==START or a[-2:]==FISH[-2:] or '749' in b or '479' in b
                or (k in coppers and len(a)>=3)):
                yield [k,record(f,k),f[k][0]['type'],f[k][0]['condition'],string(a),string(b),
                       int(a[:3]==START),int('749' in b),int('479' in b)]


def transfer(t, f, coppers):
    """Ask how much an unseen object's first three signs constrain its remainder."""
    for name in ('all','tablets','copper'):
        seq = defaultdict(set)
        for q,k,s,m,g in t:
            if k in DROP or len(q)<4:
                continue
            if name=='all' or name=='tablets' and m=='TAB' or name=='copper' and k in coppers:
                seq[q].add(k)
        by_start = defaultdict(set)
        for q in seq:
            by_start[q[:3]].add(q)
        for q in sorted(seq):
            other = by_start[q[:3]]-{q}
            counts=Counter(a[3] for a in other)
            winners = sorted(x for x,v in counts.items() if v==max(counts.values()))
            pred = winners[0] if len(winners)==1 else ''
            yield [name,string(q),string(record(f,k) for k in sorted(seq[q])),len(other),
                   string(winners),int(bool(pred)),int(pred==q[3]),int(len(counts)==1),
                   int(len(counts)==1 and pred==q[3]),max(counts.values(),default=0)]


def picture_test(f,t):
    for cls in ('SEAL','TAB:B','TAB:C'):
        for subset in ('all','fair_plus'):
            designs = defaultdict(set)
            for q,k,s,m,g in t:
                r=f[k][0]
                if k in DROP or subset=='fair_plus' and g not in GOOD or not (
                    m==cls or r['type']==cls):
                    continue
                designs[q].add(k)
            for q,keys in sorted(designs.items()):
                if LINE not in marks([q],4):
                    continue
                for k in sorted(keys):
                    other = {x for x,jj in designs.items() if x!=q and LINE in marks([x],4)
                             and any(f[j][0]['symbol']==f[k][0]['symbol'] for j in jj)}
                    yield [cls,subset,string(q),k,record(f,k),f[k][0]['symbol'],len(other),
                           string(r['text'] for r in f[k] if r['text']!='+'+'-'.join(q)+'+')]


def stroke_order(q):
    if len(q)!=2 or '700' not in q:
        return ''
    if q[1-q.index('700')] not in {str(i).zfill(3) for i in range(31,40)}:
        return ''
    return 'strokes first' if q[1]=='700' else '700 first'


def relief(f,c,t):
    """Both complete fields of Harappa relief tablets, avoiding a choice of side."""
    fields = defaultdict(list)
    for q,k,s,m,g in t:
        if s=='Harappa' and f[k][0]['type']=='TAB:B' and len(f[k])==2:
            fields[k].append(q)
    for k,rr in sorted(fields.items()):
        if len(rr)==2:
            a,b=sorted(rr,key=lambda q:(q[:3]!=START,-len(q),q))
            short = [q for q in rr if stroke_order(q)]
            direction,cls = '',''
            if short:
                row=next(r for r in f[k] if r['text']=='+'+'-'.join(short[0])+'+')
                direction,cls = row['dir.'], row['class']
            yield [k,record(f,k),string(a),string(b),int(a[:3]==START),
                   string(stroke_order(q) for q in short),direction,cls,
                   c.get(k,{}).get('direction',''),f[k][0]['shape'],f[k][0]['period']]


def order_test(rows):
    """Hold out every partner of a long field together. Count a pairing only once."""
    groups = defaultdict(set)
    for _,_,a,b,_,order,*_ in rows:
        for q,other in [(a,b),(b,a)]:
            if len(q.split())>=3:
                groups[' '.join(q.split()[:3])].add((q,other,order or 'neither'))
    for prefix, pairs in sorted(groups.items()):
        for q,other,order in sorted(pairs):
            counts = Counter(o for d,_,o in pairs if d!=q)
            modes = [x for x,n in counts.items() if n==max(counts.values())]
            pred = modes[0] if len(modes)==1 else ''
            yield [prefix,q,other,order,len(pairs),sum(counts.values()),pred,int(pred==order)]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    f,c,t=read(args.data)
    coppers={k for k,rr in f.items() if rr[0]['type']=='TAB:C'}
    inventory,pairs,stats,other=room_test(f,c,t)
    pairs_h = list(relief(f,c,t))
    for name,head,rows in [
        ('coppers','key tablet number area section block house room depth placed candidates symbol fields',inventory),
        ('pairs','key tablet seal_key seal seal_number area section block house room depth difference close symbol image_hit clean overlap seal_fields',pairs),
        ('controls','pool close minimum key tablet local hits elsewhere matches expected',stats),
        ('houses','key tablet seal_key seal area section block house room depth difference clean overlap image_hit',other),
        ('witnesses','key object site type grade number motif exclude fields first_in_js',witnesses(f,c)),
        ('options','pool prefix designs next count',completions(t,coppers)),
        ('twins','key tablet type grade first companion starts_target has_749 has_479',twins(t,f,coppers)),
        ('prediction','pool design objects others modes unique correct unanimous unanimous_correct votes',transfer(t,f,coppers)),
        ('relief','key tablet first second starts_target order direction class first_direction_js shape period',pairs_h),
        ('order','prefix field other observed pairings remaining prediction correct',order_test(pairs_h)),
        ('images','pool quality design key object symbol other_designs_with_symbol other_fields',picture_test(f,t))]:
        buf=io.StringIO()
        w=csv.writer(buf,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)
        p=ROOT/(name+'.csv')
        if args.write:
            p.write_text(buf.getvalue())
        elif p.read_text()!=buf.getvalue():
            raise ValueError(name+' differs')
    print('Checked eleven Study 117 tables.')


if __name__=='__main__':
    main()
