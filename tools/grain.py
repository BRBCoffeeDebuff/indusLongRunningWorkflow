"""Study 153. Check the fork reading only against the development inventory."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
import io
import re

from inventory_access import Inventory, ATF, DIR as INVENTORY, select_editions
from inventory_register import ROOT, COLUMNS

DIR = ROOT/'docs/studies/153-grain'
GOOD = {'Good', 'Fair', 'Fine'}
FORKS = ('390','405','407','408')
MARK = re.compile('0([03])([1-9])')
HOUSE = {
    # Dales, Kenoyer et al. Figs. 13.40, 13.46. Lot suffixes retained.
    'a':('1578','3038-1',1,'south pit','steatite seal'),
    'b':('1672','3063-5',1,'north pit','terracotta cone'),
    'c':('1594','3064-10',2,'seal and token point','steatite seal fragment'),
    'd':('1690','3064-11',2,'seal and token point','steatite token'),
    'e':('1712','3255-4',3,'east','steatite token'),
    'f':('1627','3255-1',3,'south','faience token'),
    'g':('1597','3157-1',3,'west','faience token'),
    'h':('1592','3042-4',3,'west','faience token'),
    'i':('1595','3155-3',3,'central cluster','faience token'),
    'j':('1596','3155-4',3,'central cluster','faience token'),
    'k':('1593','3064-9',3,'central cluster','faience token'),
}
CONTROLS = [('ban2','sze'), ('barig','sze'), ('ban2','kasz'), ('barig','kasz'),
            ('ban2','i3-gesz'), ('disz','udu')]


def records(index,collection):
    for sid,parts in sorted(index.data.items()):
        for uid,part in sorted(parts.items()):
            if part['collection']!=collection:
                continue
            if part['split']!='development' or part['columns']!=COLUMNS[collection]:
                raise ValueError(uid)
            for r in part['records']:
                yield dict(zip(COLUMNS[collection],r,strict=True),site_id=sid,section=uid)


def tokens(r):
    seq = r['sequence'].strip()
    if r['complete']=='Y' and re.fullmatch(r'\+\d{3}(-\d{3})*\+',seq):
        t = tuple(seq[1:-1].split('-'))
        if not {'999','000'}.intersection(t):
            return t
    return ()


def fields_by_object(rows):
    out = defaultdict(list)
    for r in rows:
        out[r['field'].split('.')[0]].append(r)
    return out


def house(rows):
    harappa = [r for r in rows if r['site_id']=='I19']
    out = []
    for panel,(no,lot,room,plan,kind) in HOUSE.items():
        hit = [r for r in harappa if re.match('H90-'+no+r'(?!\d)',r['excavation'])]
        if len({r['cisi'] for r in hit})!=1 or any(r['room_grid']!=str(room)+'-' for r in hit):
            raise ValueError(panel)
        for r in sorted(hit,key=lambda x:x['field']):
            out.append(dict(panel=panel,find='H90-'+no,lot_item=lot,room=room,plan=plan,
                            reported=kind,**r))
    return out


def occurrences(t):
    for i,(a,b) in enumerate(zip(t,t[1:])):
        if a in FORKS and MARK.fullmatch(b):
            yield a,i+1,'after'
        if b in FORKS and MARK.fullmatch(a):
            yield b,i,'before'


def hits(rows):
    out = []
    for r in rows:
        t = tokens(r)
        for fork,j,order in occurrences(t):
            pattern = list(t)
            pattern[j] = pattern[j][:2]+'?'
            out.append(dict(fork=fork,marks=order,position=j+1,
                            height='short' if t[j][1]=='0' else 'tall',count=int(t[j][-1]),
                            pattern=' '.join(pattern),length=len(t),**r))
    return sorted(out,key=lambda r:(r['pattern'],r['count'],r['field']))


def groups(events):
    for label,good in [('all',False),('fair_up',True)]:
        for fork in FORKS:
            for order in ('after','before'):
                for size in ('pair','longer'):
                    cases = [r for r in events if r['fork']==fork and r['marks']==order and
                             (r['length']==2)==(size=='pair') and (not good or r['condition'] in GOOD)]
                    p = defaultdict(set)
                    for r in cases:
                        p[r['pattern']].add(r['count'])
                    yield dict(grade=label,fork=fork,marks=order,form=size,
                               fields=len({r['field'] for r in cases}),
                               lines=len({r['sequence'].strip() for r in cases}),
                               patterns=len(p),changing=sum(len(v)>1 for v in p.values()),
                               substitutions=' | '.join(k+' = '+digits(v) for k,v in sorted(p.items()) if len(v)>1))


def digits(s):
    return ' '.join(map(str,sorted(set(s))))


def neighbours(rows):
    """Remove the tablet itself. Do not treat the two transcriptions as two witnesses."""
    others = [(r,tokens(r)) for r in rows if r['cisi']!='H-2186']
    for grade in ('all','fair_up'):
        for target in ('390 004','004 155','155 390','390 004 155','004 155 390'):
            q = tuple(target.split())
            keep = [(r,t) for r,t in others if (grade=='all' or r['condition'] in GOOD)
                    and any(t[i:i+len(q)]==q for i in range(len(t)-len(q)+1))]
            yield dict(grade=grade,fragment=target,fields=len(keep),
                       sites=len({r['site_id'] for r,_ in keep}),lines=len({t for _,t in keep}),
                       alone=sum(t==q for _,t in keep),tablets=sum(r['carrier'].startswith('TAB') for r,_ in keep),
                       matching_fields=' '.join(sorted(r['field'] for r,_ in keep)))


def opposite(t):
    if len(t)==2 and '700' in t:
        n=t[1] if t[0]=='700' else t[0]
        if re.fullmatch('03[1-9]',n):
            return int(n[2])


def tablets(rows):
    for key,group in sorted(fields_by_object(rows).items()):
        if not group[0]['carrier'].startswith('TAB'):
            continue
        for r in group:
            if tokens(r)[:2]!=('390','004'):
                continue
            other = [x for x in group if x is not r]
            count = opposite(tokens(other[0])) if len(other)==1 else None
            yield dict(**r,other=' | '.join(x['sequence'] for x in other),
                       other_tall=count if count else 'unknown')


def comparisons(rows):
    """One vote per complete Harappa field pair. Drop ambiguous counts per main line."""
    by_shape = defaultdict(lambda:defaultdict(set))
    for group in fields_by_object(rows).values():
        if len(group)!=2 or group[0]['site_id']!='I19' or group[0]['carrier'] not in ('TAB:B','TAB:I'):
            continue
        for a,b in (group,group[::-1]):
            t,n = tokens(a),opposite(tokens(b))
            if len(t)<3 or not n or any(r['condition'] not in GOOD for r in (a,b)):
                continue
            by_shape[a['carrier']][t].add(n)
    for kind,store in sorted(by_shape.items()):
        for length in sorted({len(t) for t in store if t[:2]==('390','004')}):
            for test in (True,False):
                cases = [s for t,s in store.items() if len(t)==length and (t[:2]==('390','004'))==test]
                c = Counter(next(iter(s)) for s in cases if len(s)==1)
                yield dict(carrier=kind,length=length,opening='390 004' if test else 'other',
                           designs=len(cases),ambiguous=len(cases)-sum(c.values()),usable=sum(c.values()),
                           two=c[2],four=c[4],other=sum(c.values())-c[2]-c[4])


def eligible(r):
    return (r['type'],r['material'],r['period'],r['language'],r['genre'],r['atf'],r['qualification'])==(
        'tablet','clay','Ur III (ca. 2100-2000 BC)','Sumerian','Administrative','lines','')


def lines(section):
    """Conservative subset of numbered ATF lines on named faces, with no broken signs."""
    face = ''
    for i,line in enumerate(section.decode('utf-8').splitlines(),1):
        if line.startswith('@') and not line.startswith('@column '):
            face = line[1:].strip()
        if face not in ('obverse','reverse'):
            continue
        m = re.fullmatch(r'(\d+)\.\s+([1-9])\(([a-z0-9]+)\)\s+([a-z0-9-]+)( .*)?',line.strip())
        if not m or (m[3],m[4]) not in CONTROLS:
            continue
        if re.search(r'[\[\]#!?<>*{};:/+]|\.{2}|(?:^|[- ])x(?:[- ]|$)',line):
            continue
        rest = ' '.join((m[4]+(m[5] or '')).split())
        yield dict(face=face,number=m[1],atf_row=i,count=int(m[2]),notation=m[3],next_word=m[4],rest=rest)


def controls(index):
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
        raise ValueError('edition checksum')
    editions = defaultdict(list)
    for p,s in select_editions(ids,content):
        editions[p].append(s)
    if editions.keys()!=ids.keys():
        raise ValueError('missing editions')
    events = []
    for pid,sections in sorted(editions.items()):
        if len(sections)==1:
            for e in lines(sections[0]):
                events.append(dict(pid=pid,site_id=ids[pid]['site_id'],**e))
    out = []
    for unit,word in CONTROLS:
        rows = [e for e in events if (e['notation'],e['next_word'])==(unit,word)]
        pats = defaultdict(lambda:defaultdict(set))
        for e in rows:
            pats[e['rest']][e['count']].add(e['pid'])
        # Distinct numbers and distinct IDs. A single ledger cannot satisfy the test alone.
        change = [k for k,v in pats.items() if len(v)>1 and len(set.union(*v.values()))>1]
        triples = [k for k,v in pats.items() if {3,4,5}<=v.keys() and
                   any(len({a,b,c})==3 for a in v[3] for b in v[4] for c in v[5])]
        out.append(dict(eligible=len(ids),duplicate_ids_skipped=sum(len(v)>1 for v in editions.values()),
                        notation=unit,next_word=word,lines=len(rows),ids=len({e['pid'] for e in rows}),
                        sites=len({e['site_id'] for e in rows}),counts=digits(e['count'] for e in rows),
                        patterns=len(pats),changing=len(change),three_four_five=len(triples),
                        triple_examples=' | '.join(sorted(triples)[:5])))
    return out,events


def broken_comparison(rows):
    """Include fragmentary and other endings for audit. Only clean final positions vote."""
    for r in rows:
        s=r['sequence'].strip()
        for match in re.finditer(r'(?<!\d)(\d{3})-(0[03][1-9])-002-(817|820|861)(?!\d)',s):
            t=tokens(r)
            previous,stroke,end=match.groups()
            vote=bool(t and len(t)>=4 and match.end()==len(s)-1)
            yield dict(previous=previous,stroke=stroke,end=end,length=len(t) if t else '',
                       use='yes' if vote else 'no',**r)


def sensitivity(candidates):
    for label,syms in [('820',('820',)),('817 or 861',('817','861'))]:
        for stroke in ('032','003 004 005'):
            for mode in ('all','fair_up','square_fair_up','length_6_7','omit_I42','only_I42'):
                keep=[r for r in candidates if r['use']=='yes' and r['end'] in syms and
                      r['stroke'] in stroke.split() and
                      (not mode.endswith('fair_up') or r['condition'] in GOOD) and
                      (mode!='square_fair_up' or r['carrier']=='SEAL:S') and
                      (mode!='length_6_7' or r['length'] in (6,7)) and
                      (mode!='omit_I42' or r['site_id']!='I42') and
                      (mode!='only_I42' or r['site_id']=='I42')]
                designs={r['sequence'].strip():r['previous'] for r in keep}
                counts=Counter(designs.values())
                yield dict(end=label,stroke=stroke,scope=mode,fields=len(keep),
                           sites=len({r['site_id'] for r in keep}),designs=len(designs),
                           fish=counts['220'],fork=counts['390'],
                           preceding=' | '.join(f'{k} x {n}' for k,n in sorted(counts.items())))


def witnesses(examples):
    # Short, directly inspectable parallels. Prefer first lines and then lower IDs.
    for notation,word in (CONTROLS[i] for i in (0,2,4,5)):
        used=set()
        for n in (3,4,5):
            choices=[r for r in examples if r['notation']==notation and r['rest']==word and
                     r['count']==n and r['pid'] not in used]
            chosen=min(choices,key=lambda r:(r['site_id']!='N303380',r['atf_row'],r['pid']))
            used.add(chosen['pid'])
            yield dict(**chosen,url='https://cdli.earth/artifacts/'+chosen['pid'][1:])


def compute():
    index=Inventory('development')
    indus=list(records(index,'indus'))
    if len(indus)!=5314 or len({r['field'] for r in indus})!=len(indus):
        raise ValueError('changed field inventory')
    events=hits(indus)
    runs,examples=controls(index)
    candidates=list(broken_comparison(indus))
    return dict(house=house(indus),positions=events,patterns=list(groups(events)),
                neighbours=list(neighbours(indus)),tablets=list(tablets(indus)),
                comparison=list(comparisons(indus)),controls=runs,lines=examples,
                fragments=candidates,sensitivity=list(sensitivity(candidates)),
                witnesses=list(witnesses(examples)))


def render(rows):
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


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
