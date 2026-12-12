"""Recompute development coverage. Never reads validation or test images."""
from benchmark import records,ROOT
from PIL import Image
from geometry import measure
from evidence import card
from pathlib import Path
import json,csv
out=Path(__file__).parent
with (out/'measurements.csv').open('w',newline='',encoding='utf8') as f:
    writer=csv.writer(f)
    writer.writerow(['row','method','direction','values','unit','lengths_px','baseline'])
    for i,_ in records('dev'):
        p=ROOT/f'{i}.json'
        if not p.exists():
            writer.writerow([i,'missing'])
            continue
        with Image.open(p.with_suffix('.img')) as im:
            result=json.loads(p.read_text())
            r=measure(im,result['boxes'])
        if not r:
            writer.writerow([i,'manual'])
            continue
        writer.writerow([i]+[r[k] for k in ('source','direction','values','unit','lengths','base')])
        if i==259:
            (out/'example.png').write_bytes(card(r['values'],r['lengths'],0,3,r['source'],result['sha256'],r['unit'],r))
