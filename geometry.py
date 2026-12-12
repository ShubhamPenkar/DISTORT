"""Find repeated solid bars, then compare their lengths to printed values or a scale."""
import cv2, numpy as np, re, itertools
from statistics import median

def groups(im, contrast=False):
    w,h=im.size
    k=min(1,1200/max(w,h))
    rgb=np.asarray(im.resize((round(w*k),round(h*k))).convert('RGB'))
    sat=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)[:,:,1]
    if contrast:
        lum=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
        sat=np.where(lum<99 if np.median(lum)>135 else lum>130,255,0).astype('uint8')
    for direction in ('vertical','horizontal'):
        if contrast and direction=='horizontal':continue
        mask=sat if direction=='vertical' else np.rot90(sat)
        H,W=mask.shape
        bw=max(3,int(.009*W))
        if contrast:
            m=cv2.morphologyEx((mask>47).astype('uint8'),cv2.MORPH_OPEN,np.ones((max(5,int(.021*H)),max(5,int(.016*W))),'uint8'))
        else:
            m=cv2.morphologyEx((mask>47).astype('uint8'),cv2.MORPH_CLOSE,np.ones((max(3,int(.009*H)),3),'uint8'))
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((max(4,int(.017*H)),bw),'uint8'))
        stats=cv2.connectedComponentsWithStats(m)[2][1:]
        rects=[(int(x),int(y),int(b),int(l)) for x,y,b,l,a in stats if bw<=b<.33*W and .038*H<l<.93*H and a>.71*b*l]
        for x,y,b,l in rects:
            g=sorted(r for r in rects if abs(r[2]-b)<=.22*b and abs(r[1]+r[3]-y-l)<.014*H)
            if len(g)<2 or g[0][0]==g[-1][0] or max(r[3] for r in g)<.15*H:continue

            yield direction,[[round(v/k) for v in (r if direction=='vertical' else (H-r[1]-r[3],r[0],r[3],r[2]))] for r in g]

def numbers(boxes):
    for box,t,s in boxes:
        m=re.fullmatch(r'([$₹£€]?)(\d+(?:,\d{3})*(?:\.\d+)?)([%kKmMbB]?)',t.strip())
        if m and s>.75:
            x,y=np.mean(box,axis=0)
            yield float(x),float(y),float(m[2].replace(',','')),m[1]+m[3]

def original_measure(im,boxes):
    from recovery import recover
    regular = candidate(im,boxes,False) or candidate(im,boxes,True)
    if regular:
        return regular
    vertical = (max((g for d,g in groups(im,c) if d=="vertical"),key=len,default=[]) for c in (False,True))
    return recover(im,list(numbers(boxes)),vertical)

def measure(im,boxes):
    from recovery import horizontal_labels
    g=original_measure(im,boxes)
    if g:return g
    tokens=list(numbers(boxes))
    if len(tokens)<3:return None
    return horizontal_labels(im.width,tokens,groups(im))

def candidate(im,boxes,contrast):
    w,h=im.size
    nums=list(numbers(boxes))
    d,g=max(groups(im,contrast),key=lambda item:(len(item[1]),sum(b*l for x,y,b,l in item[1])),default=('',[]))
    if not g:return None
    horizontal=d=='horizontal'
    lengths=[r[2] if horizontal else r[3] for r in g]
    # Reject likely stacks and split bars with another chromatic block above.
    if not horizontal and not contrast:
        count=0
        for x,y,b,l in g:
            if y<.08*h: continue
            crop=im.crop((x+b//4,max(0,y-int(.08*h)),x+3*b//4,y)).convert('RGB')
            if np.mean(cv2.cvtColor(np.asarray(crop),cv2.COLOR_RGB2HSV)[:,:,1]>55)>.68:count+=1
        if count>=2:return None
    ends=[]
    for x,y,b,l in g:
        if horizontal:
            candidates=[(abs(X-x-b),v,u) for X,Y,v,u in nums if abs(Y-y-l/2)<l*.58 and abs(X-x-b)<.08*w]
        else:
            candidates=[(abs(Y-y),v,u) for X,Y,v,u in nums if abs(X-x-b/2)<b*(.77 if contrast else .65) and abs(Y-y)<.085*h]
        if not candidates:break
        ends.append(min(candidates))
    # Keep a contiguous measured prefix only when at least four labels align.
    if contrast and 4<=len(ends)<len(g):
        g=g[:len(ends)]
        lengths=lengths[:len(ends)]
    if len(ends)==len(g) and len({u for _,v,u in ends})==1 and min(v for _,v,u in ends)>0:
        vals=[v for _,v,u in ends]
        if np.std(lengths)>0 and np.std(vals)>0 and np.corrcoef(vals,lengths)[0,1]>.94 and len(set(vals))>1 and max(vals)/min(vals)<100 and not all(1900<=v<=2100 for v in vals):
            return dict(direction=d,bars=g,values=vals,lengths=lengths,unit=ends[0][2],source='Printed labels',base=None)
    if horizontal:return None
    left=min(r[0] for r in g)
    ticks=[p for p in nums if p[0]<min(left,.32*w)]
    best=[]
    for a,b in itertools.combinations(sorted(ticks,key=lambda p:p[1]),2):
        if b[1]-a[1]<.24*h or a[2]<=b[2]:continue
        slope=(a[2]-b[2])/(b[1]-a[1])
        zero=a[1]+a[2]/slope
        fit=[p for p in ticks if p[3]==a[3] and abs(p[0]-a[0])<.035*w and abs(p[1]+p[2]/slope-zero)<max(3,.009*h)]
        if b in fit and len(fit)>len(best):best=fit
    if len(set(p[2] for p in best))<3:return None
    if sum(1 for X,Y,v,u in nums if X>max(x+b for x,y,b,l in g) and Y<.8*h and u!=best[0][3])>=3:return None
    m,c=np.polyfit([p[1] for p in best],[p[2] for p in best],1)
    bottom=median(y+l for x,y,b,l in g)
    base=float(c+m*bottom)
    if abs(base)<abs(m)*max(3,.01*h):base=0.
    if base<0 or abs(bottom-max(p[1] for p in best))>.055*h:return None
    vals=[round(float(base-m*l),3) for l in lengths]
    # Propagate the printed tick precision through the linear least-squares fit.
    from uncertainty import radius
    radii={num:radius(t) for p,t,score in boxes for num in numbers([(p,t,score)])}
    design=np.array([[p[1],1] for p in best])
    weights=np.array([[bottom-l,1] for l in lengths]) @ np.linalg.pinv(design)
    bounds=(np.abs(weights) @ [radii[p] for p in best]).tolist()
    return dict(direction=d,bars=g,values=vals,lengths=lengths,unit=best[0][3],source='Axis estimate',base=round(base,3),rounding=bounds,precision_source='tick envelope')
