"""Controlled chart pairs from reviewed source tables. No benchmark images are read."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from decimal import Decimal
import csv, hashlib, json, math, textwrap
import matplotlib

HERE=Path(__file__).resolve().parent
CACHE=HERE.parent/'work'/'pairs'
DEST=HERE.parent/'work'/'controlled'
def digest(b):return hashlib.sha256(b).hexdigest()
@lru_cache(None)
def face(n):
    return ImageFont.truetype(str(Path(matplotlib.get_data_path())/'fonts/ttf/DejaVuSans.ttf'),n)
def inputs():
    with (HERE/'Pair-review.csv').open() as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        raw=(CACHE/(r['id']+'.csv')).read_bytes()
        if digest(raw)!=r['csv_sha256']:raise ValueError('Unreviewed CSV '+r['id'])
        data=list(csv.reader(raw.decode('utf-8-sig').splitlines()))
        entries=data[1:]
        if r['numeric_order']=='reverse' or r['id']=='20080': entries.reverse()
        vals=[float(Decimal(v.rstrip('%'))) for _,v in entries]
        if not all(map(math.isfinite,vals)) or max(vals)<=0:raise ValueError(r['id'])
        yield r,data[0][1],[x for x,_ in entries],vals

def specs(vals):
    yield 'control',0
    if min(vals)>0:
        for q in (.35,.7,.9):yield 'truncation',q
    yield 'inversion',1
    for q in (.35,.2):yield 'uneven',q
    for q in (.18,.36):yield 'perspective',q

def render(labels,vals,title,horizontal,kind,q,theme):
    # u is the category coordinate, t is the normalized value coordinate.
    n=len(vals)
    W,H=(1220,max(720,130+40*n)) if horizontal else (max(1040,160+58*n),720)
    left,top,right,bottom=(340 if horizontal else 128),96,W-80,H-115
    bg,ink,bar,line=[('#ffffff','#22314a','#2166ac','#d8e0e7'),('#fcf7ec','#302b32','#007c69','#d7d3cb'),('#182239','#ffffff','#ffa562','#45536b')][theme]
    im=Image.new('RGB',(W,H),bg);draw=ImageDraw.Draw(im)
    def txt(p,s,size=16,anchor='mm'):
        draw.text(p,s,fill=ink,font=face(size),anchor=anchor)
    def line_at(a,b,color,width=1):draw.line([tuple(a),tuple(b)],fill=color,width=width)
    lo=min(0,min(vals)*1.1)
    hi=max(vals)*1.1
    base=q*min(vals) if kind=='truncation' else 0
    if kind=='truncation':lo=base
    def norm(v):
        t=(v-lo)/(hi-lo)
        if kind=='inversion':return 1-t
        if kind=='uneven':return 2*t*q if t<=.5 else q+(2*t-1)*(1-q)
        return t
    def point(u,v):
        t=norm(v)
        # Pinhole projection of a plane receding along category axis.
        if kind=='perspective':
            k=q/(1-q)
            t=.5+(t-.5)/(1+k*u)
            u=u*(1+k)/(1+k*u)
        fx,fy=(t,u) if horizontal else (u,1-t)
        return [round(left+fx*(right-left),3),round(top+fy*(bottom-top),3)]
    txt((left if not horizontal else 32,40),textwrap.shorten(title,width=63,placeholder='…'),23,'lm')
    ticks=[]
    for j in range(7):
        v=lo+(hi-lo)*j/6
        p=point(1 if horizontal else 0,v)
        line_at(point(0,v),point(1,v),line,2)
        label=f'{v:.4g}'
        txt((p[0],bottom+25) if horizontal else (left-12,p[1]),label,15,'mm' if horizontal else 'rm')
        ticks.append(dict(value=v,label=label,position=p))
    line_at(point(0,base),point(1,base),ink,2)
    bars=[]
    for i,(name,v) in enumerate(zip(labels,vals)):
        a,b,c=(i+.17)/n,(i+.83)/n,(i+.5)/n
        poly=[point(a,base),point(b,base),point(b,v),point(a,v)]
        draw.polygon([tuple(p) for p in poly],fill=bar)
        start,end=point(c,base),point(c,v)
        coord=end[1] if horizontal else end[0]
        limit=33 if horizontal else max(4,min(22,int((right-left)/n/9*(1-q if kind=='perspective' else 1))))
        shown=name if len(name)<=limit else name[:limit-1]+'…'
        if len(set(x[:limit-1] for x in labels))<n and len(name)>limit:shown=f'#{i+1}'
        txt((left-12,coord) if horizontal else (coord,bottom+27),shown,14,'rm' if horizontal else 'mm')
        bars.append(dict(category=name,display=shown,value=v,polygon=poly,start=start,end=end,pixels=math.dist(start,end)))
    return im,dict(kind=kind,parameter=q,domain=[lo,hi],baseline=base,orientation='horizontal' if horizontal else 'vertical',
                   theme=theme,canvas=[W,H],ticks=ticks,bars=bars)
def generate():
    DEST.mkdir(exist_ok=True,parents=True)
    rows=list(inputs())
    hold=set()
    for orientation in ['bar','column']:
        ids=sorted((r['csv_sha256'] for r,*_ in rows if r['chart']==orientation))
        hold.update(ids[:3])
    manifest=[]
    for r,title,names,vals in rows:
        group=r['csv_sha256']
        for theme in range(3):
            for kind,q in specs(vals):
                im,meta=render(names,vals,title,r['chart']=='bar',kind,q,theme)
                name=digest(f'{group}|{theme}|{kind}|{q}'.encode())[:24]+'.png'
                im.save(DEST/name,compress_level=1)
                meta.update(file=name,table_id=r['id'],group=group,split='check' if group in hold else 'fit',
                            sha256=digest((DEST/name).read_bytes()))
                manifest.append(meta)
    (DEST/'manifest.jsonl').write_text(''.join(json.dumps(m)+'\n' for m in manifest))
    print(len(manifest),'images from',len(rows),'tables')
if __name__=='__main__':generate()
