"""Compute benchmark counts. Read images and OCR before joining annotation labels."""
import csv,json,hashlib
from pathlib import Path
from collections import Counter
from PIL import Image
from benchmark import ROOT,records
from detector import infer
from geometry import measure
from functools import lru_cache
OUT=Path(__file__).parent
def fingerprint(im):
    a=list(im.convert("L").resize((9,8)).getdata())
    return sum((a[j]>a[j+1])<<j for j in range(72) if j%9!=8)
def evaluate():
    seen={}
    signatures=[]
    rows=[]
    for split in ['dev','val']:
        for i,x in records(split):
            p=ROOT/f'{i}.img'
            f=p.with_suffix('.json')
            row=dict(split=split,row=i,truth=int('truncated axis' in x['misleader']),status='missing',axis='',method='',match='',near='',sha256='')
            rows.append(row)
            if not p.exists():continue
            sha=hashlib.sha256(p.read_bytes()).hexdigest()
            row.update(sha256=sha)
            if sha in seen:
                row.update(status='duplicate',match=seen[sha])
                continue
            seen[sha]=i
            if not f.exists():
                row.update(status='no OCR')
                continue
            d=json.loads(f.read_text())
            assert d['sha256']==sha
            with Image.open(p) as im:
                fp=fingerprint(im)
                matches=[idx for idx,other in signatures if (fp^other).bit_count()<=2]
                signatures.append((i,fp))
                result=measure(im,d['boxes'])
            row.update(status='ok',axis=infer(d['size'],d['boxes'])[0],method=result['source'] if result else 'manual',near=' '.join(map(str,matches)))
    with (OUT/'audit.csv').open('w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    for split in ['dev','val']:
        allrows=[r for r in rows if r['split']==split]
        print(split,Counter(r['status'] for r in allrows))
        valid=[r for r in allrows if r['status']=='ok']
        print('near',[(r['row'],r['near']) for r in valid if r['near']])
        print(Counter(r['method'] for r in valid))
        print(Counter((r['truth'],r['axis']) for r in valid))
if __name__=='__main__':evaluate()
