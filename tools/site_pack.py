"""Create a small offline download with study 150 inputs separated by split."""
import argparse
import csv
import io
import zipfile

from site_comparison import checked_sites, develop
from site_frame import DIR, read

BUNDLE=DIR.parents[1]/'site-cohort.zip'


def files():
    sites=checked_sites()
    for title in ('README.md','plan.md','sources.csv','input.csv','coverage.csv'):
        yield title,(DIR/title).read_bytes()
    for title in ('sites','dates','plants','egypt'):
        rows=read(title)
        for split in ('development','holdout'):
            stream=io.StringIO()
            writer=csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(r for r in rows if sites[r['site_id']]['split']==split)
            yield split+'/'+title+'.csv',stream.getvalue().encode()
    for title in ('notes','atlas','inscriptions','cuneiform','storage'):
        assert len(list(develop(sites,title)))==len(read(title))
        yield 'development/'+title+'.csv',(DIR/(title+'.csv')).read_bytes()


def pack(write=False):
    if write:
        with zipfile.ZipFile(BUNDLE,'w') as z:
            for name,data in files():
                z.writestr(zipfile.ZipInfo(name),data,zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(BUNDLE) as z:
        expected=dict(files())
        if list(expected)!=z.namelist() or any(z.read(k)!=v for k,v in expected.items()):
            raise ValueError('Check site archive contents and partition')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    pack(parser.parse_args().write)
    print('Verified',BUNDLE.name)
