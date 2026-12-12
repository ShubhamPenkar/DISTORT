import json, sys, hashlib
import numpy as np
import cv2
from benchmark import ROOT,records
sys.path.insert(0,str(ROOT/'libs'))
from rapidocr_onnxruntime import RapidOCR

def extract(engine,data):
    im=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_COLOR)
    if im is None:
        from PIL import Image
        from io import BytesIO
        im=cv2.cvtColor(np.asarray(Image.open(BytesIO(data)).convert('RGB')),cv2.COLOR_RGB2BGR)
    if min(im.shape[:2])<100: raise ValueError('Invalid or tiny image')
    out,_=engine(im,use_cls=False)
    return dict(size=list(im.shape[:2]),boxes=out or [],sha256=hashlib.sha256(data).hexdigest())

if __name__=='__main__':
    engine=RapidOCR(intra_op_num_threads=3,inter_op_num_threads=1)
    for i,_ in records(sys.argv[1]):
        p=ROOT/f'{i}.img'
        if p.exists() and not p.with_suffix('.json').exists():
            try:
                result=extract(engine,p.read_bytes())
                p.with_suffix('.json').write_text(json.dumps(result))
                print(i,len(result['boxes']),flush=True)
            except Exception as e:print(i,e)
