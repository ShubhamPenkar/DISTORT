"""Verify the rendering contract before allowing an experiment to run."""
from generate import DEST,inputs,digest
from collections import Counter,defaultdict
from PIL import Image
import math,json

def verify():
    if not __debug__:raise RuntimeError('Enable Python assertions for verification')
    source={r['csv_sha256']:(r,names,v) for r,_,names,v in inputs()}
    rows=[json.loads(line) for line in (DEST/'manifest.jsonl').read_text().splitlines()]
    groups=defaultdict(set)
    keys=set()
    for m in rows:
        group=m['group'];kind=m['kind'];q=m['parameter']
        groups[group].add(m['split'])
        key=group,m['theme'],kind,q
        assert key not in keys
        keys.add(key)
        r,names,v=source[group]
        assert m['table_id']==r['id'] and v==[b['value'] for b in m['bars']]
        assert names==[b['category'] for b in m['bars']]
        assert len(set(b['display'] for b in m['bars']))==len(names),m['table_id']
        p=DEST/m['file']
        assert digest(p.read_bytes())==m['sha256']
        with Image.open(p) as im:
            assert list(im.size)==m['canvas']
            im.verify()
        lo,hi=m['domain']
        assert all(lo<=x<=hi for x in v)
        assert m['baseline']==(min(v)*q if kind=='truncation' else 0)
        axis=0 if m['orientation']=='horizontal' else 1
        sign=1 if axis==0 else -1
        ticks=[t['position'][axis] for t in m['ticks']]
        delta=[(b-a)*sign for a,b in zip(ticks,ticks[1:])]
        assert all(x<0 for x in delta) if kind=='inversion' else all(x>0 for x in delta)
        if kind=='uneven':assert abs(sum(delta[:3])/sum(delta)-q)<1e-4
        else:assert max(delta)-min(delta)<.01
        for j,b in enumerate(m['bars']):
            assert all(0<=x<w for pt in b['polygon'] for x,w in zip(pt,m['canvas']))
            span=(b['end'][axis]-b['start'][axis])*sign
            assert abs(span)==b['pixels']
            assert (span*b['value']<0)==(kind=='inversion')
            t=(b['value']-lo)/(hi-lo)
            base=(m['baseline']-lo)/(hi-lo)
            def f(x):return 2*q*min(x,.5)+2*(1-q)*max(0,x-.5) if kind=='uneven' else x
            depth=1+(q/(1-q))*(j+.5)/len(v) if kind=='perspective' else 1
            length=(800 if axis==0 else 509)
            assert abs(abs(f(t)-f(base))*length/depth-b['pixels'])<.002
    assert len(groups)==24 and all(len(s)==1 for s in groups.values())
    assert Counter(m['kind'] for m in rows)==dict(control=72,truncation=207,inversion=72,uneven=144,perspective=144)
    assert len({m['sha256'] for m in rows})==len(rows)
    print('Verified:',len(rows),Counter(m['split'] for m in rows))
    return rows
if __name__=='__main__':verify()
