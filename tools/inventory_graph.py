"""Project *both* partitions into identically typed inventory records. No outcomes."""
from collections import Counter, defaultdict
from hashlib import sha256
import csv
import gzip
import json
import re

from inventory_register import (COLUMNS, DIR, ROOT, ROOM, SPLITS, WRITING, baseline,
                                checked_sites, encoded, read)
from knowledge_graph import load

STUDY = 'kg:study:152'
CASE = 'kg:case:150:'
PROFILE = 'kg:inventory:152:'
PART = 'kg:rows:152:'
OLD = {'dates':'nerd','plants':'bates','atlas':'atlas'}
CURRENT = {'cdli':'cat atf','excavation':'cat','indus':'indus','met':'met'}
TAGS = {
    'trade':r'\b(imported|import|exchange|caravan|cargo|shipwreck|transport|harbou?r|trade)\b',
    'economy':r'\b(oven|kiln|workshop|factory|account\w*|administrative|storage|storeroom|granary|silo|grain|wirtschaft\w*)\b',
    'weights':r'\b(weights?|measur\w*|balance|shekels?|mina|gewichte?|poids)\b',
    'seals':r'\b(seals?|sealings?|bullae?|cre[tṭ]ulae?|siegel\w*)\b',
    'artifact':r'\b(art[ie]facts?|sherds?|pottery|ceramic\w*|pots?|jars?|vessels?|figurines?|beads?|blades?|lithic\w*|tools?|knives|bowls?|plaques?|objects?|tablets?|seals?|bullae?|impressions?|bangles?|stelae?|papyri|ostraca|microlith\w*)\b',
}
TAGS = {k:re.compile(v,re.I) for k,v in TAGS.items()}


def partitions():
    sites = checked_sites()
    if {r['collection']:r['columns'].split() for r in read('columns')}!=COLUMNS:
        raise ValueError('schema drift')
    result = {}
    for group in SPLITS:
        with gzip.open(DIR/(group+'.jsonl.gz'),'rt',encoding='utf8') as f:
            for line in f:
                item = json.loads(line)
                sid = item['site_id']
                if sid in result or sites[sid]['split']!=group or item['split']!=group:
                    raise ValueError('wrong partition '+sid)
                result[sid] = item['records']
    if sites.keys()!=result.keys():
        raise ValueError('missing profiles')
    return sites,result


def evidence_check(sites,items):
    """Reject accidental ID collisions, implied context joins and partial enumerations."""
    links = {(r['source'],r['label']):r['site_id'] for r in read('matches')}
    refs = {r['id']:r for r in read('sources')}
    report = {r['reference']:r for r in read('reports')}
    if len(report)!=len(read('reports')) or any(
            not all(r.values()) or sites[r['site_id']]['split']!=r['split'] or
            refs[k]['split']!=r['split'] for k,r in report.items()):
        raise ValueError('review report scope')
    if any(not r['url'].startswith('https://') or not r['location'] or not r['lang'] for r in refs.values()):
        raise ValueError('untraceable source')
    seen = defaultdict(set)
    for sid,parts in items.items():
        if not parts.keys() & {'dates','plants','egypt'}:
            raise ValueError('no underlying context')
        for name,rows in parts.items():
            if not rows or any(len(r)!=len(COLUMNS[name]) for r in rows):
                raise ValueError('shape '+sid)
            if name in ('egypt','atlas'):
                continue
            for row in rows:
                ids = row[-1] if name=='cdli' else [row[0]]
                if not ids or any(i in seen[name] for i in ids) or len(ids)!=len(set(ids)):
                    raise ValueError('duplicate '+name)
                seen[name].update(ids)
                if name=='cdli' and (links['cdli',row[0]]!=sid or any(type(i)!=int or i<1 for i in ids)):
                    raise ValueError('CDLI crosswalk')
                if name=='met' and not any(links.get(('met',s.strip()))==sid for s in row[8:10]):
                    raise ValueError('Met crosswalk')
                if name=='reports':
                    entry = report[row[0]]
                    if entry['site_id']!=sid or [entry[k] for k in COLUMNS[name]]!=row:
                        raise ValueError('report mismatch')
        numbers = {r[0] for r in parts.get('excavation',[])}
        if numbers-{k for r in parts.get('cdli',[]) for k in r[-1]}:
            raise ValueError('excavation joined across sites')
    if seen['reports']!=report.keys():
        raise ValueError('missing reports')
    for name,field in [('dates','DateID'),('plants','row_number')]:
        truth = {(r['site_id'],r[field]) for r in baseline(name)}
        if truth!={(s,r[0]) for s,p in items.items() for r in p.get(name,[])}:
            raise ValueError('changed samples')
    with (ROOT/'data/inscriptions.csv').open(encoding='utf-8-sig') as f:
        raw = {(links['indus',r['site']],r['id'],r['text']) for r in csv.DictReader(f)
               if ('indus',r['site']) in links}
    if raw!={(s,r[0],r[-1]) for s,p in items.items() for r in p.get('indus',[])}:
        raise ValueError('lost fields')


def useful(value):
    return bool(re.search(r'\w',value))


def profile(sid,parts,site):
    cd = parts.get('cdli',[])
    ids = lambda predicate: sum(len(r[-1]) for r in cd if predicate(r))
    met = parts.get('met',[])
    fields = parts.get('indus',[])
    dates = parts.get('dates',[])
    reps = parts.get('reports',[])
    def locators():
        yield from (r[-1] for r in dates)
        yield from (r[7]+' '+r[8] for r in cd)
        yield from (r[9]+' '+r[10] for r in met)
        yield from (r[1] for r in reps)
    locs = [x for x in locators() if useful(x)]
    # Do not infer functions or associations from keyword hits. Keep the raw fields.
    desc = '\n'.join(' '.join(str(a) for a in (r[:-1] if src=='cdli' else r))
                     for src,rows in parts.items() if src not in ('excavation','reports') for r in rows)
    desc += '\n'+'\n'.join(' '.join(r[1:4]) for r in reps)
    tags = {k:bool(p.search(desc)) for k,p in TAGS.items()}
    pids = ids(lambda r:True)
    counts = dict(samples=len(dates),context_strings=sum(bool(r[-1]) for r in dates),
        plant_rows=len(parts.get('plants',[])),egypt_entries=len(parts.get('egypt',[])),
        atlas_entries=len(parts.get('atlas',[])),reports=len(reps),
        indus_objects=len({r[0].split('.')[0] for r in fields}),indus_fields=len(fields),
        indus_room_grid_fields=sum(useful(r[6]) for r in fields),cdli_ids=pids,
        cdli_atf=ids(lambda r:r[6]!='unindexed'),cdli_with_lines=ids(lambda r:r[6].startswith('lines')),
        cdli_findspots=ids(lambda r:useful(r[7]+r[8])),cdli_excavation_numbers=len(parts.get('excavation',[])),
        museum_records=len(met),museum_loci=sum(useful(r[10]) for r in met),
        museum_writing_flags=sum(r[-1]=='keyword' for r in met),
        literal_room_strings=len({x for x in locs if ROOM.search(x)}))
    yes = lambda flag:'lead' if flag else 'unresolved'
    writing = (counts['cdli_atf'] or fields or counts['museum_writing_flags'] or
               any(r[3] not in ('unassessed','motif','incisions','period reference','seal impressions') for r in reps)
               or any('1' in r[3].split() for r in parts.get('atlas',[])) or
               any(WRITING.search(r[-1]) for r in dates+parts.get('egypt',[])))
    artifact = pids or met or fields
    return dict(site_id=sid,site=site['site'],region=site['region'],block=site['block'],split=site['split'],
        **counts,artifacts='indexed' if artifact else yes(tags['artifact']),
        rooms='mention' if counts['literal_room_strings'] else
            ('room_or_grid' if counts['indus_room_grid_fields'] else 'unresolved'),
        chronology='indexed',settlement=yes(site['setting']!='archaeobotanical assemblage'),
        trade=yes(tags['trade']),economy=yes(tags['economy'] or parts.get('plants')),
        weights=yes(tags['weights']),seals=yes(tags['seals'] or any(r[2].startswith('SEAL:') for r in fields)),
        writing='indexed' if fields or counts['cdli_atf'] else yes(writing or pids),
        associations=yes(locs or counts['indus_room_grid_fields']),
        coverage='common_pass',disagreements='unassessed')


def derive(sites,items):
    evidence_check(sites,items)
    for name,rows in [
        ('coverage',[profile(s,items[s],v) for s,v in sites.items()]),
        ('partitions',[dict(split=g,sites=sum(r['split']==g for r in sites.values()),
             file=g+'.jsonl.gz',sha256_uncompressed=sha256(gzip.decompress((DIR/(g+'.jsonl.gz')).read_bytes())).hexdigest())
             for g in SPLITS])]:
        yield name,rows


def check(write=False):
    sites,items = partitions()
    for name,rows in derive(sites,items):
        if write:
            with (DIR/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
                w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
                w.writeheader()
                w.writerows(rows)
        if read(name)!=[{k:str(v) for k,v in r.items()} for r in rows]:
            raise ValueError('outdated '+name)
    return sites,items


def batches(rows):
    block,size = [],0
    for row in rows:
        length = len(encoded(row).encode())+1
        if size+length>20500 and block:
            yield block
            block,size = [],0
        block.append(row)
        size += length
    if block:
        yield block


def proposed():
    sites,items = check()
    nodes,edges = {},[]
    def node(uid,kind,**p):
        if uid in nodes:
            raise ValueError(uid)
        nodes[uid] = (uid,kind,encoded(p))
        return uid

    def edge(a,k,b,**p):
        edges.append((a,b,k,encoded(dict(study=STUDY,origin='neon',**p))))

    report = DIR/'README.md'
    node(STUDY,'published_study',title=report.read_text().splitlines()[0][2:],
         path=report.relative_to(ROOT).as_posix(),development=232,holdout=100)
    for path in sorted(DIR.glob('*.csv')):
        t = node('kg:table:152:'+path.stem,'published_table',title='Study 152 · '+path.stem,
                 rows=len(read(path.stem)),path=path.relative_to(ROOT).as_posix(),
                 sha256=sha256(path.read_bytes()).hexdigest())
        edge(STUDY,'publishes',t)
    refs = {r['id']:'kg:source:150:'+str(i) for i,r in enumerate(baseline('sources'),1)}
    for i,r in enumerate(read('sources'),1):
        uid = node('kg:source:152:'+str(i),'published_reference',**r)
        refs[r['id']] = uid
        edge('kg:table:152:sources','lists_reference',uid,row=i)
    for p in read('coverage'):
        sid = p['site_id']
        uid = node(PROFILE+sid,'inventory',title='Collection coverage · '+p['site'],
                   study=STUDY,role='inventory',table='kg:table:152:coverage',**p)
        edge(CASE+sid,'case_inventory',uid)
        edge(uid,'inventory_basis','kg:evidence:150:'+sid)
        for source,rows in items[sid].items():
            keys = (CURRENT[source].split() if source in CURRENT else
                    [OLD[source]] if source in OLD else sites[sid]['source'].split() if source=='egypt'
                    else [r[0] for r in rows])
            for j,chunk in enumerate(batches(rows),1):
                part = node(f'{PART}{sid}:{source}:{j}','inventory',role='catalogue_rows',
                    title=f"{p['site']} · {source} · {j}",study=STUDY,split=p['split'],site_id=sid,
                    collection=source,ordinal=j,columns=COLUMNS[source],records=chunk)
                edge(uid,'supplement',part)
                for key in keys:
                    edge(part,'reference_source',refs[key])
    return list(nodes.values()),edges


def verify(db):
    nodes,edges = proposed()
    for uid,k,p in nodes:
        if db.execute('SELECT kind,properties FROM nodes WHERE id=?',(uid,)).fetchone()!=(k,p):
            raise ValueError('inventory drift '+uid)
    if Counter(edges)-Counter(db.execute('SELECT src,dst,kind,properties FROM edges')):
        raise ValueError('missing inventory links')
    print('Verified',len(nodes),'nodes and',len(edges),'links')


if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--derive']:
        check(True)
    else:
        verify(load())
