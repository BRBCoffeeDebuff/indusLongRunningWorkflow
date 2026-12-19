"""Study 116. Short strokes on seals, sealings and tablets."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from pathlib import Path

from boundaries import GOOD, read
from metal import runs, has
from recount import STUDIES

ROOT = STUDIES / '116-strokes'
MARKS = {'001','002','003','004','005','006','007','008','009'}
ENDS = ('820','817','861')


def manual(name):
    with (ROOT/(name+'.csv')).open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def attestations(f, c):
    for k,rr in f.items():
        for r in rr:
            for match in re.finditer(r'(00[1-9])-820',r['text']):
                loc = {'+':'end','[':'break','/':'division'}.get(
                    r['text'][match.end():match.end()+1],'internal')
                d = c.get(k,{})
                yield [k,r['cisi'],r['id'],r['site'],r['type'],r['condition'],
                       d.get('excavation',''),d.get('id_no',''),r['area-section'],r['depth'],
                       match[1],loc,r['text'],d.get('text_code','')]


def dk(f, c):
    weights = manual('weights')
    for k,rr in f.items():
        a = c.get(k,{})
        if a.get('area')!='DK' or not a['section'].startswith('G'):
            continue
        r = rr[0]
        if not r['type'].startswith('SEAL'):
            continue
        b,h,m,l = (a[x].strip() for x in ('block','house','room','depth'))
        possible = bool(b and m and l)
        same = [w for w in weights if b==w['block'] and m==w['room']]
        near = [w['dk'] for w in same if (not h or not w['house'] or h==w['house'])
                and l and abs(float(l)-float(w['level']))<=1.00001]
        end = re.search(r'(\d{3})-(\d{3})\+$',r['text'])
        known = bool(end and not {'000','999'} & set(end.groups()))
        one,two = [int(has(runs(rr),(s,'820'))) for s in ('001','002')]
        yield [k,r['cisi'],a['excavation'],b,h,m,l,r['condition'],r['text'],one,two,int(known),
               int(possible),' '.join(w['dk'] for w in same),' '.join(near)]


def screen(rows):
    for label in ['all','readable','fair_readable']:
        for group in ['one','two','neither']:
            chosen = [r for r in rows if (r[9] if group=='one' else r[10] if group=='two'
                      else not (r[9] or r[10])) and (label=='all' or r[11])
                      and (label!='fair_readable' or r[7] in GOOD)]
            placed = [r for r in chosen if r[12]]
            yield [label,group,len(chosen),len(placed),
                   sum(bool(r[13]) for r in placed),sum(bool(r[14]) for r in placed),
                   ' '.join(r[1] for r in placed if r[14])]


def frames(designs, terminal=True):
    """Hold the prefix and suffix (if present) fixed. Count each full text once per position."""
    groups = defaultdict(set)
    for q in sorted(set(designs)):
        for i in range(len(q)-1):
            if terminal and i!=len(q)-2:
                continue
            if q[i] in MARKS and q[i+1] in ENDS:
                groups[q[:i],q[i+2:]].add(q[i:i+2])
    return groups


def distribution(t):
    for pool in ['all','fair_plus','seals','tablets','Harappa','Mohenjo-daro','other']:
        designs = {q for q,k,s,m,g in t if pool=='all' or (pool=='fair_plus' and g in GOOD)
                   or (pool=='seals' and m=='SEAL') or (pool=='tablets' and m=='TAB')
                   or pool==s or (pool=='other' and s not in ('Harappa','Mohenjo-daro'))}
        for terminal in (True,False):
            clusters = frames(designs,terminal)
            counts = Counter(pair for pairs in clusters.values() for pair in pairs)
            for end in ENDS:
                choices = [p for p in clusters.values() if any(z==end for x,z in p)]
                yield [pool,'end' if terminal else 'any',end,len(designs),counts['001',end],
                       counts['002',end],sum(v for (x,z),v in counts.items() if z==end and int(x)>2),
                       sum(('001',end) in p and ('002',end) in p for p in choices),
                       sum(('002',end) in p and any(x=='002' and z!=end for x,z in p) for p in choices)]


def variants(t,f):
    index = defaultdict(set)
    for q,k,*_ in t:
        index[q].add(f[k][0]['cisi'])
    for (left,right),pairs in frames(index,False).items():
        if len(pairs)<2:
            continue
        for p in sorted(pairs):
            yield [' '.join(left),*p,' '.join(right),' '.join(sorted(index[left+p+right]))]


def lothal(f):
    by_id = {rr[0]['cisi']:rr for rr in f.values() if rr[0]['site']=='Lothal'}
    for a in manual('impressions'):
        rr = by_id.get(a['piece'],[])
        q = runs(rr)
        pair = ' '.join(sorted({u for s in q for j,u in enumerate(s)
                                if j and s[j-1]=='002' and u in ENDS}))
        yield [a['piece'],int(a['impressions']),a['stamp'],int(any('002' in s for s in q)),
               pair,int(any(s.endswith('-002-820+') for s in (r['text'] for r in rr))),
               ' '.join(r['text'] for r in rr)]


def impression_test(rows):
    for label,choose in [
        ('all',lambda r:True),('coded_002',lambda r:r[3]),
        ('002_trio',lambda r:r[4]),('002_wheel',lambda r:'820' in r[4]),
        ('002_wheel_end',lambda r:r[5])]:
        for scope in ['all','without_elephant','unassigned']:
            take = [r for r in rows if choose(r) and (scope=='all' or
                    (scope=='without_elephant' and 'E' not in r[2]) or not r[2])]
            yield [label,scope,len(take),sum(r[1]==1 for r in take),sum(r[1]==2 for r in take),
                   sum(r[1]>2 for r in take)]
    for die in sorted({d for r in rows for d in r[2].split()}):
        take = [r for r in rows if die in r[2].split()]
        yield ['same_stamp',die,len(take),sum(r[1]==1 for r in take),sum(r[1]==2 for r in take),
               sum(r[1]>2 for r in take)]


def gaps(f):
    for k,rr in f.items():
        for r in rr:
            q = r['text']
            if (re.search(r'520-\d{3}-002-(820|861|817|000)',q) or
                '520-070' in q or '798-001-820' in q or '240-798-002' in q):
                yield [k,r['cisi'],r['site'],r['type'],r['condition'],q]


def deletions(t,f):
    by_text = defaultdict(set)
    for q,k,*_ in t:
        by_text[q].add(k)
    for q,keys in sorted(by_text.items()):
        if len(q)<3 or q[-1] not in ENDS or q[-2] not in MARKS:
            continue
        for label,x in [('strokes',q[:-2]+q[-1:]),('final',q[:-1]),('both',q[:-2])]:
            short = by_text.get(x,set())-keys
            if short:
                yield [' '.join(q),' '.join(f[k][0]['cisi'] for k in sorted(keys)),
                       label,' '.join(x),' '.join(f[k][0]['cisi'] for k in sorted(short)),
                       ' '.join(str(k) for k in sorted(short))]


def endings(t):
    for label in ['all','fair_plus','Harappa','Mohenjo-daro','other']:
        design = {q for q,k,s,m,g in t if len(q)>=2 and (label=='all' or
                  (label=='fair_plus' and g in GOOD) or s==label or
                  (label=='other' and s not in ('Harappa','Mohenjo-daro')))}
        for n in ['001','002']:
            eligible = {q for q in design if q[-2]==n}
            wheel = {q for q in eligible if q[-1]=='820'}
            yield [label,n,len(eligible),len(wheel),sum(q[-1] in ENDS for q in eligible),
                   sum(q[:-2]+(('002' if n=='001' else '001'),'820') in design for q in wheel),
                   sum(q[:-2]+('820',) in design for q in wheel),
                   sum(q[:-2] in design for q in wheel)]


def singles(t, f):
    # Expose the entire choice set for 001, including a visually doubled wheel.
    by_design = defaultdict(list)
    for q,k,s,m,g in t:
        if len(q)>=2 and q[-2]=='001':
            by_design[q].append((k,s,m,g))
    for q,items in sorted(by_design.items()):
        keys = sorted({k for k,s,m,g in items})
        yield [' '.join(q),q[-1],int(q[-1] in ENDS),int(q[-1]=='820'),
               ' '.join(map(str,keys)),' '.join(f[k][0]['cisi'] for k in keys),
               ' '.join(sorted({s for k,s,m,g in items})),
               ' '.join(sorted({m for k,s,m,g in items})),
               int(any(g in GOOD for k,s,m,g in items))]


def transfer(t, high=False):
    """Compare seal designs with whole tablet fields in the same quality pool."""
    tabs, seals = defaultdict(set), defaultdict(set)
    for q,k,s,m,g in t:
        if high and g not in GOOD:
            continue
        if m=='SEAL':
            seals[q].add(k)
        elif m=='TAB':
            tabs[q].add(k)
    return seals, tabs


def bridges(t, f):
    def companions(key, target):
        return ' '.join(r['text'] for r in f[key] if r['text']!='+'+'-'.join(target)+'+')
    for high in (False,True):
        seals, tabs = transfer(t, high)
        for q,keys in sorted(seals.items()):
            if len(q)<4:
                continue
            group = 'selected' if q[-2] in ('001','002') and q[-1] in ENDS else 'other'
            if group=='other' and len(q)<6:
                continue
            for k in sorted(keys):
                for j in sorted(tabs.get(q[:-2],())):
                    yield ['fair_plus' if high else 'all', group, ' '.join(q[:-2]), ' '.join(q[-2:]),
                           k,f[k][0]['cisi'],companions(k,q),j,f[j][0]['cisi'],companions(j,q[:-2])]


def cuts(t):
    for high in (False,True):
        seals, tabs = transfer(t, high)
        for length in range(4,max(map(len,seals))+1):
            lines = {q for q in seals if len(q)==length}
            special = {q for q in lines if q[-2] in ('001','002') and q[-1] in ENDS}
            for label,group in [('selected',special),('other',lines-special)]:
                for n in (1,2,3):
                    hit = {q for q in group if q[:-n] in tabs}
                    yield ['fair_plus' if high else 'all',length,label,n,len(group),
                           len(hit),len({q[:-n] for q in hit})]


def matched_tablets(t,f):
    # Enumerate sides ending in the trio. Test a missing stroke with the far side unchanged.
    by_key = defaultdict(list)
    for q,k,s,m,g in t:
        if m=='TAB' and len(f[k])==2:
            by_key[k].append(q)
    pairs = defaultdict(set)
    for k,fields in by_key.items():
        if len(fields)==2:
            pairs[tuple(fields)].add(k)
            pairs[tuple(fields[::-1])].add(k)
    for (q,b),keys in sorted(pairs.items()):
        if len(q)<3 or q[-1] not in ENDS or q[-2] not in MARKS:
            continue
        x = q[:-2]+q[-1:]
        shorter = pairs.get((x,b),set())-keys
        for k in sorted(keys):
            r = f[k][0]
            yield [k,r['cisi'],r['condition'],r['site'],r['type'],' '.join(b),' '.join(q),
                   ' '.join(x),' '.join(f[j][0]['cisi'] for j in sorted(shorter))]


def mode(counts):
    return sorted(x for x,n in counts.items() if n==max(counts.values()))


def holdout(t):
    """Score modal endings learned outside a site, removing repeated test designs."""
    for grade in ('all','fair_plus'):
        for test in ('trio','open'):
            sites = defaultdict(set)
            for q,k,s,m,g in t:
                if s=='Unknown' or (grade=='fair_plus' and g not in GOOD):
                    continue
                if len(q)>=2 and q[-2] in ('001','002') and (test=='open' or q[-1] in ENDS):
                    sites[s].add(q)
            for s,targets in sorted(sites.items()):
                training = set.union(*(a for site,a in sites.items() if site!=s))-targets
                baseline = mode(Counter(q[-1] for q in training))
                for marker in ('001','002'):
                    cases = {q for q in targets if q[-2]==marker}
                    if not cases:
                        continue
                    pred = mode(Counter(q[-1] for q in training if q[-2]==marker))
                    def points(guesses):
                        return round(sum(q[-1] in guesses for q in cases)/len(guesses),5) if guesses else 0
                    yield [grade,test,s,marker,len(cases),len(training),' '.join(baseline),
                           ' '.join(pred),points(baseline),points(pred)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    f,c,t = read(args.folder)

    def table(name,header,rows):
        result = io.StringIO()
        writer = csv.writer(result,lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)
        path = ROOT/(name+'.csv')
        if args.write:
            path.write_text(result.getvalue())
        elif result.getvalue()!=path.read_text():
            raise ValueError('Mismatch in '+name)

    local = list(dk(f,c))
    clay = list(lothal(f))
    table('wheels','key object field site type grade excavation reference area depth strokes position text first_in_js',
          attestations(f,c))
    table('dk','key object excavation block house room level grade first one two end_known placed same_room close',
          local)
    table('proximity','filter group keys placed room close matches',screen(local))
    table('forms','pool position final designs one two higher one_two_exchange two_final_exchange',distribution(t))
    table('exchanges','before strokes final after objects',variants(t,f))
    table('lothal','object impressions stamps has_002 next_among_three wheel_end fields',clay)
    table('counts','test subset pieces once twice more',impression_test(clay))
    table('parallels','key object site type grade field',gaps(f))
    table('deletions','full objects omit shorter parallels parallel_keys',deletions(t,f))
    table('endings','pool strokes endings wheel among_trio other_stroke no_stroke stem_min_two',endings(t))
    table('singles','design final among_three wheel keys objects sites media fair_plus',singles(t,f))
    table('bridges','grade group body ending seal_key seal other_on_seal tablet_key tablet other_on_tablet',bridges(t,f))
    table('cuts','grade length group remove designs hits distinct_bodies',cuts(t))
    table('matched','key object grade site type opposite target prediction matches',matched_tablets(t,f))
    table('prediction','grade choice site marker trials training baseline conditioned base_score score',holdout(t))
    print('Checked fifteen tables for Study 116.')


if __name__=='__main__':
    main()
