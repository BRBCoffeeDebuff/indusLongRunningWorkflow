"""Study 151. Validate and project new evidence, never update a production graph."""
from collections import Counter
import csv
from hashlib import sha256
import itertools

from evidence_benchmark import DIR, grade, read
from knowledge_graph import ROOT, encoded, load
from site_comparison import checked_sites, develop

STUDY = 'kg:study:151'
CASE = 'kg:case:150:'
REC = 'kg:evidence:151:'
PROFILE = 'kg:coverage:151:'
DOMAINS = 'chronology settlement trade economy weights seals writing associations coverage disagreements'.split()
QUESTIONS = {
    'administration': 'Is sealing linked to accounting or administration independently of the site inventory?',
    'commerce': 'Is a specific seal independently tied to authentication of a commercial transfer?',
}
LEVELS = {'object','deposit','sample','room','threshold'}
BASIS = {'article','guide','table','catalogue','report','abstract'}
LINKS = {
    'none': 'unresolved',
    'sealed_account': 'accounting_on_object',
    'name_match': 'candidate_pending_edition',
}


def access(r):
    """Searchability of *this assertion*. Never fill from site, language or script."""
    k = r['id']
    writing = 'unassessed'
    if k in {'b04','b10','b11','c01','d01'}:
        writing = 'reported_content'
    elif k in {'a02','a03','a04','f01','g01'}:
        writing = 'form_or_number_only'
    elif 'writing' in r['domains'].split():
        writing = 'context_only'
    # A check on the precision of citation and field keys, not an authority ranking.
    trace = ('object_or_sample' if k in {'a02','a03','a04','c01','c02','c03','e02'}
             else 'named_unit' if r['scope'] in {'building','area','room','threshold','deposit'}
             or k in {'b10','b12'} else 'summary')
    return dict(writing_access=writing,trace=trace)


def sources():
    # Reuse exact earlier publication nodes. Duplicate short keys must be disambiguated.
    result = {}
    for study,folder in [('146','146-context'),('150','150-sites'),('151','151-evidence')]:
        with (DIR.parent/folder/'sources.csv').open(encoding='utf8') as f:
            for i,r in enumerate(csv.DictReader(f),1):
                if r['id']=='fa' and study=='146':  # fa in this pilot always refers to Susa (150), never Persepolis.
                    continue
                if r['id'] in result:
                    result[r['id']] = None
                else:
                    result[r['id']] = (f'kg:source:{study}:{i}',r)
    return result


def validate(entries, comparisons, criteria, sites):
    refs = sources()
    records = {r['id']:r for r in entries}
    if len(records)!=len(entries):
        raise ValueError('duplicate ID')
    for k,r in records.items():
        if not k or sites.get(r['site_id'],{}).get('split')!='development':
            raise ValueError('outside development')
        if r['role'] not in {'observation','interpretation'} or not all(
                r[f].strip() for f in ['statement','caveat','locus','phase','refs','domains']):
            raise ValueError('missing attribution, scope or type')
        if r['scope'] not in LEVELS|{'area','building','collection','site','assemblage'} or r['basis'] not in BASIS:
            raise ValueError('bad scale or source class')
        if set(r['domains'].split())-set(DOMAINS[:-2]):
            raise ValueError('coverage and disagreements are derived')
        for a in r['refs'].split():
            if not refs.get(a) or not all(refs[a][1][f] for f in ['location','publication','url','lang']):
                raise ValueError('unresolved citation '+a)
        if bool(r['premises'].strip())!=(r['role']=='interpretation'):
            raise ValueError('only interpretations take mandatory premises')
        for p in r['premises'].split():
            if (p not in records or records[p]['role']!='observation'
                    or records[p]['site_id']!=r['site_id']):
                raise ValueError('invalid premise')
    for c in comparisons:
        a,b = [records[c[k]] for k in ('first','second')]
        if (a==b or a['site_id']!=b['site_id'] or a['role']!='observation' or b['role']!='observation'
                or not c['issue'] or c['relation'] not in {'disagreement','different_scope','unresolved','correspondence'}
                or (c['relation']=='disagreement' and (a['scope'],a['locus'])!=(b['scope'],b['locus']))):
            raise ValueError('invalid comparison')
    if sorted(set(r['site_id'] for r in entries))!=sorted(c['site_id'] for c in criteria):
        raise ValueError('one screen per reviewed site')
    for c in criteria:
        if (c['link'] not in LINKS or not c['rival'].strip() or not c['tradition']
                or c['transaction'] or bool(c['administrative_text'])!=(c['link']!='none')):
            raise ValueError('review a new criterion before extending this pilot')
        for name,domain in [('sealing','seals'),('standard','weights'),('exchange','trade'),
                            ('administrative_text','writing')]:
            for k in c[name].split():
                r = records[k]
                if (r['site_id']!=c['site_id'] or domain not in r['domains'].split()
                        or (name in ('standard','exchange'))!=(r['role']=='interpretation')):
                    raise ValueError('criterion mismatch '+k)
        texts = [records[k] for k in c['administrative_text'].split()]
        if c['link']=='sealed_account' and (len(texts)!=1 or texts[0]['scope']!='object'
                                            or texts[0]['id'] not in c['sealing'].split()):
            raise ValueError('same object required')
        if c['link']=='name_match' and not any(
                {x['first'],x['second']}==set(c['administrative_text'].split())
                and x['relation']=='correspondence' for x in comparisons):
            raise ValueError('missing correspondence')
    return records


def screen(records, criteria):
    for c in criteria:
        bundles = list(itertools.product(*(c[f].split() for f in ('sealing','standard','exchange'))))
        # Only the Palace G horizon has a bounded phase attribution here.
        phased = [t for t in bundles if {records[k]['phase'] for k in t}=={'Palace G'}]
        shared = [t for t in phased if len({(records[k]['scope'],records[k]['locus']) for k in t})==1
                  and records[t[0]]['scope'] in LEVELS]
        yield dict(site_id=c['site_id'],site_lead=int(bool(bundles)),phase_lead=int(bool(phased)),
                   shared_unit=int(bool(shared)),administration=LINKS[c['link']],commerce='unresolved')


def profiles(sites, records, comparisons):
    """One coverage assessment per development site. Never infer absence."""
    cells = {k:{d:'unreviewed' for d in DOMAINS} for k,v in sites.items() if v['split']=='development'}
    for sid,v in cells.items():
        v['coverage']='indexed'
        v['chronology']='lead'
        if sites[sid]['setting'] and sites[sid]['setting']!='archaeobotanical assemblage':
            v['settlement']='lead'
    for name in ('inscriptions','cuneiform','plants','atlas'):
        domain = {'plants':'economy','atlas':'settlement'}.get(name,'writing')
        for x in develop(sites,name):
            cells[x['site_id']][domain]='lead'
    for r in records.values():
        v = cells[r['site_id']]
        v['coverage']='targeted'
        for d in r['domains'].split():
            if v[d]!='reported':
                v[d]='reported' if r['role']=='observation' else 'proposed'
    for x in comparisons:
        if x['relation']=='disagreement':
            cells[records[x['first']]['site_id']]['disagreements']='conflict'
    for sid,v in cells.items():
        yield dict(site_id=sid,region=sites[sid]['region'],**v)


def derived():
    sites = checked_sites()
    comparisons, criteria = read('comparisons'), read('criteria')
    records = validate(read('records'),comparisons,criteria,sites)
    refs = sources()
    yield 'citations',[dict(graph_id=refs[key][0],**refs[key][1]) for key in sorted({
        key for r in records.values() for key in r['refs'].split()})]
    yield 'coverage',list(profiles(sites,records,comparisons))
    yield 'screen',list(screen(records,criteria))
    yield 'scores',list(grade())
    from position_audit import results
    yield 'position_scores',list(results())


def check_tables(write=False):
    for name,rows in derived():
        if write:
            with (DIR/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
                writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(rows)
        if [{k:str(v) for k,v in r.items()} for r in rows]!=read(name):
            raise ValueError('stale '+name)


def node_id(k):
    return REC+k


def proposed():
    check_tables()
    nodes,edges={},[]
    refs = sources()
    def node(uid,kind,**properties):
        if uid in nodes:
            raise ValueError(uid)
        nodes[uid] = (uid,kind,encoded(properties))
        return uid

    def edge(src,kind,dst,**properties):
        edges.append((src,dst,kind,encoded(dict(study=STUDY,origin='neon',**properties))))

    report = DIR/'README.md'
    node(STUDY,'published_study',title=report.read_text().splitlines()[0][2:],
         path=report.relative_to(ROOT).as_posix(),development=232,targeted=9)
    for path in sorted(DIR.glob('*.csv')):
        uid = node('kg:table:151:'+path.stem,'published_table',title='Study 151 · '+path.stem,
                   path=path.relative_to(ROOT).as_posix(),rows=len(read(path.stem)),
                   sha256=sha256(path.read_bytes()).hexdigest())
        edge(STUDY,'publishes',uid)
    for i,r in enumerate(read('sources'),1):
        ref = node(refs[r['id']][0],'published_reference',**r)
        edge('kg:table:151:sources','lists_reference',ref,row=i)
    for r in read('coverage'):
        sid = r['site_id']
        uid = node(PROFILE+sid,'comparison_result',title='Evidence coverage · '+sid,study=STUDY,
                   role='coverage',split='development',table='kg:table:151:coverage',**r)
        edge(CASE+sid,'coverage_profile',uid)
    criteria = {c['site_id']:c for c in read('criteria')}
    records = {r['id']:r for r in read('records')}
    for k,r in records.items():
        sid = r['site_id']
        observation = r['role']=='observation'
        uid = node(node_id(k),'context_observation' if observation else 'interpretation',
                   title=r['statement'],study=STUDY,split='development',limit=r['caveat'],
                   tradition=criteria[sid]['tradition'],table='kg:table:151:records',
                   **({'finding':r['statement'],'time_link':'see phase','glosses':[]} if observation else {}),
                   **access(r),**r)
        if observation:
            edge(CASE+sid,'case_observation',uid)
        else:
            for p in r['premises'].split():
                edge(uid,'interprets_observation',node_id(p))
        edge(PROFILE+sid,'reviewed_record',uid)
        edge(STUDY,'includes_evidence',uid)
        for source in r['refs'].split():
            edge(uid,'cites',refs[source][0])
    for x in read('comparisons'):
        edge(node_id(x['first']),'compare_accounts',node_id(x['second']),
             issue=x['issue'],relation=x['relation'])
    for topic,title in QUESTIONS.items():
        hyp = node('kg:hypothesis:151:'+topic,'hypothesis',study=STUDY,role='hypothesis',title=title)
        edge(STUDY,'tests_claim',hyp)
        edge(hyp,'tested_with','kg:table:151:criteria')
        for s in read('screen'):
            sid = s['site_id']
            c = criteria[sid]
            result = node('kg:result:151:'+topic+':'+sid,'test_result',role='evaluation',study=STUDY,
                          title=topic+' · '+sid+' · '+s[topic],outcome=s[topic],site_id=sid,
                          scope='targeted review',alternative=c['rival'],split='development',
                          table='kg:table:151:screen',screen=s)
            edge(hyp,'tested_by',result)
            for k,r in records.items():
                if r['site_id']==sid:
                    fields = [f for f in ('sealing','standard','exchange','administrative_text') if k in c[f].split()]
                    edge(result,'reviewed_record',node_id(k),criteria=fields)
    return list(nodes.values()),edges


def verify(db):
    nodes,edges = proposed()
    for uid,k,p in nodes:
        if db.execute('SELECT kind,properties FROM nodes WHERE id=?',(uid,)).fetchone()!=(k,p):
            raise ValueError('Review '+uid)
    if Counter(edges)-Counter(db.execute('SELECT src,dst,kind,properties FROM edges')):
        raise ValueError('Missing evidence links')
    for ref in {s for r in read('records') for s in r['refs'].split()}:
        uid,r = sources()[ref]
        if db.execute('SELECT properties FROM nodes WHERE id=?',(uid,)).fetchone()!=(encoded(r),):
            raise ValueError('Citation drift '+ref)
    print(f'Checked {len(nodes)} study nodes and {len(edges)} links.')


if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--derive']:
        check_tables(write=True)
    else:
        verify(load())
