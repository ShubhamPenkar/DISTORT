"""Review inputs without loading models, scoring predictions or accessing test records."""
from benchmark import records,ROOT
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image
from collections import Counter
import csv,hashlib
OUT=Path(__file__).parent
# Image-level notes tied to the pinned Misviz revision. These are observations, not relabels.
NOTES={246:'Pie chart. Review chart type.',1736:'Pie chart. Review chart type.',258:'Both visible scales show 0 to 100. Review truncation label.',196:'Dual scales and a line overlay.',201:'Printed values without labelled scale.',1623:'Horizontal with printed values.',1738:'Horizontal and stylized.',42:'Horizontal scale.',158:'Horizontal infographic.',1003:'Horizontal scale.',1535:'Horizontal chart photographed on screen.',1635:'Horizontal bars in a photograph.',1697:'Horizontal scale.',1694:'Inverted scale.',1461:'Two panels with separate axes.',465:'Stacked bar.',448:'3D rendering.',1482:'3D rendering.'}
def review():
    rows=[]
    seen={}
    for split in ('dev','val'):
        for i,x in records(split):
            p=ROOT/f'{i}.img'
            host=urlparse(x['image_url']).hostname
            labels=x['misleader']
            row=dict(split=split,row=i,host=host,labels=' | '.join(labels),truncated=int('truncated axis' in labels),status='missing',width='',height='',duplicate_of='',screening_note=NOTES.get(i,''),sha256='')
            if p.exists():
                sha=hashlib.sha256(p.read_bytes()).hexdigest()
                row.update(sha256=sha,duplicate_of=seen.get(sha,''))
                seen[sha]=i
                try:
                    with Image.open(p) as im:
                        im.load()
                        row.update(status='readable',width=im.width,height=im.height)
                except (OSError,ValueError):row['status']='decode error'
            rows.append(row)
    with (OUT/'input_review.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(Counter((r['split'],r['status']) for r in rows))
    print('Missing by host',Counter(r['host'] for r in rows if r['status']=='missing'))
    print('Exact repeats',sum(r['duplicate_of']!='' for r in rows))
if __name__=='__main__':review()
