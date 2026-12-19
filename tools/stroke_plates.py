"""Study 116. Compare published views by outline and by relative placement."""
import argparse
import csv
import hashlib
import io
from pathlib import Path

import numpy as np

from strokes import ROOT, manual

HASHES = {'C':'47a4da4227cfb7baa56d6a561e25797225499d0ec54f5a702a82c67ab4746d4d',
          'R':'a2964877c89e62909c8214f120c0dedb50d73a5e8103ee80526bbc510636fac8'}


def crops(files):
    import fitz

    output = {}
    for scan,path in files.items():
        with path.open('rb') as src:
            if hashlib.file_digest(src,'sha256').hexdigest()!=HASHES[scan]:
                raise ValueError('Unexpected PDF for '+scan)
        with fitz.open(path) as pdf:
            for r in manual('windows'):
                if r['scan']!=scan:
                    continue
                page = pdf[int(r['page'])-1]
                scale = 2*int(r['scale'])/page.rect.height
                image = page.get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=fitz.csGRAY)
                a = np.frombuffer(image.samples,np.uint8).reshape(image.height,image.width)
                x,y,x1,y1 = [2*int(r[t]) for t in ('left','top','right','bottom')]
                b = a[y:y1,x:x1]
                output[r['item']] = np.rot90(b,-1) if scan=='R' else b
    return output


def silhouette(a,dark,cut):
    """Largest connected patch. Centre by bounding box, retain aspect ratio."""
    from scipy import ndimage as ndi

    m,_ = ndi.label(a<cut if dark else a>cut)
    k = 1+np.argmax(np.bincount(m.ravel())[1:])
    m = ndi.binary_fill_holes(m==k)
    y,x = np.nonzero(m)
    mid = [(v.min()+v.max())/2 for v in (y,x)]
    span = max(np.ptp(y),np.ptp(x))
    return ndi.affine_transform(m,np.eye(2)*span/160,
        offset=np.array(mid)-90*span/160,output_shape=(181,181),order=0)


def overlap(files):
    pictures = crops(files)
    for high in (190,205,220):
        for low in (32,38,44):
            masks = {k:silhouette(a,k.startswith('L-'),high if k.startswith('L-') else low)
                     for k,a in pictures.items()}
            for k,a in masks.items():
                if k.startswith('L-'):
                    continue
                scores = [(np.sum(a&b)/np.sum(a|b),j) for j,b in masks.items() if j.startswith('L-')]
                for rank,(score,j) in enumerate(sorted(scores,reverse=True),1):
                    yield [high,low,k,j,rank,round(score,4)]


def alignment():
    points = manual('points')
    a = np.array([[float(r['x319']),float(r['y319']),1] for r in points])
    b = np.array([[float(r['x331']),float(r['y331'])] for r in points])
    fit = np.array([r['role']=='fit' for r in points])
    p = a @ np.linalg.lstsq(a[fit],b[fit],rcond=None)[0]
    width = np.linalg.norm(b[3]-b[2])
    for r,t,error in zip(points,p,np.linalg.norm(p-b,axis=1),strict=True):
        yield [r['feature'],r['role'],*t.round(2),round(error,2),round(100*error/width,2)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('india',type=Path)
    parser.add_argument('lothal',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    files = {'C':args.india,'R':args.lothal}
    for name,header,rows in [
        ('outlines','high low plate catalogue rank intersection_over_union',overlap(files)),
        ('alignment','feature role predicted_x331 predicted_y331 error_px pct_stamp_width',alignment())]:
        stream = io.StringIO()
        w = csv.writer(stream,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)
        dest = ROOT/(name+'.csv')
        if args.write:
            dest.write_text(stream.getvalue())
        elif dest.read_text()!=stream.getvalue():
            raise ValueError('Mismatch in '+name)
    print('Checked two plate comparisons.')


if __name__=='__main__':
    main()
