"""Study 115. The Harappa jar, nearby seals and cross-site tablet parallels."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

from boundaries import GOOD, read
from metal import runs, has, LINE
from recount import STUDIES

ROOT = STUDIES / '115-hoard'
DAGGER = ('930', '632', '920')
AXE = ('645', '003', '900')
WHEEL = ('001', '820')
PARTS = [q[i:i+2] for q in [DAGGER,AXE] for i in range(2)]
GROUP = {'113','114','115','116','117','145'}


def manual(name):
    with (ROOT/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def assays():
    a = manual('samples')
    tools = {r['field'] for r in manual('readings') if r['group'] and '/' in r['field']}
    for threshold in [1,2,5]:
        for label, sample in [('jar', a), ('subnumber', [r for r in a if '/' in r['field']]),
                              ('celts', [r for r in a if r['item']=='celt'])]:
            match = tools & {r['field'] for r in sample}
            yield [threshold,label,len(sample),sum(float(r['tin_pct'])>=threshold for r in sample),
                   len(tools),len(match),' '.join(sorted(match))]


def terminal(row):
    result = re.search(r'(\d{3})-(\d{3})\+$',row['text'])
    if result and not set(result.groups()) & {'000','999'}:
        return result.groups()
    return ()


def records(f, c):
    seals = {k for k,rr in f.items() if rr[0]['site']=='Harappa' and rr[0]['type'].startswith('SEAL')}
    east = {k for k in seals if c.get(k,{}).get('excavation') in GROUP}
    assert len(east)==6
    records = {}
    for k in sorted(seals):
        r = f[k][0]
        grid = (r['area-section'],r['room-grid'],r['phase'])
        tag = 'east' if k in east else 'other'
        if grid == ('FTrench III','-N9/9','Stratum VI'):
            tag = 'prediction'
        assert tag!='east' or grid==('FTrench I','-M11/15','Stratum III')
        signs = {s for q in runs(f[k]) for s in q}
        records[k] = (tag, grid, terminal(r), signs, r)
    return records


def seal_table(rec, c):
    for k,(tag,grid,end,signs,r) in rec.items():
        if tag != 'other' or end==WHEEL:
            yield [tag,k,r['cisi'],c[k]['excavation'],*grid,r['depth'],r['type'],r['condition'],
                   r['text'],' '.join(end),' '.join(sorted(set(DAGGER+AXE) & signs))]


def repeats(freq, n, cap=None):
    """All n-subsets minus subsets with no repetition of an eligible category."""
    ways = [1]+[0]*n
    for category, count in freq.items():
        limit = 1 if category and (cap is None or count<=cap) else min(n,count)
        ways = [sum(ways[i-j]*comb(count,j) for j in range(min(limit,i)+1)) for i in range(n+1)]
    return comb(sum(freq.values()),n) - ways[n]


def likelihood(rec):
    for geography in ('site','F','trench_I','stratum_III','trench_I_III'):
        for subset in ('all','readable','fair_plus','square','square_fair'):
            chosen = []
            for tag, (area,cell,phase), pair, signs, r in rec.values():
                if geography=='F' and not area.startswith('F'):
                    continue
                if geography.startswith('trench') and area!='FTrench I':
                    continue
                if geography.endswith('III') and phase!='Stratum III':
                    continue
                if subset!='all' and not pair:
                    continue
                if 'fair' in subset and r['condition'] not in GOOD:
                    continue
                if subset.startswith('square') and r['type']!='SEAL:S':
                    continue
                chosen.append((tag,pair,signs))
            freq = Counter(pair for _,pair,_ in chosen)
            n = sum(tag=='east' for tag,_,_ in chosen)
            N = len(chosen)
            total = comb(N,n)
            assert freq[WHEEL]==2
            for label,count in [('this_pair',comb(N-2,n-2)), ('any_doubleton',repeats(freq,n,2)),
                                ('any_repeat',repeats(freq,n))]:
                yield [geography,subset,n,N,label,count,total,round(count/total,8)]
            for extras in [(),('368',)]:
                target = set(DAGGER+AXE+extras)
                count = comb(sum(not s&target for _,_,s in chosen),n)
                yield [geography,subset,n,N,'no_tool_code'+('_extended' if extras else ''),
                       count,total,round(count/total,8)]


def clusters(rec):
    groups = defaultdict(list)
    for tag, grid, pair, signs, r in rec.values():
        if '-' not in grid and grid[1]!='--':
            groups[grid].append((r['cisi'],r['condition'],pair,r['text']))
    for grid, rows in sorted(groups.items()):
        if len(rows)<2:
            continue
        for label in ('all','fair_plus','distinct'):
            keep = [r for r in rows if label!='fair_plus' or r[1] in GOOD]
            if label=='distinct':
                keep = list({r[-1]:r for r in keep}.values())
            freq = Counter(p for _,_,p,_ in keep if p)
            yield [*grid,label,len(keep),sum(freq.values()),sum(comb(v,2) for v in freq.values()),
                   ' '.join('-'.join(x) for x in sorted(freq) if freq[x]>1),
                   ' '.join(x[0] for x in keep)]


def tab_links(f):
    patterns = PARTS + [p[::-1] for p in PARTS] + [WHEEL, ('632',), ('930',), DAGGER, AXE, LINE,
                                                       ('590','032'), ('520','220','415')]
    for k,rr in f.items():
        r = rr[0]
        if not r['type'].startswith('TAB'):
            continue
        for pattern in patterns:
            if has(runs(rr),pattern):
                yield [' '.join(pattern),k,r['cisi'],r['site'],r['area-section'],r['room-grid'],r['type'],
                       r['condition'],' '.join(x['text'] for x in rr)]


def pairs(f, t):
    for label, source in [('raw',[(q,k) for k,rr in f.items() for q in runs(rr)]),
                          ('clean',[(q,k) for q,k,*_ in t]),
                          ('fair_plus',[(q,k) for q,k,*_,g in t if g in GOOD])]:
        for knd in ('all','tablet'):
            selected = [(q,k) for q,k in source if knd=='all' or f[k][0]['type'].startswith('TAB')]
            designs = {q for q,k in selected}
            freq = Counter(p for q in designs for p in set(zip(q,q[1:])) if not {'000','999'}&set(p))
            for p in PARTS+[p[::-1] for p in PARTS]+[WHEEL]:
                keys = {k for q,k in selected if has([q],p)}
                yield [label,knd,' '.join(p),len(keys),freq[p],len(freq),
                       sum(v>=freq[p] for v in freq.values()),len(designs)]


def bridges(f, rec):
    """One pair from a tool directly beside four signs from a local seal."""
    for grade in ['all','fair_plus']:
        windows = defaultdict(set)
        for k,rr in f.items():
            r = rr[0]
            if not r['type'].startswith('TAB') or (grade=='fair_plus' and r['condition'] not in GOOD):
                continue
            for q in runs(rr):
                for i in range(len(q)-5):
                    sub = q[i:i+6]
                    if not set(sub)&{'000','999'}:
                        if sub[:2] in PARTS:
                            windows[sub[2:]].add((k,sub))
                        if sub[-2:] in PARTS:
                            windows[sub[:4]].add((k,sub))
        for key,(tag,*_,r) in rec.items():
            overlap = {q[i:i+4] for q in runs(f[key]) for i in range(len(q)-3)} & windows.keys()
            for w in sorted(overlap):
                for k, sub in sorted(windows[w]):
                    yield [grade,tag,r['cisi'],key,' '.join(w),f[k][0]['cisi'],k,' '.join(sub)]


def coordinates():
    for w in manual('windows'):
        if w['box']:
            p = (int(w['box'])-int(w['tip']))/(int(w['end'])-int(w['tip']))
            yield [w['item'],round(p*100,2)]


def full_pair(rows):
    """Index only complete, simple fields. Face order is immaterial."""
    if len(rows)!=2 or rows[0]['site']!='Harappa' or not rows[0]['type'].startswith('TAB'):
        return
    fields = []
    for r in rows:
        if r['complete']!='Y' or not re.fullmatch(r'\+\d{3}(?:-\d{3})*\+',r['text']):
            return
        field = tuple(r['text'][1:-1].split('-'))
        if {'000','999'}.intersection(field):
            return
        fields.append(field)
    return tuple(sorted(fields))


def eligible(pool, p, need_start=True, need_end=True):
    for k,pair in pool.items():
        for a,b in sorted({pair,pair[::-1]}):
            if (not need_start or len(a)>p) and (not need_end or len(b)>2):
                yield k,a,b


def predict(examples, p):
    return {(a[p],b[-3]) for k,a,b in examples}


def test_masks(pool, p):
    # A trial is an ordered masking of one record. Either face can supply the start.
    by_cue = defaultdict(list)
    for k,a,b in eligible(pool,p):
        by_cue[a[:p],b[-2:]].append((k,a,b))
    for leave in ('object','object_require_two','design'):
        trials = covered = unique = correct = unanimous = neighbours = 0
        for cases in by_cue.values():
            for k,a,b in cases:
                trials += 1
                options = [x for x in cases if (x[0]!=k if leave!='design' else pool[x[0]]!=pool[k])]
                if leave=='object_require_two' and len({x[0] for x in options})<2:
                    continue
                covered += bool(options)
                books = {pool[z] for z,_,_ in options}
                unique += len(books)==1
                correct += books=={pool[k]}
                answers = predict(options,p)
                unanimous += len(answers)==1
                neighbours += answers=={(a[p],b[-3])}
        yield [leave,trials,covered,unique,correct,unanimous,neighbours]


def alternatives(f):
    """Known neighbours for one cue at a time, including on damaged tablets."""
    for cue,position in [('590-032','start'),('220-415','end'),('520','start'),('645-003','end')]:
        pattern = (r'^\+'+cue+r'-(\d{3})' if position=='start' else r'(\d{3})-'+cue+r'\+$')
        for k,rr in f.items():
            if rr[0]['site']!='Harappa' or not rr[0]['type'].startswith('TAB'):
                continue
            for r in rr:
                m = re.search(pattern,r['text'])
                if m and m[1] not in {'000','999'}:
                    yield [cue,position,m[1],r['id'],r['cisi'],r['type'],r['condition'],
                           r['text'],' '.join(other['text'] for other in rr if other is not r)]


def fragment_checks(f):
    hits,validation = [],[]
    for screen in ('all','incised','fair_plus','incised_fair'):
        pool = {k:pair for k,rr in f.items() if (pair:=full_pair(rr))
                and ('fair' not in screen or all(r['condition'] in GOOD for r in rr))
                and ('incised' not in screen or rr[0]['type']=='TAB:I')}
        for target,start,end in [(651,('520',),('645','003')),(770,('590','032'),('220','415'))]:
            object_id = f[target][0]['cisi']
            original = ' '.join(r['text'] for r in f[target])
            assert original.startswith('+'+'-'.join(start)) and original.endswith('-'.join(end)+'+')
            p = len(start)
            for side in ('start','end','both'):
                need_start,need_end = side!='end',side!='start'
                options = [(k,a,b) for k,a,b in eligible(pool,p,need_start,need_end)
                           if (not need_start or a[:p]==start) and (not need_end or b[-2:]==end)]
                ids = sorted({z for z,_,_ in options})
                designs = {pool[z] for z in ids}
                answers = predict(options,p) if side=='both' else set()
                hits.append([screen,object_id,target,original,side,len(pool),len(ids),len(designs),
                             ' | '.join(' '.join(x) for x in sorted(answers)),
                             ' '.join(f[k][0]['cisi'] for k in ids)])
            # A '?' field might have lost nothing. Require space only for the explicit 000.
            relaxed = [(k,a,b) for k,a,b in eligible(pool,p,target==770,target==651)
                       if a[:p]==start and b[-2:]==end]
            ids = sorted({z for z,_,_ in relaxed})
            hits.append([screen,object_id,target,original,'relaxed',len(pool),len(ids),
                         len({pool[z] for z in ids}),'',' '.join(f[k][0]['cisi'] for k in ids)])
            for row in test_masks(pool,p):
                validation.append([screen,p,2,*row])
    return hits,validation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    fields, cat, clean = read(args.folder)
    def table(name, header, rows):
        stream = io.StringIO()
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)
        dest = ROOT / (name + ".csv")
        if args.write:
            dest.write_text(stream.getvalue(), encoding="utf8")
        elif dest.read_text(encoding="utf8") != stream.getvalue():
            raise ValueError("Mismatch in " + name)

    rec = records(fields,cat)
    table('coverage','cutoff_pct pool samples above_or_equal marked_tools matched fields',assays())
    table('landmarks','view box_pct',coordinates())
    table('seals','group key object number area grid phase depth type quality first_field ending tool_codes',
          seal_table(rec,cat))
    table('groups','area grid phase filter count readable equal_pairs endings objects', clusters(rec))
    table('draws','area subset n N event count draws fraction',likelihood(rec))
    table('tablets','pattern key object site area grid type condition fields',tab_links(fields))
    table('pairs','screen type pattern keys designs pairs_available pairs_at_least_as_common design_pool',
          pairs(fields,clean))
    table('bridges','filter group seal seal_key seal_run tablet tablet_key shared_window',bridges(fields,rec))
    hits,validation = fragment_checks(fields)
    table('fragments','pool fragment key fields cue pool_size hits designs neighbours matches',hits)
    table('masking','pool prefix suffix omit trials covered unique exact unanimous correct_neighbours',validation)
    table('alternatives','cue side neighbour field object type grade text other_fields',alternatives(fields))
    print('Checked eleven tables for Study 115.')


if __name__=='__main__':
    main()
