"""Study 153. Proposed additive provenance links and exact verification after export."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256

from grain import DIR, ROOT
from knowledge_graph import load, encoded

STUDY='kg:study:153'
TABLE='kg:table:153:'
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
         method='Find-number joins, full-line substitutions and readable controls')
    for path in sorted(DIR.glob('*.csv')):
        uid=node(TABLE+path.stem,'published_table',title='Study 153 · '+path.stem,
                 rows=len(read(path.stem)),path=path.relative_to(ROOT).as_posix(),
                 sha256=sha256(path.read_bytes()).hexdigest())
        edge(STUDY,'publishes',uid)
    sources={}
    for i,row in enumerate(read('sources'),1):
        uid=node('kg:source:153:'+str(i),'published_reference',**row)
        sources[row['id']]=uid
        edge(TABLE+'sources','lists_reference',uid,row=i)

    obs={}
    observation_site={}
    def observe(key,title,limit,refs,ids=(),site='I19',**p):
        uid=node('kg:evidence:153:'+key,'context_observation',study=STUDY,split='development',
                 site_id=site,title=title,finding=title,role='observation',limit=limit,
                 time_link='see source and catalogue',glosses=[],**p)
        obs[key]=uid
        observation_site[key]=site
        edge(STUDY,'includes_evidence',uid)
        edge(CASE+site,'case_observation',uid)
        for source in refs.split():
            edge(uid,'cites',sources[source])
        for k in ids:
            record='artifact_record:'+str(k)
            if str(k)=='5478':
                # A field in the site inventory without a legacy catalogue node.
                a=p['fields'][0]
                record=node('kg:record:5478','transcription_record',key=5478,label=a['cisi'],
                            site='Harappa',material=a['material'],medium=a['carrier'],
                            excavation=a['excavation'],fields=[a['sequence']])
                edge(STUDY,'includes_evidence',record)
                for j,sign in enumerate(('301','354'),1):
                    edge(record,'transcribed_sign','Indus:'+sign,field='5478.1',position=j)
            edge(uid,'concerns',record)
        return uid

    panels=defaultdict(list)
    for r in read('house'):
        panels[r['panel']].append(r)
    for panel,group in sorted(panels.items()):
        a=group[0]
        observe(a['cisi'],f"Room {a['room']} · {a['cisi']} · {a['reported']} · {a['find']}/{a['lot_item']}",
                'Find location only. Deposits include debris or fill. Text readings follow the export.',
                'fig plan house lipi',[a['field'].split('.')[0]],table=TABLE+'house',fields=group,
                scope='Mound E, Area C',room=a['room'],plan=a['plan'],panel=panel)
    edge(obs['H-1681'],'compare_accounts',obs['H-2186'],relation='shared plan point and lot stem',
         issue='Same context cannot restore a missing sign')
    edge(obs['H-2186'],'compare_accounts',obs['H-1867'],relation='3064 across rooms',
         issue='Lot stem alone loses the room distinction')
    edge(obs['H-1664'],'compare_accounts',obs['H-2559'],relation='separate pits in Room 1',
         issue='Oven or kiln between pits')
    observe('H-585','H-585 · bull seal in debris over a structure on Mound E',
            'No identified load or room. The panel D identification is a comparison.',
            'bull lipi',[464],scope='Southwest slope, 1988',field='464.1',sequence='+390-003+')
    observe('H-18','H-18 · 10142 in I 11/10 · Vats reports 3 ft 2 in below surface',
            'Fragment. The digital depth is −18 ft. The weights on the same page have other squares.',
            'v57 p71 lipi',[1078],field='1078.1',reported_depth='3 ft 2 in',catalogue_depth='-18.0 ft',
            sequence=']000-220-032-002-820+')
    observe('H-507','H-507 · 2121 and 2118 share N 9/9 at 15 ft in stratum VI',
            'Distinct broken seals. The missing sign on 2121 is unclear.',
            'v118 p159 lipi',[1485,256],field='1485.1',sequence=']000-032-002-820+')
    for r in read('tablets'):
        if r['cisi'] not in obs:
            observe(r['cisi'],r['cisi']+' · '+r['sequence']+' / '+(r['other'] or 'no paired text'),
                    'Catalogue fields only. A missing text is not a blank face.',
                    'lipi',[r['field'].split('.')[0]],table=TABLE+'tablets',tablet=r)
    parallels=[]
    for r in read('fragments'):
        if (r['stroke'],r['end'],r['use'])!=('032','820','yes'):
            continue
        parallels.append(r['cisi'])
        observe(r['cisi'],r['cisi']+' · '+r['sequence'],'Comparison only. No physical join.',
                'lipi',[r['field'].split('.')[0]],r['site_id'],table=TABLE+'fragments',field_data=r)
        edge(obs[r['cisi']],'concerns_sign','Indus:'+r['previous'])
    gloss={'sze':('sux','še · barley'),'udu':('sux','udu · sheep'),
           'kasz':('beer','kaš · beer'),'i3-gesz':('oil','iŋeš · oil')}
    for r in read('witnesses'):
        ref,label=gloss[r['next_word']]
        observe(r['pid'],f"{r['pid']} · {r['face']} {r['number']} · {r['count']}({r['notation']}) {r['rest']}",
                'Ur III edition and site attribution. The gloss applies only to this Sumerian word.',
                'cat atf '+ref+(' ban' if r['notation']=='ban2' else ''),site=r['site_id'],
                table=TABLE+'witnesses',tradition='Ur III',language='sux',line=r,lexeme=label)
    def interpretation(name,title,refs,parents):
        site,={observation_site[key] for key in parents}
        uid=node('kg:reading:153:'+name,'interpretation',study=STUDY,title=title,
                 role='interpretation',site_id=site,split='development')
        edge(STUDY,'includes_evidence',uid)
        for source in refs.split():
            edge(uid,'cites',sources[source])
        for key in parents:
            edge(uid,'interprets_observation',obs[key])
        return uid

    photo=interpretation('panelD','Rao panel D likely shows H-585. Panel C remains unidentified.',
                         'bull rao',['H-585'])
    catalog=interpretation('catalogue','H-2186 · four codes 390 004 155 390',
                           'fig lipi shapes',['H-2186'])
    alternate=interpretation('complex','H-2186 · proposed single complex at the rounded end after 390 004',
                             'alt fig',['H-2186'])
    mixed=interpretation('ledger','P315709 · distinguish the Šulgi seal legend from entries for oil and sheep',
                         'atf oil sux',['P315709'])

    def evaluate(name,kind,title,tables,sign,outcome,statement,against,extra=(),refs=''):
        hyp=node('kg:hypothesis:153:'+name,kind,study=STUDY,title=title,role='hypothesis',
                 split='development')
        edge(STUDY,'tests_claim',hyp)
        edge(hyp,'examines_sign','Indus:'+sign)
        for source in refs.split():
            edge(hyp,'cites',sources[source])
        for table in tables:
            edge(hyp,'tested_with',TABLE+table)
        result=node('kg:result:153:'+name,'test_result',study=STUDY,role='evaluation',
                    scope='development only',outcome=outcome,title=statement,split='development',
                    table=TABLE+tables[0])
        edge(hyp,'tested_by',result)
        for record in [obs[key] for key in against]+list(extra):
            edge(result,'reviewed_record',record)
        return hyp

    evaluate('pair','hypothesis','H-2186 · the fork and four short marks travel together',
             ['neighbours','positions','patterns'],'390','supported as a recurrent fragment',
             '19 other fields across six sites. No other complete 004 155 in this sample.',
             ['H-2186','H-777','H-778','H-1987','H-2003'],[catalog,alternate])
    evaluate('count','hypothesis','The 390 004 opening always predicts two tall strokes opposite',
             ['tablets','comparison'],'390','counterexample',
             'H-1987 has four. H-2003 has no paired field here.',
             ['H-777','H-778','H-2186','H-1987','H-2003'])
    evaluate('grain','semantic_hypothesis','The fork counts a grain-related commodity',
             ['controls','house','witnesses','lines'],'390','underdetermined',
             'No linked cereal load in the reviewed contexts. The same counts occur with barley, beer, oil and sheep.',
             [g[0]['cisi'] for g in panels.values()]+['H-585']+[r['pid'] for r in read('witnesses')],
             [photo,mixed],'rao')
    hyp=evaluate('gap','restoration_hypothesis','H-1681 · is 220 immediately before 032 002 820?',
                 ['sensitivity','fragments'],'820','candidate only',
                 'Five of six complete parallels have 220. M-1737 has 921. Only one parallel outside Mohenjo-daro.',
                 ['H-1681','H-2186','H-18','H-507']+parallels,refs='fig shapes')
    edge(hyp,'candidate_restoration','Indus:220',status='inspect break')
    edge(hyp,'candidate_restoration','Indus:921',status='alternative in M-1737')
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
