"""Study 155. Proposed additive provenance links and exact verification after export."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256

from environment_words import DIR, ROOT
from knowledge_graph import load, encoded

STUDY='kg:study:155'
TABLE='kg:table:155:'
CASE='kg:case:150:'
DAY='2026-12-20'


def read(name):
    with (DIR/(name+'.csv')).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def proposed():
    nodes,edges={},[]
    def node(uid,kind,**p):
        if uid in nodes:
            raise ValueError(uid)
        nodes[uid]=(uid,kind,encoded(p))
        return uid

    def edge(a,k,b,**p):
        edges.append((a,b,k,encoded(dict(study=STUDY,origin='neon',**p))))

    report=DIR/'README.md'
    node(STUDY,'published_study',title=report.read_text().splitlines()[0][2:],
         path=report.relative_to(ROOT).as_posix(),date=DAY,split='development',
         method='Animal signs, neighbouring strokes, physical settings and document function')
    for path in sorted(DIR.glob('*.csv')):
        uid=node(TABLE+path.stem,'published_table',title='Study 155 · '+path.stem,
                 rows=len(read(path.stem)),path=path.relative_to(ROOT).as_posix(),
                 sha256=sha256(path.read_bytes()).hexdigest())
        edge(STUDY,'publishes',uid)
    sources={}
    for i,row in enumerate(read('sources'),1):
        uid=node('kg:source:155:'+str(i),'published_reference',**row)
        sources[row['id']]=uid
        edge(TABLE+'sources','lists_reference',uid,row=i)

    fields=defaultdict(list)
    for r in read('objects'):
        fields[r['cisi']].append(r)
    observations={}
    claims=defaultdict(list)
    for r in read('environment'):
        key,site=r['id'],r['site_id']
        scope=dict(split='development',site_id=site) if site else dict(split='shared')
        title=key+' · '+r['observation']
        obs=node('kg:evidence:155:'+key,'context_observation' if site else 'source_observation',
                 **scope,title=title,finding=title,role='observation',study=STUDY,
                 table=TABLE+'environment',fields=fields.get(key,[]),sequence=r['form'],
                 time_link=r['period'],**{k:r[k] for k in ('locus','link_scale','domain','tradition','limit')})
        observations[key]=obs
        edge(STUDY,'includes_evidence',obs)
        if site:
            edge(CASE+site,'case_observation',obs)
        for ref in r['sources'].split():
            edge(obs,'cites',sources[ref])
        if key in fields:
            record,={t['field'].split('.')[0] for t in fields[key]}
            edge(obs,'concerns','artifact_record:'+record)
            for sign in sorted(set(r['form'].split()) & {'002','032','220','235','240','033','700','463'}):
                edge(obs,'concerns_sign','Indus:'+sign)
        def reading(label,statement,refs):
            uid=node('kg:reading:155:'+label,'interpretation',study=STUDY,
                     title=key+' · '+statement,role='interpretation',**scope,
                     activity=r['activity'],purpose=r['purpose'],limit=r['limit'])
            edge(STUDY,'includes_evidence',uid)
            edge(uid,'interprets_observation',obs)
            for ref in refs.split():
                edge(uid,'cites',sources[ref])
            claims[key].append(uid)
        if key=='civic':
            reading('elites','Kenoyer proposes relatively autonomous cities and competing elites.','ken')
            reading('collective','Green argues for relatively egalitarian coordination of public works.','green')
        elif r['interpretation']:
            reading(key,r['interpretation'],r['sources'])

    for a,b,why in [
            ('H-1986','barley','same trench, different phases'),
            ('H-231','H-1986','same pair up to reversal'),
            ('H-231','H-976','same pair, different imagery and context'),
            ('H-231','H-697','same pair of short strokes and different second fields'),
            ('H-806','H-719','002 861 with and without fish'),
            ('M-1746','M-199','differ only at the outer sign'),
            ('M-1746','M-1726','same block and house, different room and period'),
            ('skull','deer','implicit animal versus explicit count'),
            ('wine','H-231','identified contents versus proximity to vessel stands'),
            ('duck','H-976','royal title versus animal picture'),
            ('P121584','Co903','position of numbers around animal terms'),
            ('kur','H-2021','geographical analogy only')]:
        edge(observations[a],'compare_accounts',observations[b],relation=why)
    def evaluate(name,title,tables,signs,outcome,statement,examples,refs='',legacy=False):
        h=node('kg:hypothesis:155:'+name,'hypothesis',study=STUDY,title=title,
               role='hypothesis',split='development')
        edge(STUDY,'tests_claim',h)
        for sign in signs.split():
            edge(h,'examines_sign','Indus:'+sign)
        for table in tables.split():
            edge(h,'tested_with',TABLE+table)
        for k in refs.split():
            edge(h,'cites',sources[k])
        result=node('kg:result:155:'+name,'test_result',study=STUDY,role='evaluation',
                    outcome=outcome,title=statement,split='development',table=TABLE+tables.split()[0],
                    scope='legacy replication plus development and external controls' if legacy else
                          'exploratory, development sites and external controls')
        edge(h,'tested_by',result)
        for key in examples.split():
            for u in [observations[key],*claims[key]]:
                edge(result,'reviewed_record',u)

    evaluate('goods','The same goods recur in an economic entry and its own seal legend',
             'paired sumerian lines linearb animals','','no exact selected good repeated',
             'Zero of 315 selected transactions and zero of the 143 development matches. A selected sample.',
             'P121584 P100883 P134329 Co903','cat atf lb co',True)
    evaluate('fish','Fish signs systematically avoid stroke marks',
             'aggregate reported catalog variants fish','220 240 235','sensitive to available positions',
             '274 seal designs against expectations of 308 or 261. On tablets 23 against 31 or 24.',
             'harfish mdfish lotfish M-511 H-806','shapes lipi stars bath')
    evaluate('pair','The fish variant determines whether the pair of strokes is short or tall',
             'predictions choices position sensitivity variants','220 240 002 032','grouping unresolved',
             'Where both models answer, the fish predicts 32 of 38 and the other neighbour predicts 34.',
             'M-1746 M-199 M-1726 H-697 H-719 H-806 M-511 H-231','lipi shapes')
    evaluate('storage','The vessel and three strokes and fish signs concentrate near the proposed granary',
             'spatial areas harappa objects','700 033 240','no reliable enrichment',
             'Five of 41 area tablets and 53 of 175 trench tablets have the exact pair. The building use is uncertain.',
             'granary barley H-1986 H-231 H-976 wine civic ravi sabarmati','barley storage')
    evaluate('picture','A physical image or animal substrate fixes the written referent',
             'environment objects','463 220 240','counterexamples in readable material',
             'Duck in a royal title and deer skull with a hunting clause contrast with explicit animal counts.',
             'skull deer shell duck kur H-2021 H-976 Co903','stars bath canard hunt')
    return list(nodes.values()),edges


def verify(db):
    nodes,edges=proposed()
    for uid,k,p in nodes:
        if db.execute('SELECT kind,properties FROM nodes WHERE id=?',(uid,)).fetchone()!=(k,p):
            raise ValueError(uid)
    if Counter(edges)-Counter(db.execute('SELECT src,dst,kind,properties FROM edges')):
        raise ValueError('Missing study links')


if __name__=='__main__':
    verify(load())
