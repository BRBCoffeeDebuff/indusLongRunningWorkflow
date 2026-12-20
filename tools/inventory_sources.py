"""Fetch verified public bulk releases in memory and stage selected columns."""
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen

CDLI = 'cdli-gh/data/d66b12b065af39a57d640576b4c7e098db5dac7f/'
MET = 'metmuseum/openaccess/db75f3399deff7274a286bee74f7eb966af0411a/'
FILES = {
    'cat': (CDLI+'cdli_cat.csv',154768722,'2e3232f75325b61c4d1e788d4d8c074c6230a947aed422110f9f35a6e353d09c'),
    'atf': (CDLI+'cdliatf_unblocked.atf',86897831,'2896ec253767fa07fcaa5424af6fc25d6a047dc30b99c95f99d57ce75384d836'),
    'met': (MET+'MetObjects.csv',341328767,'99d96fda7b978afd491516022bc4ad7f1e8d8ccf2620ebdf7827457071a1d288'),
}
FIELDS = {
    'cat':'id_text|provenience|object_type|material|period|language|genre|excavation_no|findspot_square|findspot_remarks|museum_no|designation|primary_publication|provenience_remarks',
    'met':'Object ID|Object Number|Department|Object Name|Title|Period|Object Date|Medium|Geography Type|City|State|County|Country|Region|Subregion|Locale|Locus|Excavation|Link Resource|Tags'
}


def fetch(key):
    path,total,digest = FILES[key]
    content = bytearray(total)
    step = 8*1024*1024

    def get(a):
        b = min(a+step,total)
        for attempt in range(5):
            name = path if attempt%2==0 else re.sub('/[a-f0-9]{40}/','/master/',path)
            req = Request('https://media.githubusercontent.com/media/'+name,headers={'Range':f'bytes={a}-{b-1}'})
            try:
                with urlopen(req,timeout=90) as f:
                    if f.headers.get('Content-Range')!=f'bytes {a}-{b-1}/{total}':
                        raise ValueError(f'unexpected range {a}')
                    data = f.read(b-a+1)
                    if len(data)!=b-a:
                        raise ValueError('short response')
                    content[a:b] = data
                    return
            except (OSError,ValueError):
                if attempt==4:
                    raise
                time.sleep(attempt+1)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(get,range(0,total,step)))
    if hashlib.sha256(content).hexdigest()!=digest:
        raise ValueError('unverified '+key)
    return content


def prepare(folder,key):
    content = fetch(key)
    print(key,len(content),'bytes verified',flush=True)
    path = folder/(key+'.gz')
    if key=='atf':
        # Retain every indexed entry and its extent, not the text of the edition.
        header = re.compile(rb'(?m)^&(P[0-9]{6})\b')
        entries = list(header.finditer(content))
        with gzip.open(path,'wt',encoding='utf-8') as f:
            for i,m in enumerate(entries):
                end = entries[i+1].start() if i+1<len(entries) else len(content)
                block = content[m.start():end]
                lines = len(re.findall(rb'(?m)^[0-9]+[a-z\']*\.\s',block))
                f.write(f'{m[1].decode()},{m.start()},{end},{lines}\n')
        print(key,len(entries),'entries',flush=True)
        return
    csv.field_size_limit(5000000)
    fields = FIELDS[key].split('|')
    rows = csv.reader(io.TextIOWrapper(io.BytesIO(content),encoding='utf-8-sig',newline=''))
    header = next(rows)
    indices = [header.index(v) for v in fields]
    with gzip.open(path,'wt',encoding='utf-8',newline='',compresslevel=3) as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(fields)
        for i,r in enumerate(rows,1):
            if not r:
                continue
            if len(r)!=len(header):
                raise ValueError((i,len(r),len(header)))
            if key=='met' and not any(r[j] for j in indices[9:18]):
                continue
            writer.writerow([r[j] for j in indices])
    print(key,i,'records scanned',flush=True)


if __name__=='__main__':
    for name in (sys.argv[2:] or FILES):
        prepare(Path(sys.argv[1]),name)
