"""Study 150. Keep new catalogue links and exploratory tests in development only."""
from collections import Counter, defaultdict
import argparse
import hashlib
import json
from pathlib import Path
import re

from boundaries import read as fields
from site_frame import DIR, ATLAS, QUOTA, distance, read, save, sources, split

LOCK = '90f0c3d58d6012ec26892df65ce145eb7935361eabb0658d62863e316a362305'
STORES = re.compile(r'\b(?:silos?|grain storage|storage|store.room|storerooms?|granary|granaries|magazines?|warehouse|magasins?|storehouses?|speicher|entrepôt)\b',re.I)
GRAIN = re.compile(r'\b(?:grain|grains|cerealia|triticum|hordeum|barley|wheat)\b',re.I)


def checked_sites():
    if hashlib.sha256((DIR/'sites.csv').read_bytes()).hexdigest()!=LOCK:
        raise ValueError('Changed site partition')
    frame = read('sites')
    assert len(frame)==len({r['site_id'] for r in frame})==332
    assert Counter(r['region'] for r in frame if r['split']=='holdout')==QUOTA
    assert split(frame)=={r['site_id']:r['split'] for r in frame}
    return {r['site_id']:r for r in frame}


def develop(sites, name):
    for r in read(name):
        group = sites[r['site_id']]['split']
        if name in ('dates','plants'):
            assert group==r['split']
        elif name!='egypt' and group!='development':
            raise ValueError('Outcome linked to a reserved site')
        if group=='development':
            yield r


def storage(sites):
    data = defaultdict(list)
    for row in develop(sites,'dates'):
        data[row['site_id']].append(row)
    for sid,group in sorted(data.items()):
        stores = {r['DateID'] for r in group if STORES.search(r['SiteContext'])}
        grain = {r['DateID'] for r in group if GRAIN.search(r['Material']+' '+r['Species'])}
        match = stores & grain
        if stores:
            yield dict(site_id=sid,site=sites[sid]['site'],region=sites[sid]['region'],dates=len(group),
                       store_rows=len(stores),grain_rows=len(grain),same_row=len(match),
                       store_date_ids=' '.join(sorted(stores)),same_date_ids=' '.join(sorted(match)))


def inscriptions(sites):
    raw,_,_ = fields(DIR.parents[2]/'data')
    keys = defaultdict(list)
    for k,v in raw.items():
        keys[v[0]['site']].append(k)
    alternate = {'I13':'Chanhu-daro','I58':'Shikarpur','I12':'Tigrana'}
    for sid,r in sites.items():
        if r['split']!='development' or r['region']!='Indus':
            continue
        label = alternate.get(sid,r['prior_site'])
        if not label or not keys[label]:
            continue
        counts = Counter(raw[k][0]['type'].split(':')[0] for k in keys[label])
        yield dict(site_id=sid,site=r['site'],field_site=label,records=len(keys[label]),
                   tablet_records=counts['TAB'],seal_records=counts['SEAL'],
                   link='candidate' if sid=='I12' else 'site only')


def atlas(base,sites):
    def table(name):
        return json.loads((base/(name+'.json')).read_text().strip().lstrip(','))['data']
    ids = {r['id']:r for r in table('sites')}
    periods,categories,refs = map(table,['site_periods','site_categories','site_references'])
    for k,n in sorted(ATLAS.items()):
        sid='N'+k
        if sid not in sites or sites[sid]['split']!='development':
            continue
        item=ids[n]
        yield dict(site_id=sid,site=sites[sid]['site'],atlas_id=n,atlas_name=item['name'].strip(),
                   district=item['district'],province=item['province'],
                   periods=' / '.join(r['period_name'] for r in periods if r['site_number']==n),
                   categories=' '.join(r['category_id'] for r in categories if r['site_id']==n),
                   reference_rows=' '.join(r['id'] for r in refs if r['site_id']==n),url=item['full_url'])


def coverage(sites):
    indus={r['site_id'] for r in inscriptions(sites) if r['link']!='candidate'}
    prov={r['site_id'] for r in develop(sites,'cuneiform')}
    dates=list(develop(sites,'dates'))
    for reg in QUOTA:
        rows=[v for v in sites.values() if v['region']==reg]
        dev={x['site_id'] for x in rows if x['split']=='development'}
        hold={x['site_id'] for x in rows if x['split']=='holdout'}
        timed=[r for r in dates if r['site_id'] in dev]
        yield dict(region=reg,development=len(dev),reserved=len(hold),
                   development_blocks=len({sites[k]['block'] for k in dev}),
                   reserved_blocks=len({sites[k]['block'] for k in hold}),
                   development_dates=len(timed),with_context_string=len({r['site_id'] for r in timed if r['SiteContext']}),
                   indus_field_sites=len(indus & dev),cdli_provenience_sites=len(prov & dev))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--cache',type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    sites=checked_sites()
    for name,items in [('storage',storage(sites)),('inscriptions',inscriptions(sites)),('coverage',coverage(sites))]:
        rows=list(items)
        save(name,rows,args.write)
        print(name,len(rows))
    if args.cache:
        sources(args.cache,False)
        save('atlas',list(atlas(args.cache,sites)),args.write)
