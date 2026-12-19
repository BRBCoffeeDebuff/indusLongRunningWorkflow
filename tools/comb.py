"""Study 118. Compare like inscriptions with and without catalogue sign 400."""
import argparse
import csv
import io
from collections import Counter, defaultdict
from pathlib import Path

from boundaries import GOOD, read
from companions import stroke_order
from recount import STUDIES

ROOT = STUDIES / '118-comb'
COMB = '400'
FOCUS = ('740', '337', '484')
CITIES = ['Harappa', 'Mohenjo-daro']
MEDIA = ['SEAL', 'TAB']
GROUP = {'335','336','337','338'}
READINGS = {1693: (COMB, *FOCUS)}


def joined(q):
    return ' '.join(q)


def label(f, k):
    return f[k][0]['cisi']+'('+str(k)+')'


def objects(f, keys):
    return joined(label(f,k) for k in sorted(set(keys)))


def set_text(xs):
    return ' | '.join(sorted(set(xs)))


def alternative(t, f):
    """Only the originally unknown fourth sign of H-802 changes in this run."""
    for k,q in READINGS.items():
        assert not any(j==k and x[:3]==q[:3] for x,j,*_ in t)
        r=f[k][0]
        assert r['text']=='+'+'-'.join(q[:-1])+'-000+' and r['cisi']=='H-802'
        yield q,k,r['site'],'TAB',r['condition']
    yield from t


def earlier_count(rows):
    """Try text 4479 with two uprights, leaving order and everything else intact."""
    return [(('700','032') if k==1829 and q==('700','033') else q,k,m) for q,k,m in rows]


def selection(t, site, grade):
    return [(q,k,m) for q,k,s,m,g in t if m in MEDIA
            and (site=='all' or s==site) and (grade=='all' or g.strip() in GOOD)]


def inventory(f,c,t):
    chosen={k for q,k,*_ in t if q[0]==COMB}
    chosen.update({89,125,1124,1574,1693,1822,1829,2230,2536,2887,3530})
    shorter={q[1:] for q,k,_,m,_ in t if q[0]==COMB and m in MEDIA and len(q)>=3}
    chosen.update(k for q,k,_,m,_ in t if m in MEDIA and q in shorter)
    for k,rr in sorted(f.items()):
        if k not in chosen and not any(any(z in r['text'] for z in GROUP) for r in rr):
            continue
        r,d=rr[0],c.get(k,{})
        yield [k,r['cisi'],d.get('m77id',''),r['site'],r['type'],r['condition'].strip(),
               r['material'],r['shape'],r['preservation'],d.get('excavation',''),d.get('id_no',''),
               r['area-section'],r['block-house'],r['room-grid'],r['depth'],r['symbol'],
               r['horizontal(mm)'],r['vertical(mm)'],joined(a['text'] for a in rr)]


def links(f, rows, site, grade, version):
    index = defaultdict(lambda: defaultdict(set))
    for q,k,m in rows:
        if len(q)>=2:
            index[q][m[0]].add(k)
    for q,extended in sorted(index.items()):
        if len(q)<3 or q[1:] not in index:
            continue
        bare = index[q[1:]]
        yield [site,grade,version,q[0],joined(q[1:]),''.join(sorted(bare)),''.join(sorted(extended)),
               *(objects(f,part.get(m,set())) for part in (bare,extended) for m in 'ST')]


def partners(f, rows, site, grade, version):
    fields = defaultdict(set)
    for q,k,m in rows:
        if m=='TAB' and len(f[k])==2:
            fields[k].add(q)
    pairs=defaultdict(lambda: defaultdict(set))
    for k,qq in fields.items():
        for q in qq:
            if stroke_order(q):
                for other in qq-{q}:
                    if len(other)>=2 and not stroke_order(other):
                        pairs[other][q].add(k)
    for seq,xs in sorted(pairs.items()):
        if seq[1:] not in pairs:
            continue
        for a,keys in sorted(pairs[seq[1:]].items()):
            for b,other in sorted(xs.items()):
                count_a = int(a[1-a.index('700')])
                count_b = int(b[1-b.index('700')])
                yield [site,grade,version,seq[0],joined(seq[1:]),joined(a),joined(b),
                       int(a==b),int(count_a==count_b),int(a.index('700')==b.index('700')),
                       objects(f,keys),objects(f,other)]


def prevalence(f, rows, site, grade):
    cases=defaultdict(lambda: defaultdict(set))
    for q,k,m in rows:
        if len(q)<3:
            continue
        for group in {m,f[k][0]['type']}:
            for length in [len(q),'all']:
                cases[group,length][q].add(k)
    for (group,n),d in sorted(cases.items(),key=lambda x:str(x[0])):
        front=[q for q in d if q[0]==COMB]
        yield [site,grade,group,n,len(d),len(front),sum(q[-1]==COMB for q in d),
               sum(COMB in q[1:-1] for q in d),len(set.union(*d.values())),
               len(set().union(*(d[q] for q in front)))]


def matched(rows, site, grade):
    """One entry per design, medium and city. Compare within strata with both media."""
    types={(q,m) for q,_,m in rows if len(q)>=3}
    for test in ['length','length_second','after_740','omit_337']:
        groups=defaultdict(Counter)
        for q,m in types:
            if test=='omit_337' and '337' in q:
                continue
            if test=='after_740' and q[1]!='740':
                continue
            groups[len(q), q[1] if test!='length' else ''][m,q[0]==COMB]+=1
        for (n,b),counts in sorted(groups.items()):
            a,c,d,e=[counts[m,v] for m in ('TAB','SEAL') for v in [True,False]]
            # Two designs with the same non-initial signs can occur in both media.
            yield [site,grade,test,n,b,a,c,d,e,a*e,c*d]


def endings(f,t):
    for group in [('337',),('336','337'),('335','336','337','338')]:
        for grade in ['all','fair_plus']:
            for site in ['all',*CITIES]:
                for m in ['both',*MEDIA]:
                    designs=defaultdict(set)
                    for q,k,s,medium,g in t:
                        if medium not in MEDIA or (m!='both' and medium!=m) or (site!='all' and s!=site):
                            continue
                        if grade!='all' and g.strip() not in GOOD:
                            continue
                        for i in range(1,len(q)):
                            if q[i-1]=='740' and q[i] in group:
                                z=q[i+1] if i+1<len(q) else 'end'
                                designs[z,q].add(k)
                    for (z,q),keys in sorted(designs.items()):
                        yield [joined(group),grade,site,m,z,joined(q),objects(f,keys)]


def related(f,t):
    """Exact frames for the three proposed compounds. 1382 is split by this edition."""
    for sign,needle in [('145',('686',)),('165',('390','403')),('166',('394',))]:
        for q,k,s,m,g in t:
            if k not in {125,2887,3530}:
                continue
            for i in range(len(q)-len(needle)+1):
                if q[i:i+len(needle)]!=needle:
                    continue
                left,right=q[:i],q[i+len(needle):]
                for order in ['whole','one_neighbor','two_neighbors']:
                    if order!='whole' and len(left)+len(right)<1:
                        continue
                    if order=='two_neighbors' and not (left and right):
                        continue
                    # For one neighbor compare immediate left and right separately.
                    contexts=[(left,right)] if order=='whole' else [(left[-1:],right[:1])]
                    if order=='one_neighbor':
                        contexts=[z for z in [(left[-1:],()),((),right[:1])] if any(z)]
                    for a,b in contexts:
                        found=defaultdict(set)
                        for x,j,*_ in t:
                            if j==k:
                                continue
                            for h in range(len(a),len(x)-len(b)):
                                if order=='whole' and (len(x)!=len(a)+len(b)+1 or h!=len(a)):
                                    continue
                                if x[h-len(a):h]==a and x[h+1:h+1+len(b)]==b:
                                    found[x[h]].add(j)
                        yield [sign,joined(needle),label(f,k),joined(q),order,joined(a),joined(b),
                               len(found),joined(sorted(found))]


def majority(groups, leave):
    counts=Counter({code:len(designs-{leave}) for code,designs in groups.items()})
    best=max(counts.values(),default=0)
    winners=[z for z in counts if counts[z]==best and best]
    return winners[0] if len(winners)==1 else ''


def masked(f,t):
    """Control cases exclude the whole M-391 design. Each design votes at most once per choice."""
    keys=defaultdict(set)
    sites=defaultdict(set)
    target=next(q for q,k,*_ in t if k==2887)
    for q,k,site,medium,_ in t:
        if medium=='SEAL':
            keys[q].add(k)
            sites[q].add(site)
    def new():
        return defaultdict(lambda:defaultdict(set))
    left,right,both=new(),new(),new()
    for q in sorted(set(keys)-{target}):
        for a,b in zip(q,q[1:]):
            left[a][b].add(q)
            right[b][a].add(q)
        for a,b,c in zip(q,q[1:],q[2:]):
            both[a,c][b].add(q)
    for q in sorted(keys):
        for pos,(a,b,c) in enumerate(zip(q,q[1:],q[2:]),2):
            if q==target and b!='686':
                continue
            choices={z:d-{q} for z,d in both[a,c].items() if d-{q}}
            if len(choices)!=1:
                continue
            z,support=next(iter(choices.items()))
            if len(support)!=2:
                continue
            x,y=sorted(support)
            yield ['target' if q==target else 'control',objects(f,keys[q]),joined(q),len(q),pos,
                   a,b,c,z,int(z==b),majority(left[a],q),majority(right[c],q),
                   objects(f,keys[x]),objects(f,keys[y]),int('Unknown' not in sites[x] | sites[y] and sites[x].isdisjoint(sites[y]))]


def calibration(t, trials):
    designs={q for q,k,_,m,_ in t if m=='SEAL' and k!=2887}
    for minimum in [3,8]:
        eligible={q for q in designs if len(q)>=minimum}
        for split in [0,1]:
            rows=[r for r in trials if r[0]=='control' and r[3]>=minimum and r[-1]>=split]
            yield [minimum,split,len(eligible),sum(len(q)-2 for q in eligible),len(rows),
                   len({r[2] for r in rows}),len({(r[5],r[7]) for r in rows}),
                   sum(r[9] for r in rows),sum(r[10]==r[6] for r in rows),
                   sum(not r[10] for r in rows),sum(r[11]==r[6] for r in rows),
                   sum(not r[11] for r in rows)]


def output(name, header, rows, write):
    buf=io.StringIO()
    w=csv.writer(buf,lineterminator='\n')
    w.writerow(header.split())
    w.writerows(rows)
    p=ROOT/(name+'.csv')
    if write:
        p.write_text(buf.getvalue())
    elif p.read_text()!=buf.getvalue():
        raise ValueError(name+' differs')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    f,c,t=read(args.data)
    pairs,edges,rate,strata=[],[],[],[]
    for site in ['all',*CITIES]:
        for grade in ['all','fair_plus']:
            rows=selection(t,site,grade)
            rate.extend(prevalence(f,rows,site,grade))
            strata.extend(matched(rows,site,grade))
            changed=earlier_count(rows)
            if changed!=rows:
                pairs.extend(partners(f,changed,site,grade,'two_949'))
            for version,items in [('catalogue',rows),('read_802',selection(alternative(t,f),site,grade))]:
                if version=='read_802' and items==rows:
                    continue
                edges.extend(links(f,items,site,grade,version))
                pairs.extend(partners(f,items,site,grade,version))
    trials=list(masked(f,t))
    for name,head,rr in [
        ('calibration','minimum_length require_disjoint designs positions calls called_designs frames correct left_correct left_blank right_correct right_blank',calibration(t,trials)),
        ('objects','key object m77 site type grade material shape state excavation number area house grid depth image width_mm height_mm fields',inventory(f,c,t)),
        ('links','site grade version extra shared bare extended bare_seals bare_tablets longer_seals longer_tablets',edges),
        ('counts','site grade version extra shared short longer exact same_count same_order bare_tablets longer_tablets',pairs),
        ('rates','site grade type length designs first last internal keys first_keys',rate),
        ('strata','site grade test length second tablet_comb tablet_other seal_comb seal_other forward reverse',strata),
        ('endings','variants grade site medium next design objects',endings(f,t)),
        ('masked','role objects design length position left actual right predicted hit left_only right_only support_a support_b disjoint_sites',trials),
        ('contexts','m77_sign codes object design test left right choices other_codes',related(f,t))]:
        output(name,head,rr,args.write)
    print('Checked nine Study 118 tables.')


if __name__=='__main__':
    main()
