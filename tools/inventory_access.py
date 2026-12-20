"""Study 152. Query exactly one partition of a verified Neon export."""
import argparse
import gzip
import hashlib
from collections import defaultdict
import json
import re
from typing import Any

from inventory_graph import DIR, PROFILE, SPLITS, ROOM, load, useful
from postgres_graph import snapshot_hash


ATF = {
    'development':'336a1c7e75a8226ccd9ebb2e1b517b58b5db9b8acae87ca4b98d343b07d2fd9d',
    'holdout':'a75209d0a0af08e95e85bb50b71158c677d26f933cf53d0f90d7226c21526c3d',
}


def select_editions(pids,content):
    """A space after & is legal here. Numeric identifiers of other lengths end a block too."""
    headers = list(re.finditer(rb'(?m)^&[ \t]*([A-Za-z][0-9]+)\b',content))
    for i,m in enumerate(headers):
        code = m[1].decode('utf-8')
        if code in pids:
            end = headers[i+1].start() if i+1<len(headers) else len(content)
            yield code,bytes(content[m.start():end])


def export_editions(index,path,site_id=None):
    from inventory_sources import fetch
    wanted = {f'P{pid:06d}' for sid,data in index.data.items() if not site_id or sid==site_id
              for part in data.values() if part['collection']=='cdli'
              for r in part['records'] if r[6]!='unindexed' for pid in r[-1]}
    if not wanted:
        raise ValueError('no edition in the selected scope')
    content = fetch('atf')
    rows = list(select_editions(wanted,content))
    if {code for code,_ in rows}!=wanted:
        raise ValueError('edition index mismatch')
    digest = hashlib.sha256()
    with open(path,'xb') as f, gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0) as out:
        for _,block in rows:
            out.write(block)
            digest.update(block)
    return dict(source='Cuneiform Digital Library Initiative, https://cdli.earth',
                group=index.split,pids=len(wanted),entries=len(rows),sha256_uncompressed=digest.hexdigest())


def edition(pid,split):
    """Find all matching P-number headers in the pinned bulk release."""
    if split not in ATF:
        raise ValueError(split)
    if not re.fullmatch('P[0-9]{6}',pid):
        raise ValueError('expected P plus six digits')
    with gzip.open(DIR/(split+'.atf.gz')) as f:
        content = f.read()
    if hashlib.sha256(content).hexdigest()!=ATF[split]:
        raise ValueError('unverified edition cache')
    return [section.decode('utf8') for _,section in select_editions({pid},content)]


class Inventory:
    def __init__(self,group='development'):
        if group not in SPLITS:
            raise ValueError(group)
        self.digest,self.split = snapshot_hash(),group
        self.sites,self.references,self.data = {},{},defaultdict(dict)
        db = load()
        try:
            for uid,p in db.execute("""SELECT id,properties FROM nodes WHERE
                 (id LIKE 'kg:inventory:152:%' OR id LIKE 'kg:rows:152:%')
                 AND json_extract(properties,'$.split')=?""",(group,)):
                props = json.loads(p)
                sid = props['site_id']
                if uid.startswith(PROFILE):
                    self.sites[sid] = props
                else:
                    self.data[sid][uid] = props
            for uid,ref,p in db.execute("""SELECT e.src,s.id,s.properties FROM edges e
                 JOIN nodes s ON e.dst=s.id JOIN nodes n ON n.id=e.src
                 WHERE e.src LIKE 'kg:rows:152:%' AND e.kind='reference_source'
                 AND json_extract(n.properties,'$.split')=?""",(group,)):
                src = json.loads(p)
                if src.get('split','shared') not in ('shared',group):
                    raise ValueError('crossed partitions')
                self.references.setdefault(uid,[]).append(dict(uid=ref,**src))
        finally:
            db.close()
        if self.data.keys()!=self.sites.keys() or len(self.sites)!={'holdout':100,'development':232}[group]:
            raise ValueError('incomplete inventory')

    def page(self,rows,offset,limit):
        if offset<0:
            raise ValueError('invalid offset')
        return dict(export_sha256=self.digest,split=self.split,total=len(rows),
                    results=rows[offset:offset+limit])

    def sites_page(self,region='',site_id='',offset=0):
        return self.page([r for k,r in sorted(self.sites.items()) if (not site_id or k==site_id)
                          and (not region or r['region'].casefold()==region.casefold())],offset,10)

    def records(self,site_id,collection='',query='',room_only=False,offset=0):
        """Expand CDLI IDs lazily by page. Other rows have natural source units."""
        q = query.strip().casefold()
        answer = []
        parts = self.data.get(site_id,{})
        numbers = {i:n for p in parts.values() if p['collection']=='excavation' for i,n in p['records']}
        for uid,p in sorted(parts.items(),key=lambda x:(x[1]['collection'],x[1]['ordinal'])):
            src = p['collection']
            if collection and collection!=src:
                continue
            for row in p['records']:
                item = dict(zip(p['columns'],row,strict=True))
                pids = item.pop('pids',[None])
                place = ' '.join(item.get(k,'') for k in ('remarks','square','unit','locale','locus','context'))
                if room_only and not ROOM.search(place):
                    continue
                match = any(q in str(v).casefold() for v in item.values())
                for pid in pids:
                    code = f'P{pid:06d}' if pid else ''
                    if not match and not (pid and (q==code.lower() or q in numbers.get(pid,'').casefold())):
                        continue
                    answer.append((uid,src,item,code,numbers.get(pid,''),bool(ROOM.search(place))))
        page = self.page(answer,offset,10)
        results = []
        for uid,src,item,code,field_no,has_room in page['results']:
            record = dict(item)
            if code:
                record.update(pid=code,excavation_no=field_no,url='https://cdli.earth/'+code)
            if src=='met':
                record['url']='https://www.metmuseum.org/art/collection/search/'+item['id']
            if src=='indus':
                record['grid_supplied']=useful(item['room_grid'])
            results.append(dict(node=uid,collection=src,record=record,room_mention=has_room,
                                citations=self.references[uid]))
        page['results'] = results
        return page


def server(index):
    from mcp.server.fastmcp import FastMCP
    app = FastMCP('Study 152 · '+index.split)

    @app.tool()
    def site_coverage(region: str='',site_id: str='',offset: int=0) -> dict[str,Any]:
        """Ten inventory profiles at a time. Unresolved is never evidence of absence."""
        return index.sites_page(region,site_id,offset)

    @app.tool()
    def site_records(site_id: str,collection: str='',query: str='',room_only: bool=False,
                     offset: int=0) -> dict[str,Any]:
        """Ten records with locators. Search in cdli, indus, met, dates, plants, egypt, atlas,
        reports or excavation. Query with a P-number or keyword. A room mention is a lead.
        Grouping by site never establishes association or contemporaneity."""
        return index.records(site_id,collection,query,room_only,offset)
    @app.tool()
    def cdli_text(site_id: str,pid: str,offset: int=0) -> dict[str,Any]:
        """Read up to 6,000 characters from the public edition. Offset counts characters."""
        if offset<0 or not re.fullmatch('P[0-9]{6}',pid):
            raise ValueError('use a P-number and nonnegative character offset')
        rows = index.records(site_id,'cdli',pid)['results']
        if not any(r['record']['pid']==pid and r['record']['atf']!='unindexed' for r in rows):
            raise ValueError('no matching edition for this site')
        entries = edition(pid,index.split)
        text = ''.join(entries)
        return dict(pid=pid,split=index.split,site_id=site_id,entries=len(entries),characters=len(text),
                    text=text[offset:offset+6000],offset=offset,source='https://cdli.earth/'+pid,
                    attribution='Cuneiform Digital Library Initiative, August 2022')

    app.run(transport='stdio')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--partition',choices=SPLITS,default='development')
    parser.add_argument('--site')
    parser.add_argument('--region',default='')
    parser.add_argument('--collection',default='')
    parser.add_argument('--query',default='')
    parser.add_argument('--offset',type=int,default=0)
    parser.add_argument('--room-only',action='store_true')
    parser.add_argument('--mcp',action='store_true')
    parser.add_argument('--editions-to',help='Write all available ATF entries in scope to a new gzip file.')
    parser.add_argument('--edition',help='P-number. Requires site. Reads the verified local edition cache.')
    args = parser.parse_args()
    db = Inventory(args.partition)
    if args.mcp:
        server(db)
        return
    if args.editions_to:
        if args.edition or args.region or args.query or args.collection or args.room_only or args.offset:
            parser.error('bulk editions use only partition and optional site')
        print(json.dumps(export_editions(db,args.editions_to,args.site)))
        return
    if args.edition:
        matches = db.records(args.site,'cdli',args.edition)
        if not any(r['record']['pid']==args.edition and r['record']['atf']!='unindexed'
                   for r in matches['results']):
            parser.error('no matching edition in this site and partition')
        for section in edition(args.edition,args.partition):
            print(section,end='')
        return
    result = db.records(args.site,args.collection,args.query,args.room_only,args.offset) if args.site else (
        db.sites_page(args.region,offset=args.offset))
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
