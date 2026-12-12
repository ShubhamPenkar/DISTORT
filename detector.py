"""Pixel-derived OCR only. No identifiers or benchmark labels enter infer()."""
import re, itertools, json, csv, sys
from pathlib import Path
from collections import Counter

def infer(size,boxes,trace=None):
    h,w=size
    points=[]
    for box,t,s in boxes:
        match=re.fullmatch(r'[$₹£€]?([+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)([%kKmMbB]?)',t.replace(' ','').replace('−','-'))
        if not match or s<0.72:continue
        right=max(z[0] for z in box)
        y=sum(z[1] for z in box)/4
        if right<.35*w:
            points.append((y,right,float(match[1].replace(',','')),match[2],0.5*10**(-len(match[1].partition(".")[2]))))
    best=[]
    for a,b in itertools.combinations(sorted(points),2):
        if b[0]-a[0]<.22*h or a[2]<=b[2] or a[3]!=b[3]:continue
        scale=(b[0]-a[0])/(a[2]-b[2])
        zero=a[0]+scale*a[2]
        ticks=[p for p in points if abs(p[1]-a[1])<=max(5,.018*w) and p[3]==a[3] and abs(p[0]+scale*p[2]-zero)<=max(3,.009*h)]
        if b in ticks and len(set(p[2] for p in ticks))>=3 and len(ticks)>len(best):
            best=ticks
            origin=zero
            anchors=[(t[2],t[4]) for t in (a,b)]
    if not best:return 'review',[]
    values=sorted(set(p[2] for p in best))
    if 0 in values:return 'zero visible',values
    if min(values)>0 and origin>h*1.02:
        if trace is not None:
            trace.update(anchors=anchors,zero=origin,step=(best[0][0]-origin)/best[0][2])
        return 'flag',values
    return 'review',values

def check_truncation(size, boxes,trace=None):
    """App rule. Keep infer() unchanged for reproducibility of the validation pilot."""
    decision, ticks = infer(size, boxes,trace)
    if decision != "review" or ticks:
        return decision, ticks
    # Inverted scales increase downward. Mirror OCR centers, not the pixels.
    height, _ = size
    reflected = [
        ([[x, height - y] for x, y in corners], text, confidence)
        for corners, text, confidence in boxes
    ]
    reverse, reverse_ticks = infer(size, reflected,trace)
    if reverse == "flag":
        if trace is not None:
            trace.update(zero=height-trace["zero"],step=-trace["step"])
        return "inverted flag", reverse_ticks
    return "review", []


def evaluate(split):
    from benchmark import ROOT,records
    rows=[]
    seen=set()
    for i,x in records(split):
        f=ROOT/f'{i}.json'
        verdict,values='missing',[]
        digest=''
        if f.exists():
            d=json.loads(f.read_text())
            digest=d['sha256']
            verdict,values=infer(d['size'],d['boxes'])
            if digest in seen:print('Duplicate image',i)
            seen.add(digest)
        rows.append([i,int('truncated axis' in x['misleader']),verdict,values,digest])
    print(Counter((r[1],r[2]) for r in rows))
    with Path(__file__).with_name(split+'.csv').open('w',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['row_id','truncated_axis','decision','tick_values','sha256'])
        writer.writerows(rows)
if __name__=='__main__':evaluate(sys.argv[1])

def horizontal_axis(size,boxes,trace=None):
    """Turn an upper or lower horizontal tick row into a left-axis fit."""
    h,w=size
    for bottom in (False,True):
        rotated=[]
        for box,text,score in boxes:
            t=text.strip()
            if re.fullmatch(r'(?:18|19|20|21)\d{2}',t):continue
            if re.fullmatch(r'\d{1,3}[xX]',t):t=t[:-1]+'%'
            x=sum(p[0] for p in box)/4
            y=sum(p[1] for p in box)/4
            rotated.append(([[h-y if bottom else y,w-x]]*4,t,score))
        local={}
        decision,ticks=infer([w,h],rotated,local)
        # Three aligned numbers can be a row of annotations or panel maxima.
        # Require a fourth distinct inlier before raising a horizontal warning.
        if decision=='flag' and len(ticks)>=4:
            if trace is not None:
                trace.update(anchors=local['anchors'],zero=w-local['zero'],step=-local['step'])
            return 'horizontal flag',ticks
        if decision=='zero visible':return 'zero visible',ticks
    return 'review',[]

def axis_review(size,boxes,trace=None):
    status,ticks=check_truncation(size,boxes,trace)
    if status!='review':return status,ticks
    hstatus,hticks=horizontal_axis(size,boxes,trace)
    return (hstatus,hticks) if hstatus!='review' else (status,ticks)
