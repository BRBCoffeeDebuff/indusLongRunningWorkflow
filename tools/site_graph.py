"""Propose or check the additive site cohort. Never connects to a database."""
from collections import Counter, defaultdict
import hashlib
import re

from knowledge_graph import ROOT, encoded, load
from site_frame import DIR, read
from site_comparison import checked_sites, develop, STORES, GRAIN

STUDY='kg:study:150'
PREFIX='kg:case:150:'
EVIDENCE='kg:evidence:150:'
MATERIALS={'grain':'Cereal grain','wheat':'Wheat','gold':'Gold','charcoal':'Charcoal',
           'lentil':'Lentil','olive':'Olive','grape':'Grape','cotton':'Cotton'}
GENERAL='Site-level association. Depositional sequence, ownership, language and diet require separate evidence.'


def terms(rows):
    data=' | '.join(r.get('reported','') or r.get('Species','') for r in rows)
    rules={'wheat':r'\bTriticum\b','rice':r'\bOryza\b','lentil':r'\bLens\b',
           'olive':r'\bOlea\b','grape':r'\bVitis\b','chickpea':r'\bCicer\b',
           'barley':r'\bHordeum\b','cotton':r'\bGossypium\b'}
    result={k for k,pat in rules.items() if re.search(pat,data,re.I)}
    if any(STORES.search(r.get('SiteContext','')) for r in rows):
        result.add('storage')
    if any(GRAIN.search(r.get('Material','')+' '+r.get('Species','')) for r in rows):
        result.add('grain')
    if any(r.get('Material')=='charcoal' for r in rows):
        result.add('charcoal')
    return sorted(result)


def proposed():
    nodes,edges={},[]
    def node(uid,kind,**props):
        if uid in nodes:
            raise ValueError(uid)
        nodes[uid]=(uid,kind,encoded(props))
        return uid

    def edge(a,rel,b,**props):
        edges.append((a,b,rel,encoded(dict(study=STUDY,origin='neon',**props))))

    def cite(uid,refs):
        for ref in refs.split():
            edge(uid,'cites',sources[ref])

    def table(name):
        return 'kg:table:150:'+name

    def topic(o,key,basis):
        ref='kg:topic:'+key
        if key in MATERIALS and ref not in nodes:
            node(ref,'material_category',title=MATERIALS[key])
        edge(o,'indexed_topic',ref,basis=basis)

    def obs(sid,tag,text,refs,basis='catalogue',scope='site',limit=GENERAL,glosses=None,**kwargs):
        row=sites[sid]
        o=node(EVIDENCE+tag,'context_observation',title=row['site']+' · '+text[:95],
               site_id=sid,split=row['split'],study=STUDY,scope=scope,basis=basis,time_link='unresolved',
               finding=text,limit=limit,glosses=glosses or [],**kwargs)
        edge(PREFIX+sid,'case_observation',o)
        cite(o,refs)
        return o

    sites=checked_sites()
    report=DIR/'README.md'
    node(STUDY,'published_study',title=report.read_text().splitlines()[0][2:],
         path=report.relative_to(ROOT).as_posix(),development=232,holdout=100)
    for path in sorted(DIR.glob('*.csv')):
        uid=node(table(path.stem),'published_table',title='Study 150 · '+path.stem,
                 path=path.relative_to(ROOT).as_posix(),rows=len(read(path.stem)),
                 sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        edge(STUDY,'publishes',uid)
    sources,languages={},{}
    for i,r in enumerate(read('sources'),1):
        sources[r['id']]=node('kg:source:150:'+str(i),'published_reference',**r)
        languages[r['id']]=r['lang']
        edge(table('sources'),'lists_reference',sources[r['id']],row=i)
    group=defaultdict(list)
    for collection in ['dates','plants','egypt']:
        for r in read(collection):
            assert r.get('split',sites[r['site_id']]['split'])==sites[r['site_id']]['split']
            group[r['site_id']].append(r)
    assert set(group)==set(sites)
    people=defaultdict(list)
    for note in develop(sites,'notes'):
        if note['community']:
            people[note['site_id']].append(note['community'])
    for i,(sid,r) in enumerate(sites.items(),1):
        geo=r['region']
        region='kg:region:150:'+geo
        if region not in nodes:
            node(region,'region',title=geo,qualification='Sampling stratum only')
        place='site:'+r['prior_site'] if r['prior_site'] else node(
            'site:150:'+sid,'site',label=r['site'],aliases=r['aliases'],split=r['split'],region=geo)
        coords=(r['lat_cell']+', '+r['lon_cell']+' (0.25 degree grid, approximate)') if r['lat_cell'] else r['sector']
        c=node(PREFIX+sid,'archaeological_case',title=r['site']+' · '+geo+' · '+r['split'],
               case='150:'+sid,table=table('sites'),row=i,study=STUDY,geography=coords,
               community=' / '.join(people[sid]) or 'Unresolved',limit=GENERAL,**r)
        edge(STUDY,'context_case',c,split=r['split'],block=r['block'])
        edge(c,'case_site',place)
        edge(c,'in_region',region)
        cite(c,r['source'])
        for j,label in enumerate(people[sid],1):
            community=node(f'kg:community:150:{sid}:{j}','community',title=label,study=STUDY)
            edge(c,'associated_community',community,qualification='See the cited observation for period and limits')
        entries=group[sid]
        if sid.startswith('N'):
            name='dates'
            count=sum(bool(t['SiteContext']) for t in entries)
            sample=max(entries,key=lambda t:(bool(t['SiteContext']),bool(t['Species']),bool(t['Material'])))
            description=' · '.join(x for x in [sample['LabID'],sample['Material'],sample['Species'],sample['SiteContext']] if x)
            text=f'Dated samples {len(entries)} · With context {count} · {description}'
            limit='A date belongs to the sampled material. Site-level topics can occur on different samples or in different periods.'
        elif sid.startswith('I'):
            name='plants'
            text='Plant reports for '+r['period']+'. '+str(sum(int(t['positive_columns']) for t in entries))+' positive column entries.'
            limit='Positive reports only. Presence does not establish diet or contents of an inscribed object.'
        else:
            name='egypt'
            text=entries[0]['observation']
            limit='Manual summary of a selected site entry. Area groups are editorial.'
        # Compact matrix retains the raw attributes and row identity in production.
        cols=list(entries[0])
        o=obs(sid,sid,text,r['source'],scope='site',limit=limit,table=table(name),columns=cols,
              records=[[v[k] for k in cols] for v in entries])
        if r['split']=='development':
            for term in terms(entries):
                topic(o,term,'screening term, site scale')
    for name in ('inscriptions','cuneiform','atlas'):
        for r in develop(sites,name):
            sid=r['site_id']
            if name=='cuneiform':
                text=r['catalogue_label']+' · CDLI links '+r['linked_artifacts']+' artifacts to this provenience.'
                refs='cdli'
            elif name=='inscriptions':
                text=r['field_site']+' · '+r['records']+' catalogue records ('+r['link']+').'
                refs='bates'
            else:
                text=r['atlas_name']+' · '+r['province']+' · '+r['periods']
                refs='atlas'
            obs(sid,name+':'+sid,text,refs,table=table(name),entry=r,
                limit='Catalogue crosswalk only. Does not link a measured sample to a text, date, language or room.')
    notes={}
    for i,r in enumerate(develop(sites,'notes'),1):
        refs=r['source']
        gloss=[]
        if r['expression']:
            gloss=[dict(source=refs,expression=r['expression'],english=r['english'],
                        note=r['limit'],lang=languages[refs])]
        o=obs(r['site_id'],r['id'],r['finding'],refs,scope=r['scope'],limit=r['limit'],
              glosses=gloss,table=table('notes'),row=i,community=r['community'])
        notes[r['id']]=o
        for k in r['terms'].split():
            topic(o,k,'published observation')
    for a,b in [('gold','charcoal'),('plaque','cattle'),('packing','lumps')]:
        edge(notes[a],'compare_accounts',notes[b])
    gold=node('kg:witness:150:gold','context_document',title='Penn 73-8-12 · M536 · CDLI P257481',
              medium='clay tablet',writing='Elamite administrative record',association='EE 41 lot 33',
              study=STUDY,url='https://collections.penn.museum/collections/object.php?irn=568392')
    edge(PREFIX+'N303313','case_document',gold)
    edge(notes['gold'],'observation_document',gold)
    cite(gold,'penn')
    t=node('kg:claim:150:storage','research_claim',title='Does a storage reference identify a grain sample?',
           study=STUDY,method='Development only. Match explicit storage language against material and species.',
           finding='Six sites with storage words. Three have a grain record somewhere and two have it on the same sample.',
           status='exploratory',translation_established=False)
    edge(STUDY,'tests_claim',t)
    edge(t,'tested_with',table('storage'))
    edge(t,'tested_with',table('dates'))
    cite(t,'nerd intcal')
    return list(nodes.values()),edges


def verify(db):
    nodes,edges=proposed()
    for uid,k,p in nodes:
        if db.execute('SELECT kind,properties FROM nodes WHERE id=?',(uid,)).fetchone()!=(k,p):
            raise ValueError('Review '+uid)
    if Counter(edges)-Counter(db.execute('SELECT src,dst,kind,properties FROM edges')):
        raise ValueError('Review site cohort links')
    print(f'Checked {len(nodes)} new nodes and {len(edges)} links.')


if __name__=='__main__':
    verify(load())
