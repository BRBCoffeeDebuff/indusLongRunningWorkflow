"""Study 152. A common collection pass before using the frozen partition."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re

from knowledge_graph import ROOT, encoded
from boundaries import read as fields
from site_comparison import checked_sites
from site_frame import read as baseline, ATLAS

DIR = ROOT/'docs/studies/152-inventories'
SPLITS = ('development','holdout')
COLUMNS = {
    'indus':'field cisi carrier material area block room_grid excavation period phase depth condition complete sequence',
    'cdli':'label type material period language genre atf square remarks qualification pids',
    'excavation':'pid number',
    'met':'id accession type title medium period date geography location locale locus expedition writing_flag',
    'dates':'date_id lab material species context',
    'plants':'row phase impressions',
    'egypt':'phase setting observation',
    'atlas':'id place periods categories',
    'reports':'reference unit item writing relation',
}
COLUMNS = {k:v.split() for k,v in COLUMNS.items()}
ROOM = re.compile(r'\b(?:rooms?|raum|räume|raumteil|salle|pièce|vano|stanza|kammer|chamber|oda|habitaci[oó]n|l[oó]culo|اتاق|غرفة)\b',re.I)
WRITING = re.compile(r'\b(?:inscri\w*|hieroglyph\w*|hieratic|demotic|cuneiform|texts?|writing|graffit\w*|ostrac\w*|ostrak\w*|letters?|tablets?|papyri|papyrus|scrolls?|stelae?|cartouche\w*|docket\w*|documents?|decrees?|accounts?|hymns?|spell[s]?)\b',re.I)


def read(name):
    with (DIR/(name+'.csv')).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def collect(cache):
    """No split argument. No sampling or ranking. Keep every accepted row."""
    aliases = {(r['source'],r['label']):r['site_id'] for r in read('matches')}
    if len(aliases)!=len(read('matches')):
        raise ValueError('multiple destinations for a label')
    label = lambda src,s: aliases.get((src,s))
    for r in baseline('dates'):
        yield r['site_id'],'dates',[r[k] for k in ('DateID','LabID','Material','Species','SiteContext')]
    for r in baseline('plants'):
        yield r['site_id'],'plants',[r[k] for k in ('row_number','phase','impressions')]
    for r in baseline('egypt'):
        yield r['site_id'],'egypt',[r[k] for k in ('phase','setting','observation')]
    # Include unpublished-in-150 crosswalks on exactly the same terms.
    def atlas(name):
        path = cache/(name+'.json')
        reference = next(r for r in baseline('input') if r['file']==path.name)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=reference['sha256']:
            raise ValueError('atlas cache mismatch')
        return json.loads(path.read_text().strip().lstrip(','))['data']
    cats,periods = atlas('site_categories'),atlas('site_periods')
    lookup = {r['id']:r for r in atlas('sites')}
    for k,n in ATLAS.items():
        yield 'N'+k,'atlas',[n,lookup[n]['name'].strip(),
            ' / '.join(r['period_name'] for r in periods if r['site_number']==n),
            ' '.join(r['category_id'] for r in cats if r['site_id']==n)]
    # Unfiltered original CSV, including incomplete, damaged and one-sign fields.
    fields(ROOT/'data')  # Integrity checks only. No clean-line selection.
    with (ROOT/'data/inscriptions.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            sid = label('indus',r['site'])
            if sid:
                yield sid,'indus',[r[k] for k in ('id','cisi','type','material','area-section',
                    'block-house','room-grid','excavation-idno','period','phase','depth',
                    'condition','complete','text')]
    with gzip.open(cache/'met.gz','rt',encoding='utf8',newline='') as f:
        for r in csv.DictReader(f):
            if r['Department'] not in {'Ancient West Asian Art','Egyptian Art'}:
                continue
            places = {label('met',r[k].strip()) for k in ['Subregion','Locale']}-{None}
            if not places:
                continue
            if len(places)>1:
                raise ValueError('ambiguous Met geography '+r['Object ID'])
            marked = WRITING.search(r['Object Name']+' '+r['Title'])
            yield places.pop(),'met',[r[k] for k in ('Object ID','Object Number','Object Name','Title',
                'Medium','Period','Object Date','Geography Type','Subregion','Locale','Locus','Excavation')]+[
                'keyword' if marked else 'unassessed']
    with gzip.open(cache/'atf.gz','rt',encoding='utf8') as f:
        edition = defaultdict(list)
        for pid,_,_,lines in csv.reader(f):
            edition[int(pid[1:])].append(int(lines))
    groups = defaultdict(list)
    with gzip.open(cache/'cat.gz','rt',encoding='utf8',newline='') as f:
        for r in csv.DictReader(f):
            place = r['provenience'].strip().rstrip(',')
            sid = label('cdli',place)
            if not sid:
                continue
            pid = int(r['id_text'])
            status = ('lines' if any(edition[pid]) else 'entry') if pid in edition else 'unindexed'
            if len(edition.get(pid,()))>1:
                status += '_multiple'
            group = (sid,place,r['object_type'],r['material'],r['period'],r['language'],r['genre'],
                     status,r['findspot_square'],r['findspot_remarks'],r['provenience_remarks'])
            groups[group].append(pid)
            if r['excavation_no']:
                yield sid,'excavation',[pid,r['excavation_no']]
    for (sid,*attrs),ids in sorted(groups.items()):
        ids.sort()
        for i in range(0,len(ids),1200):
            yield sid,'cdli',attrs+[ids[i:i+1200]]
    for r in read('reports'):
        yield r['site_id'],'reports',[r[k] for k in COLUMNS['reports']]


def inventory(cache):
    contents = defaultdict(lambda:defaultdict(list))
    for sid,src,row in collect(cache):
        contents[sid][src].append(row)
    return contents


def export_bytes(contents,sites,split):
    if split not in SPLITS:
        raise ValueError(split)
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf,mode='wb',mtime=0) as out:
        for sid in sorted(contents):
            if sites[sid]['split']==split:
                out.write((encoded(dict(site_id=sid,split=split,records=contents[sid]))+'\n').encode())
    return buf.getvalue()


def build(cache,write=False):
    sites = checked_sites()
    data = inventory(cache)
    if data.keys()!=sites.keys():
        raise ValueError('check coverage')
    for split in SPLITS:
        path = DIR/(split+'.jsonl.gz')
        result = export_bytes(data,sites,split)
        if write:
            path.write_bytes(result)
        if gzip.decompress(result)!=gzip.decompress(path.read_bytes()):
            raise ValueError('review '+path.name)
    for src in COLUMNS:
        rows = [v[src] for v in data.values() if src in v]
        print(src,len(rows),sum(map(len,rows)),len(encoded(rows).encode()))


if __name__=='__main__':
    import sys
    build(Path(sys.argv[1]),'--write' in sys.argv[2:])
