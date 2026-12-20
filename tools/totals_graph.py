"""Study 154. Proposed additive provenance links and exact verification after export."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256

from totals import DIR, ROOT
from knowledge_graph import load, encoded

STUDY='kg:study:154'
TABLE='kg:table:154:'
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
         method='Field arithmetic, alternative transcriptions and numeral recovery across sites')
    for path in sorted(DIR.glob('*.csv')):
        uid=node(TABLE+path.stem,'published_table',title='Study 154 · '+path.stem,
                 rows=len(read(path.stem)),path=path.relative_to(ROOT).as_posix(),
                 sha256=sha256(path.read_bytes()).hexdigest())
        edge(STUDY,'publishes',uid)
    sources={}
    for i,row in enumerate(read('sources'),1):
        uid=node('kg:source:154:'+str(i),'published_reference',**row)
        sources[row['id']]=uid
        edge(TABLE+'sources','lists_reference',uid,row=i)

    obs={}
    observation_site={}
    def observe(key,title,limit,refs,ids=(),site='I19',**p):
        uid=node('kg:evidence:154:'+key,'context_observation',study=STUDY,split='development',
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
            edge(uid,'concerns',record)
        return uid

    fields=defaultdict(list)
    for r in read('fields'):
        fields[r['cisi']].append(r)
    def artefact(label,title,limit,refs=''):
        rows=fields[label]
        key,={r['field'].split('.')[0] for r in rows}
        uid=observe(label,label+' · '+title,limit,'lipi '+refs,[key],site=rows[0]['site_id'],
                    table=TABLE+'fields',fields=rows)
        for c in ('899','900'):
            if any(c in r['sequence'] for r in rows):
                edge(uid,'concerns_sign','Indus:'+c)
    artefact('M-331','HR 2240 · four inscribed surfaces · nine feet below surface · 899 once on B and twice on F',
             'One steatite seal, HR A Block 2. Room function unknown. Compare print and carved faces.',
             'hr373 hr405 i84 shapes')
    artefact('B-24','Banawali · curved signs around 380 484 on a relief tablet',
             'Fragmentary longer field. Number of signs before the group uncertain.','i348')
    artefact('H-474','Harappa · a curve before and after 482 484','Poor seal. Interior differs from B-24.')
    artefact('H-904','J213 · tall pair and short pair opposite three tall marks and 900',
             'Vats counts five and four pictograms. The digital longer field has six tokens.','ii338 vats plate199')
    artefact('H-930','Catalogue · four short strokes near 900 and two tall on the other field',
             'Poor. J30 points to 510 in Vats and 520 in the export. Do not transfer a room.','ii340 ii444 vats plate201')
    for label,num,room in [('M-511','4143',7),('M-512','3962',10)]:
        artefact(label,f'Copper tablet DK {num} · House II, Room {room} · three short and two tall',
                 'DK-G South, Block 6. One design across two objects.','house i128')
    for label in ('M-509','M-510'):
        artefact(label,'Copper · 165 900 and a pair of short marks in the other field',
                 'Poor. Catalogue encodes two signs for a reported three on the short side.','i128')
    artefact('M-1458','Copper · four low marks and a possible single cut with 407',
             'Poor. Reverse uncertain. No find number here.','ii200')
    artefact('M-1310','Seal · small high cut and four strokes near 407',
             'The function of the raised stroke is uncertain.','ii168')
    for label,count,refs in [('H-307',4,'i225 v108'),('H-927',3,'ii340 v95'),('H-929',3,'ii340 v95')]:
        artefact(label,f'Trench I, stratum V · 368 900 with {count} tall strokes opposite',
                 'Different squares. No evidence here of a shared transaction.',refs)
    for label in ('H-928','H-2131','H-2130'):
        artefact(label,'Incised tablet · compare both fields',
                 'Catalogue pairing only. Do not infer the value of 900.','ii340' if label=='H-928' else '')
    for left,right in [('M-511','M-512'),('M-1458','M-509'),('H-307','H-927'),('H-307','H-929')]:
        edge(obs[left],'compare_accounts',obs[right],relation='compare whole fields')
    for r in read('controls'):
        p=r['pid']
        lines=[t for t in read('lines') if t['pid']==p]
        observe(p,f"{p} · {lines[-1]['marker']} · {r['word']} · entries {r['entries']} · total {r['total']}",
                'Ur III. First marked total in the selected lines. Numbers follow the conventional sign values.',
                'cat atf sum',site=r['site_id'],table=TABLE+'controls',line=lines[-1],
                edition_rows=[l['atf_row'] for l in lines],tradition='Ur III',language='sux')

    def interpretation(name,title,refs,parents):
        site,={observation_site[key] for key in parents}
        uid=node('kg:reading:154:'+name,'interpretation',study=STUDY,title=title,
                 role='interpretation',site_id=site,split='development')
        edge(STUDY,'includes_evidence',uid)
        for source in refs.split():
            edge(uid,'cites',sources[source])
        for key in parents:
            edge(uid,'interprets_observation',obs[key])
        return uid

    alt=interpretation('alternative','H-930 · conditional alternative from text 4520 with five short and three tall',
                       'm77 plate201 vats',['H-930'])
    source=interpretation('pairing','H-904 · likely intended example in figure 16, with ID 1786 instead of 3786',
                          'fuls ii338 plate199 lipi',['H-904'])
    place=interpretation('place','M-331 · proposed total of 61 on B using different units and excluding the flanks on F',
                         'fuls i84',['M-331'])
    def evaluate(name,kind,title,tables,sign,outcome,statement,against,extra=(),refs=''):
        hyp=node('kg:hypothesis:154:'+name,kind,study=STUDY,title=title,role='hypothesis',
                 split='development')
        edge(STUDY,'tests_claim',hyp)
        if sign:
            edge(hyp,'examines_sign','Indus:'+sign)
        for source in refs.split():
            edge(hyp,'cites',sources[source])
        for table in tables:
            edge(hyp,'tested_with',TABLE+table)
        result=node('kg:result:154:'+name,'test_result',study=STUDY,role='evaluation',
                    scope='development only',outcome=outcome,title=statement,split='development',
                    table=TABLE+tables[0])
        edge(hyp,'tested_by',result)
        for record in [obs[key] for key in against]+list(extra):
            edge(result,'reviewed_record',record)
        return hyp

    evaluate('six','semantic_hypothesis','The curve counts six under one additive rule on different objects',
             ['scores','objects','ratios'],'900','no independent match at eight and ten',
             'Of five designs with a curve, only H-904 balances. M-511 and M-512 would require a negative value.',
             [key for key in fields if key in obs and key not in ('B-24','H-474')],
             [alt,source],'fuls')
    evaluate('total','hypothesis','All three curves contribute to 61 on M-331',
             ['choices','fields','frames'],'899','depends on excluding both flanks',
             'Counting each flank as six changes the entries to 73. Treating the single stroke as eight changes B to 68.',
             ['M-331'],[place],'fuls')
    evaluate('frame','hypothesis','B-24 repeats the group on M-331 F after order reversal and curve exchange',
             ['frames'],'899','catalogue match with a damaged tablet',
             'Three flanked windows. The Banawali match was identified previously. No unit or value follows.',
             ['B-24','M-331','H-474'],refs='bhaskar')
    evaluate('control','hypothesis','Recorded Ur III totals can recover two hidden numeral values',
             ['recovery','controls','lines','exchanges'],None,'unique maximum',
             'Ten and sixty balance 24 of 33 records. Both values recur after excluding each site in turn.',
             [r['pid'] for r in read('controls')],refs='proust nums sum')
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
