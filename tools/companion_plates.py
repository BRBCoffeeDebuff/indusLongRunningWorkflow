"""Study 117. Check the proportions of the proposed copper fragments."""
import argparse
import csv
import hashlib
import io
from pathlib import Path

import fitz
import numpy as np

from recount import STUDIES

ROOT = STUDIES / '117-companions'
HASHES = {
    'I': '47a4da4227cfb7baa56d6a561e25797225499d0ec54f5a702a82c67ab4746d4d',
    'II': '727132579a485ee626e48a64c663148a85fbc0811fb523818fd615231f8a327d',
}


def extract(path, volume, page):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=HASHES[volume]:
            raise ValueError('Different source for CISI '+volume)
    with fitz.open(path) as pdf:
        pic = fitz.Pixmap(pdf,pdf[page-1].get_images()[0][0])
        return np.frombuffer(pic.samples,np.uint8).reshape(pic.height,pic.width,pic.n).mean(axis=2)


def measure(a, window, cutoff, extra):
    """Measure width in units of estimated height, at equal fractions down the object."""
    x,y,right,end = window
    top = y-extra
    height = end-y+2*extra
    widths = []
    for j in range(20,81,5):
        row = top+round((height-1)*j/100)
        dark = np.median(a[row-2:row+3,x:right],axis=0)<cutoff
        left,*_,last = np.flatnonzero(dark)
        widths.append((last-left+1)/height)
    return np.array(widths)


def results(paths, windows):
    pages = {}
    for r in windows:
        vol = r['volume']
        if vol not in pages:
            pages[vol]=extract(paths[vol],vol,int(r['page']))
    for offset in [-2,0,2]:
        for grey in (180,195,210):
            for dark in (100,130,160):
                for face in ('A','B'):
                    w = {}
                    for r in windows:
                        if not r['image'].startswith(face):
                            continue
                        old = r['object']=='M-594' and r['image']==face
                        box = [int(r[i]) for i in ['x0','y0','x1','y1']]
                        w['older' if old else r['object']] = measure(
                            pages[r['volume']],box,grey if old else dark,offset)
                    together = w['M-594'] + w['M-1549']
                    for j in range(len(together)):
                        vals = [w[k][j] for k in ['older','M-1548','M-594','M-1549']]
                        yield [face,offset,grey,dark,20+5*j,
                               *(round(v,4) for v in [*vals,together[j]])]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('india',type=Path)
    p.add_argument('pakistan',type=Path)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    buf = io.StringIO()
    writer = csv.writer(buf,lineterminator='\n')
    writer.writerow('face extra grey dark percent earlier complete fragment other combined'.split())
    with (ROOT/'windows.csv').open() as f:
        writer.writerows(results({'I':args.india,'II':args.pakistan},list(csv.DictReader(f))))
    path = ROOT/'widths.csv'
    if args.write:
        path.write_text(buf.getvalue())
    elif path.read_text()!=buf.getvalue():
        raise ValueError('Different proportions')
    print('Checked Study 117 widths.')


if __name__=='__main__':
    main()
