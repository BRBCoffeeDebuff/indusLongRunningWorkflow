"""Study 155. Compare marked goods and fish variants without assigning a language."""
import argparse
import csv
from collections import Counter, defaultdict
import hashlib
import io
import json
from math import comb, fsum
from pathlib import Path
import re
from urllib.request import urlopen

from grain import GOOD, ROOT, records, render, tokens
from inventory_access import Inventory
from knowledge_graph import load

DIR = ROOT/'docs/studies/155-environment'
SITES = {'Harappa':'I19', 'Lothal':'I33', 'Mohenjo-daro':'I42'}
LB = ('https://raw.githubusercontent.com/InsiderPhD/Linear-B-Dataset/'
      '50099082190f2b0b98ad5e15fc35cfed51161587/tablet-sets/tablets.csv')
LB_HASH = '0a1e6acaabf73b8232fab89e95fc64024202027f4681f20cf71d2084cd2da0ea'
FORMS = ('ku6','ab2','udu','gu4','sze','i7','e2','a-sza3','ki')


def codebook(db):
    grouped=defaultdict(set)
    for uid,p in db.execute("SELECT id,properties FROM nodes WHERE kind='conceptual_lexeme'"):
        x=json.loads(p)
        label=x.get('symbolic_label','')
        if label.startswith(('STROKE.','TALLY.')):
            grouped[label.split('.')[0]].add(x['sign'])
    fish={r[0].split(':')[-1] for r in db.execute("""SELECT src FROM edges
          WHERE kind='assigned_visual_family' AND dst='pictographic_family:fish'""")}
    if tuple(map(len,(fish,grouped['STROKE'],grouped['TALLY'])))!=(20,13,3):
        raise ValueError('Changed codebook')
    return fish,grouped['STROKE'],grouped['TALLY']


def corpora(db,index):
    sites={u[16:]:v[5:] for u,v in db.execute("""SELECT src,dst FROM edges
      WHERE kind='site' AND src LIKE 'artifact_record:%' AND
      dst IN ('site:Harappa','site:Lothal','site:Mohenjo-daro')""")}
    base=defaultdict(list)
    for i,m,t in db.execute("""SELECT id,carrier,template FROM catalog WHERE reason='clean'
                                 AND carrier IN ('SEAL','TAB') ORDER BY id"""):
        if str(i) in sites:
            seq=tuple(t.split())
            base[SITES[sites[str(i)]],m,min(seq,seq[::-1])].append(str(i))
    full=defaultdict(list)
    fields={}
    for r in records(index,'indus'):
        m=r['carrier'].split(':')[0]
        t=tokens(r)
        if r['site_id'] not in SITES.values() or m not in ('SEAL','TAB') or not t:
            continue
        full[r['site_id'],m,min(t,t[::-1])].append(r['field'])
        fields[r['field']]=r
    return base,full,fields


def probability(n,hits,draws):
    """At least one hit, sampling distinct positions."""
    if not 0<=draws<=n or not 0<=hits<=n:
        raise ValueError((n,hits,draws))
    return 1-comb(n-hits,draws)/comb(n,draws)


def convolve(p,q):
    a=[0.]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        if x:
            for j,y in enumerate(q):
                a[i+j]+=x*y
    return a


def hyper(n,k,d):
    return [comb(k,i)*comb(n-k,d-i)/comb(n,d) for i in range(d+1)]


def tails(dist,obs):
    return min(1.,2*min(fsum(dist[:obs+1]),fsum(dist[obs:])))


def holm(rows,raw,name):
    previous=0
    for i,r in enumerate(sorted(rows,key=lambda r:r[raw])):
        previous=max(previous,min(1.,(len(rows)-i)*r[raw]))
        r[name]=previous


def contact(targets,numbers,n,blocked=None):
    if blocked is None:
        blocked=targets
    if numbers & blocked or targets-blocked:
        raise ValueError('Overlap')
    nearby={i+j for i in targets for j in (-1,1) if 0<=i+j<n}-blocked
    return int(bool(numbers & nearby)),probability(n-len(blocked),len(nearby),len(numbers))


def adjtest(pairs):
    values=[1.]
    for _,p in pairs:
        values=convolve(values,[1-p,p])
    seen=sum(a for a,_ in pairs)
    return dict(mixed=len(pairs),touch=seen,touch_expected=fsum(b for _,b in pairs),
                variable=sum(0<p<1 for _,p in pairs),touch_p=tails(values,seen))


def positions(t,group):
    return {i for i,c in enumerate(t) if c in group}


def statistics(sample,rows,fish,marks,mode):
    """Rows are unique within site and physical medium."""
    overall,variants=[],[]
    for medium in ('SEAL','TAB'):
        strata=defaultdict(list)
        single=defaultdict(list)
        for s,m,t in sorted(rows):
            if m!=medium:
                continue
            f,b=positions(t,fish),positions(t,marks)
            key=s,len(t)
            strata[key].append((t,f,b))
            if len(f)==1:
                single[key].append((t,f,b))
        expected=adjusted=0
        cnt=Counter()
        adjacent=[]
        for (s,n),group in strata.items():
            capacity=sum(n-len(f) for t,f,b in group)
            stroke_count=sum(len(b) for t,f,b in group)
            lines=sum(bool(b) for t,f,b in group)
            for t,f,b in group:
                cnt[bool(f),bool(b)]+=1
                if f:
                    expected+=lines/len(group)
                    adjusted+=probability(capacity,stroke_count,n-len(f))
                    if b:
                        adjacent.append(contact(f,b,n))
        ref=dict(sample=sample,carrier=medium,marks=mode)
        overall.append(dict(**ref,designs=sum(cnt.values()),fish=cnt[1,1]+cnt[1,0],
                            other=cnt[0,1]+cnt[0,0],other_with_stroke=cnt[0,1],observed=cnt[1,1],
                            length_expected=expected,free_expected=adjusted,**adjtest(adjacent)))
        for code in sorted(fish):
            dist=[1.]
            eligible=observed=total=with_stroke=0
            expected=0
            pairs=[]
            for (s,n),group in single.items():
                selected=[(t,f,b) for t,f,b in group if code in t]
                if not selected:
                    continue
                k=sum(bool(b) for t,f,b in group)
                d=len(selected)
                total+=d
                hits=sum(bool(b) for t,f,b in selected)
                with_stroke+=hits
                if d<len(group) and 0<k<len(group):
                    eligible+=d
                    observed+=hits
                    expected+=k*d/len(group)
                    dist=convolve(dist,hyper(len(group),k,d))
                pairs.extend(contact(f,b,n) for t,f,b in selected if b)
            cases=[t for s,m,t in rows if m==medium and code in t]
            variants.append(dict(**ref,code=code,all_lines=len(cases),all_marked=sum(
                                bool(set(t)&marks) for t in cases),single=total,with_stroke=with_stroke,
                                informative=eligible,hits=observed,expected=expected,
                                comparison_p=tails(dist,observed),**adjtest(pairs)))
    for k in ('comparison','touch'):
        holm(variants,k+'_p',k+'_holm')
    return overall,variants


def census(db,index):
    fish,shortlong,extra=codebook(db)
    base,full,fields=corpora(db,index)
    fair={k for k,ids in full.items() if any(fields[i]['condition'] in GOOD for i in ids)}
    out,variants,examples=[],[],[]
    for name,data,marks,mode in [('catalog',base,shortlong,'strokes'),
                                 ('catalog',base,shortlong|extra,'expanded'),
                                 ('fields',full,shortlong,'strokes'),
                                 ('fields',fair,shortlong,'fair'),
                                 ('fields',full,shortlong-{'032'},'without032')]:
        a,b=statistics(name,data,fish,marks,mode)
        out.extend(a)
        variants.extend(b)
    for k,ids in sorted(full.items()):
        s,m,t=k
        f=positions(t,fish)
        if not f:
            continue
        b=positions(t,shortlong)
        codes=' '.join(t[i] for i in sorted(f))
        for i in sorted(ids):
            examples.append(dict(fish=codes,marks=' '.join(t[j] for j in sorted(b)),
                                 touch=contact(f,b,len(t))[0],canonical=' '.join(t),**fields[i]))
    register=[dict(site_id=s,carrier=m,canonical=' '.join(t),keys=' '.join(keys))
              for (s,m,t),keys in sorted(base.items())]
    return dict(aggregate=out,variants=variants,fish=examples,catalog=register)


def proxy(target,events):
    """Each event supplies a line ID, its group ID, token count, term slots and number slots."""
    lines=[e for e in events if e[3]]
    both=[e for e in lines if e[4]]
    direct=sum(any(i-1 in b for i in f) for _,_,n,f,b in lines)
    following=sum(any(i+1 in b for i in f) for _,_,n,f,b in lines)
    return dict(term=target,all_rows=len(events),rows_with_numbers=sum(bool(e[4]) for e in events),
                with_term=len(lines),documents=len({e[1] for e in lines}),
                before=direct,after=following,**adjtest([contact(f,b,n) for _,_,n,f,b in both]))


def readable(db,index):
    dev={f'P{p:06d}':r['site_id'] for r in records(index,'cdli') for p in r['pids']}
    legends={k:json.loads(p)['title'] for k,p in db.execute(
        "SELECT id,properties FROM nodes WHERE kind='sumerian_legend' ORDER BY id")}
    lines=[(k,k.split(':')[1],json.loads(p)['tokens']) for k,p in db.execute(
        "SELECT id,properties FROM nodes WHERE kind='sumerian_economic_line' ORDER BY id")]
    people={k:json.loads(p) for k,p in db.execute(
        "SELECT id,properties FROM nodes WHERE kind='transaction' AND id LIKE 'phase71:cdli%'")}
    linked={p:leg for p,leg in db.execute("SELECT src,dst FROM edges WHERE kind='carries_legend'")
            if p in people}
    if set(linked)!=set(people) or set(linked.values())!=set(legends):
        raise ValueError('Changed legend population')
    stats,parallel,witnesses=[],[],[]
    documents={k.split(':')[1] for k, in db.execute("SELECT id FROM nodes WHERE kind='sumerian_document'")}
    if not {p for k,p,t in lines}<=documents:
        raise ValueError('Unlinked lines')
    for scope in ('reported','development'):
        allowed=[(k,p,t) for k,p,t in lines if scope=='reported' or p in dev]
        selected={k:r for k,r in people.items() if scope=='reported' or r['document'] in dev}
        labels={linked[k] for k in selected}
        for term in (*FORMS,'sze:GOODS','sze:UNIT','GAN2'):
            word,_,role=term.partition(':')
            rows=[]
            for key,pid,line in allowed:
                f={j for j,t in enumerate(line) if t['form']==word and (not role or role in t['roles'])}
                b={j for j,t in enumerate(line) if 'NUMBER' in t['roles']}
                rows.append((key,pid,len(line),f,b))
                if f and scope=='development' and term in ('ku6','sze:UNIT','sze:GOODS','ki','a-sza3','i7'):
                    witnesses.append(dict(key=key,site_id=dev[pid],word=term,count_before=int(
                        any(j-1 in b for j in f)),forms=' '.join(t['form'] for t in line),
                        url='https://cdli.earth/artifacts/'+pid[1:]))
            def includes(k,parts):
                return word in re.split(r'[- /]+' if parts else r'[ /]+',legends[k])
            stats.append(dict(scope=scope,**proxy(term,rows),
                              registered=len(documents if scope=='reported' else documents & dev.keys()),
                              contributing=len({p for k,p,t in allowed}),legends=len(labels),
                              whole=sum(includes(k,False) for k in labels) if not role else '',
                              components=sum(includes(k,True) for k in labels) if not role else ''))
        for w in sorted({r['word'] for r in selected.values()}):
            group=[k for k,r in selected.items() if r['word']==w]
            if not all(people[k]['legend']==legends[linked[k]] for k in group):
                raise ValueError(w)
            parallel.append(dict(scope=scope,word=w,documents=len(group),distinct=len({linked[k] for k in group}),
                                 whole=sum(w in re.split('[ /]+',legends[linked[k]]) for k in group),
                                 components=sum(w in re.split('[- /]+',legends[linked[k]]) for k in group)))
    return dict(sumerian=stats,paired=parallel,lines=witnesses)


def knossos(path=None):
    raw=Path(path).read_bytes() if path else urlopen(LB,timeout=45).read()
    if hashlib.sha256(raw).hexdigest()!=LB_HASH:
        raise ValueError('Linear B version')
    entries=defaultdict(set)
    for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter=';'):
        if r['location']=='KN':
            entries[r['identifier']].add(' '.join(r['original'].split()))
    texts={k:next(iter(v)).split() for k,v in entries.items() if len(v)==1 and '' not in v}
    stats=[]
    cases=[]
    for animal in ('OVISm','OVISf','CAPm','CAPf','BOSm','BOSf','SUS','SUSf'):
        rows=[]
        for key,t in sorted(texts.items()):
            f=positions(t,{animal})
            b={j for j,x in enumerate(t) if re.fullmatch('[1-9][0-9]*',x)}
            rows.append((key,key,len(t),f,b))
            if f:
                cases.append(dict(id=key,animal=animal,slots=' '.join(str(i+1) for i in sorted(f)),
                                  following=' '.join(t[i+1] if i+1 in b else '-' for i in sorted(f)),
                                  numbers=len(b),tokens=len(t)))
        stats.append(dict(**proxy(animal,rows),distinct_ids=len(entries),
                          conflicting=sum(len(v)>1 for v in entries.values())))
    return dict(linearb=stats,animals=cases)


def stress(db,index):
    fish,strokes,_=codebook(db)
    base,full,fields=corpora(db,index)
    alt=[]
    for label,vals in [('catalog',base),('fields',full)]:
        for code in ('220','240','235'):
            for removal in ('none','002','032','pairs','I42','I19'):
                pairs=[]
                neighbors=Counter()
                tails=Counter()
                for s,m,t in sorted(vals):
                    if m!='SEAL' or code not in t or len(positions(t,fish))!=1 or s==removal:
                        continue
                    b=positions(t,strokes)
                    if not b or removal in t:
                        continue
                    if removal=='pairs' and any(t[j]=='002' and any(
                            0<=k<len(t) and t[k] in ('817','820','861') for k in (j-1,j+1)) for j in b):
                        continue
                    i=t.index(code)
                    pairs.append(contact({i},b,len(t)))
                    for j in b:
                        if abs(i-j)==1:
                            neighbors[t[j]]+=1
                            k=2*j-i
                            tails[t[j]+' '+(t[k] if 0<=k<len(t) else 'end')]+=1
                alt.append(dict(sample=label,code=code,remove=removal,**adjtest(pairs),
                                contacts=' | '.join(f'{k}={v}' for k,v in sorted(neighbors.items())),
                                patterns=' | '.join(f'{k}={v}' for k,v in sorted(tails.items()))))
    return alt


def matched(groups,code):
    """Test a variant label while conditioning on observed events and stratum sizes."""
    eligible=seen=cells=0
    dist=[1.]
    expected=0.
    for g in groups.values():
        k=sum(y for x,y in g)
        d=sum(x==code for x,y in g)
        if 0<k<len(g) and 0<d<len(g):
            cells+=1
            eligible+=d
            seen+=sum(y for x,y in g if x==code)
            expected+=k*d/len(g)
            dist=convolve(dist,hyper(len(g),k,d))
    return dict(cells=cells,informative=eligible,observed=seen,expected=expected,p=tails(dist,seen))


def predict_pairs(rows,fish,choices):
    """Post hoc. Train on two development sites, score the third. Abstain on ties."""
    out=[]
    for held in sorted(set(SITES.values())):
        outer=defaultdict(Counter)
        other=defaultdict(Counter)
        overall=Counter()
        for s,m,t in rows:
            if s==held or m!='SEAL' or fish.intersection(t):
                continue
            # Count at most one vote per (design, outside, stroke form).
            windows={(t[k] if 0<=k<len(t) else 'end',c)
                     for j,c in enumerate(t) if c in ('002','032')
                     for k in (j-1,j+1) if 0<=2*j-k<len(t)}
            for key,c in windows:
                outer[key][c]+=1
        for r in choices:
            if r['carrier']=='SEAL' and r['site_id']!=held:
                other[r['code']][r['mark']]+=1
                overall[r['mark']]+=1
        def guess(g):
            a,b=g['002'],g['032']
            return '-' if a==b else ('002' if a>b else '032')
        for r in choices:
            if r['carrier']!='SEAL' or r['site_id']!=held:
                continue
            g,h=outer[r['outside']],other[r['code']]
            out.append(dict(**r,outer_short=g['002'],outer_tall=g['032'],fish_short=h['002'],
                            fish_tall=h['032'],outer_prediction=guess(g),fish_prediction=guess(h),
                            baseline=guess(overall)))
    return out


def positional(db,index):
    fish,marks,_=codebook(db)
    base,full,_=corpora(db,index)
    rows=[]
    choices=[]
    for sample,data in [('catalog',base),('fields',full)]:
        for medium in ('SEAL','TAB'):
            groups=defaultdict(list)
            outside=defaultdict(list)
            by_site=defaultdict(list)
            for s,m,t in sorted(data):
                f,b=positions(t,fish),positions(t,marks)
                if m!=medium or len(f)!=1 or not b:
                    continue
                i,=f
                c=t[i]
                near=[j for j in b if abs(j-i)==1]
                groups[s,len(t),len(b),min(i,len(t)-1-i)].append((c,int(bool(near))))
                if c in ('220','240') and len(near)==1 and t[near[0]] in ('002','032'):
                    j=near[0]
                    k=2*j-i
                    outer=t[k] if 0<=k<len(t) else 'end'
                    outside[s,outer].append((c,int(t[j]=='002')))
                    by_site[s].append((c,int(t[j]=='002')))
                    choices.append(dict(sample=sample,carrier=m,site_id=s,code=c,mark=t[j],outside=outer,
                                        canonical=' '.join(t)))
            block=[dict(sample=sample,carrier=medium,test='touch',code=c,**matched(groups,c))
                   for c in sorted(fish)]
            rows.extend(block)
            for name,cells in [('short_by_site',by_site),('short_by_site_and_outer',outside)]:
                rows.append(dict(sample=sample,carrier=medium,test=name,code='240',**matched(cells,'240')))
        holm([r for r in rows if r['sample']==sample and r['test']=='touch'],'p','holm')
    for r in rows:
        r.setdefault('holm','')
    predictions=[]
    for sample,data in [('catalog',base),('fields',full)]:
        predictions.extend(predict_pairs(data,fish,[r for r in choices if r['sample']==sample]))
    return dict(position=rows,choices=choices,predictions=predictions)


def excavation(db,index):
    """Use the excavation labels only. No building function is assumed."""
    fish,_,_=codebook(db)
    witnesses=[]
    objects=defaultdict(list)
    for r in records(index,'indus'):
        if r['site_id']!='I19':
            continue
        key=r['field'].split('.')[0]
        objects[key].append(r)
        if r['cisi'] in {'H-1986','H-719','H-231','H-697','H-806','H-976','H-2021'}:
            witnesses.append(r)
    for r in records(index,'indus'):
        if r['cisi'] in {'M-1746','M-199','M-1726','M-511'}:
            witnesses.append(r)
    areas=defaultdict(list)
    tests=defaultdict(lambda:defaultdict(list))
    cases=[]
    for key,fields in sorted(objects.items()):
        area,={r['area'] for r in fields}
        form,={r['carrier'] for r in fields}
        medium=form.split(':')[0]
        seqs=[tokens(r) for r in fields if tokens(r)]
        subset='area' if area in {'FGranary','FGranery'} else (
                'trench' if area.startswith('FTrench ') else 'other')
        flags=dict(any_fish=int(any(fish.intersection(t) for t in seqs)),
                   fish240=int(any('240' in t for t in seqs)),
                   pair=int(any(t in (('033','700'),('700','033')) for t in seqs)))
        row=dict(area=area,subset=subset,carrier=form,key=key,cisi=fields[0]['cisi'],
                 fields=len(fields),clean=len(seqs),**flags)
        cases.append(row)
        areas[area,subset,medium].append(row)
        if subset=='other' or not seqs or medium not in ('SEAL','TAB'):
            continue
        profile=tuple(sorted(map(len,seqs)))
        for k,v in flags.items():
            for model,j in [('form',form),('form_and_lengths',(form,profile))]:
                tests[medium,k,model][j].append((subset,v))
    counts=[]
    for (area,subset,medium),rows in sorted(areas.items()):
        counts.append(dict(area=area,subset=subset,medium=medium,records=len(rows),
                           with_text=sum(r['clean']>0 for r in rows),**{
                               k:sum(r[k] for r in rows) for k in ('any_fish','fish240','pair')}))
    stats=[]
    for (m,k,model),groups in sorted(tests.items()):
        counts_by_group=Counter((a,v) for g in groups.values() for a,v in g)
        stats.append(dict(medium=m,target=k,model=model,area=sum(counts_by_group['area',i] for i in (0,1)),
                          area_hits=counts_by_group['area',1],trench=sum(counts_by_group['trench',i] for i in (0,1)),
                          trench_hits=counts_by_group['trench',1],**matched(groups,'area')))
    holm(stats,'p','holm')
    return dict(areas=counts,harappa=cases,spatial=stats,objects=witnesses)


def compute(db,path=None):
    index=Inventory('development')
    return dict(**census(db,index),**excavation(db,index),**positional(db,index),sensitivity=stress(db,index),**readable(db,index),**knossos(path))


def output(rows):
    return render([{k:format(v,'.9g') if isinstance(v,float) else v for k,v in r.items()} for r in rows])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--linear-b',type=Path,help='Use a local copy of the checksummed tablet-sets/tablets.csv')
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    for name,rows in compute(load(),args.linear_b).items():
        p=DIR/(name+'.csv')
        data=output(rows)
        if args.write:
            p.write_bytes(data)
        elif data!=p.read_bytes():
            raise ValueError(name)
        print(name,len(rows))


if __name__=='__main__':
    main()
