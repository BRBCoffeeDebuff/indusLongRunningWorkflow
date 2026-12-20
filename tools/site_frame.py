"""Study 150. Rebuild eligibility from cited public releases and assign whole sites."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
from urllib.request import urlopen
from zipfile import ZipFile

DIR = Path(__file__).resolve().parents[1]/'docs/studies/150-sites'
QUOTA = {'Indus':16, 'Egypt':12, 'Anatolia':21, 'Iran':11, 'Iraq':8, 'Syria':12, 'Israel':20}
SEED = 'indus-sites-150-v1'
REGIONS = dict(IQ='Iraq', IR='Iran', IL='Israel', TR='Anatolia', SY='Syria')
# The same site or spelling variants. Analysis IDs use the first project identifier.
ALIASES = {'311':'19353','465':'15759','4949':'12947','25805':'12956','10813':'13042'}
# One representative per unresolved or multi-component locality. Avoid political
# or geographical assignments that the source country field cannot resolve.
EXCLUDE = {
    '989':'European Thrace','994':'European Thrace','303284':'review national assignment',
    '927':'possible Beşik complex overlap','10308':'Demircihöyük burial area',
    '303386':'Dinka complex','16244':'Ashkelon complex','16266':'coordinate outside screen',
    '303376':'geographic assignment requires review','25713':'geographic assignment requires review',
    '10941':'geographic assignment requires review','303291':'same point as Pitam',
    '13043':'Yotvata cluster','25729':'Samar cluster','10428':'Timna cluster',
    '11991':'Timna cluster','303377':'localisation uncertain'
}
# Reuse only resolved place names in the prior release. Additional uncertain
# matches and prior examples cannot enter evaluation, even without a graph join.
OLD = {
    'I01':'Alamgirpur','I04':'Gola Dhoro (Bagasra)','I06':'Bala-kot','I09':'Banawali',
    'I10':'Bhirrana','I13':'Chanhujo-daro','I15':'Daimabad','I18':'Farmana','I19':'Harappa',
    'I20':'Hulas','I22':'Kalibangan','I23':'Kanmer','I25':'Khirsara','I26':'Kot-Diji',
    'I27':'Kunal','I33':'Lothal','I40':'Miri Qalat','I42':'Mohenjo-daro','I43':'Nausharo',
    'I44':'Nindowari-damb','I47':'Pirak','I50':'Rakhigarhi','I52':'Rahman-deri',
    'I53':'Rohira','I54':'Rodji','I55':'Rupar','I59':'Shortughai','I60':'Surkotada',
    'N1167':'Ur','N1190':'Nippur','N303390':'Kish','N303380':'Girsu','N5701':'Ebla',
    'N303417':'Hama','N15757':'Tepe Yahya','N15936':'Susa','N9783':'Tel Arad'
}
REVIEWED = set('I12 I62 I08 I58 N1724 E04 E02 E38 N3402 N1068 N2657 N2494 N3305'.split())
ATLAS = dict(zip('789 20298 9782 10704 1108 20296 3347 303404 3382 19352'.split(),
                 '1 19 21 22 24 32 80 82 85 93'.split(), strict=True))


def read(name):
    with (DIR/(name+'.csv')).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def save(name, rows, write):
    buf = io.StringIO()
    out = csv.DictWriter(buf, list(rows[0]), lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
    path = DIR/(name+'.csv')
    if write:
        path.write_bytes(buf.getvalue().encode())
    elif path.read_bytes() != buf.getvalue().encode():
        raise ValueError('Review '+name)


def sources(base, download):
    for r in read('input'):
        path = base/r['file']
        if not path.exists() and download:
            with urlopen(r['url'],timeout=90) as response:
                raw = response.read()
            if hashlib.sha256(raw).hexdigest()!=r['sha256']:
                raise ValueError('Changed download '+r['file'])
            base.mkdir(exist_ok=True,parents=True)
            path.write_bytes(raw)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError('Source mismatch '+r['file'])


def calibration(curve):
    import numpy as np
    values = np.loadtxt(curve,delimiter=',',comments='#')[::-1]
    grid = np.arange(0,10001,5)
    mu, sd = [np.interp(grid,values[:,0],values[:,k]) for k in (1,2)]

    def calibrate(age, error):
        v = error**2+sd**2
        likelihood = np.exp(-.5*(mu-age)**2/v)/np.sqrt(v)
        weights = likelihood/likelihood.sum()
        def mass(early, late):
            return weights[(grid>=late+1949)&(grid<=early+1949)].sum()
        bounds = grid[np.searchsorted(np.cumsum(weights),[.025,.975])]-1949
        return mass(3800,550), mass(3300,1300), int(bounds[1]), int(bounds[0])
    return calibrate


def distance(a,b):
    lat,lon = a
    u,v = b
    return 111.2*math.hypot(lat-u,(lon-v)*math.cos(math.radians((lat+u)/2)))


def make(sid, site, region, setting, period, ref, pos=None, sector='', aliases=''):
    return dict(site_id=sid,site=site,region=region,setting=setting,period=period,
                source=ref,sector=sector,aliases=aliases,position=pos,prior_site=OLD.get(sid,''))


def near_east(base):
    cal = calibration(base/'intcal5')
    candidates = []
    with ZipFile(base/'NERD-v6.0.zip') as z:
        with z.open(next(p for p in z.namelist() if p.endswith('/nerd.csv'))) as f:
            for r in csv.DictReader(io.TextIOWrapper(f,encoding='utf-8')):
                if r['Country'] not in REGIONS or r['Problems'] or not r['Source'] or not r['LabID']:
                    continue
                age,err = int(r['CRA']),int(r['Error'])
                if not (1800<=age<=6100 and 0<err<=200):
                    continue
                wide,core,early,late = cal(age,err)
                if wide>=.8:
                    candidates.append((r,wide,core,early,late))
    labs = Counter(r['LabID'] for r,*_ in candidates)
    groups = defaultdict(list)
    for r,wide,core,early,late in candidates:
        k = ALIASES.get(r['SiteID'],r['SiteID'])
        if k in EXCLUDE or labs[r['LabID']]!=1 or r['LocQual'] not in {'A','B'}:
            continue
        if re.search(r'Tim[nm]a|Uvda',r['SiteName'],re.I) and k not in ('10142','13042'):
            continue
        if not any(r[c] for c in ['Material','Species','SiteContext']):
            continue
        groups[k].append(dict(site_id='N'+k,**{c:r[c] for c in
            'DateID LabID SiteID SiteName Country LocQual SiteType SiteContext CRA Error Material Species Source Comments'.split()},
            wide_mass=f'{wide:.4f}',central_mass=f'{core:.4f}',older_bce=early,younger_bce=late,
            position=(float(r['Latitude']),float(r['Longitude']))))
    frame, dates = [], []
    for k, group in sorted(groups.items()):
        chosen = min(group,key=lambda r:(r['SiteID']!=k,r['LocQual'],int(r['DateID'])))
        country = 'SY' if k=='1724' else chosen['Country']
        types = ' / '.join(sorted({r['SiteType'] for r in group if r['SiteType']})) or 'unknown'
        phase = '3300–1300 BCE overlap' if any(float(r['central_mass'])>=.5 for r in group) else '3800–550 BCE screen only'
        names = sorted({r['SiteName'] for r in group}-{chosen['SiteName']})
        frame.append(make('N'+k,chosen['SiteName'],REGIONS[country],types,phase,'nerd intcal',
                          chosen['position'],aliases=' / '.join(names)))
        for r in group:
            del r['position']
            dates.append(r)
    return frame,dates


def indus(base):
    def data(n):
        with (base/n).open(encoding='cp1252',newline='') as f:
            return list(csv.reader(f))
    sites,taxa,refs = map(data,['ic3478299','ic3478298','ic3404479'])
    observations = defaultdict(list)
    names = ['','','']
    for i,(a,b,c) in enumerate(zip(sites[1:],taxa[1:],refs[1:],strict=True),2):
        if a[0]:
            sid = f'I{int(a[0]):02d}'
            pos = float(a[-1]),float(a[-2])
        names = [new.strip() or old for new,old in zip([a[1],b[0],c[0]],names)]
        assert len({s.replace('Karanpura','Karanapura') for s in names})==1
        assert a[2].strip()==b[1].strip()==c[1].strip()
        if sid=='I07':  # identical reported coordinates to Balu
            continue
        labels = [taxa[0][j].strip() for j,v in enumerate(b[2:-1],2) if v=='x']
        if not labels and not b[-1].strip():
            continue
        observations[sid].append(dict(site_id=sid,row_number=i,site=names[0],phase=b[1].strip(),
            flotation_reported=int(a[4].strip()=='Y'),positive_columns=len(labels),
            reported=' | '.join(labels),impressions=b[-1].strip(),reference=c[2].strip(),position=pos))
    frame,plants = [],[]
    for sid,rows in observations.items():
        frame.append(make(sid,rows[0]['site'],'Indus','archaeobotanical assemblage',
                          ' / '.join(r['phase'] for r in rows),'bates',rows[0]['position']))
        for r in rows:
            del r['position']
            plants.append(r)
    return frame,plants


def groups(frame):
    groups = {r['site_id']:{r['site_id']} for r in frame}
    for i,r in enumerate(frame):
        for s in frame[:i]:
            if r['region']!=s['region']:
                continue
            if r['region']=='Egypt':
                zone = lambda z: 'capital' if z['sector'] in ('Memphite region','Cairo') else z['sector']
                together = zone(r)==zone(s)
            else:
                together = distance(r['position'],s['position'])<=10
            if together:
                union = groups[r['site_id']]|groups[s['site_id']]
                for key in union:
                    groups[key] = union
    return {k:min(v) for k,v in groups.items()}


def split(frame):
    """Subset sum by region, choosing entire eligible blocks in a fixed order."""
    allocation = {}
    for region, target in QUOTA.items():
        blocks = defaultdict(list)
        for r in frame:
            if r['region']==region:
                blocks[r['block']].append(r['site_id'])
        order = lambda b: hashlib.sha256(f'{SEED}|{region}|{b}'.encode()).hexdigest()
        possible = {0:set()}
        for key in sorted(blocks,key=order):
            if any(i in OLD or i in REVIEWED for i in blocks[key]):
                continue
            for n,selected in list(possible.items()):
                new = n+len(blocks[key])
                if new<=target:
                    possible.setdefault(new,selected|{key})
        if target not in possible:
            raise ValueError((region,target,sorted(possible)))
        for key,ids in blocks.items():
            for sid in ids:
                allocation[sid] = 'holdout' if key in possible[target] else 'development'
    return allocation


def build(base):
    near,dates = near_east(base)
    south,plants = indus(base)
    egypt = [make(r['site_id'],r['site'],'Egypt',r['setting'],r['phase'],r['source'],
                  sector=r['sector']) for r in read('egypt')]
    frame = sorted(near+south+egypt,key=lambda r:r['site_id'])
    block = groups(frame)
    for r in frame:
        pos = r.pop('position')
        r.update(block=block[r['site_id']],lat_cell='',lon_cell='')
        if pos:
            r.update(lat_cell=f'{round(4*pos[0])/4:.2f}',lon_cell=f'{round(4*pos[1])/4:.2f}')
    assignment = split(frame)
    for r in frame:
        r.update(split=assignment[r['site_id']])
    for rows in (dates,plants):
        for row in rows:
            row.update(split=assignment[row['site_id']])
    return frame,dates,plants


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    parser.add_argument('--download',action='store_true')
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    sources(args.cache,args.download)
    frame,dates,plants = build(args.cache)
    for name,rows in [('sites',frame),('dates',dates),('plants',plants)]:
        print(name,len(rows),Counter(r['split'] for r in rows))
        save(name,rows,args.write)
    print(Counter((r['region'],r['split']) for r in frame))
