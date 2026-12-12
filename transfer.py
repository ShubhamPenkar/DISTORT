"""One frozen transfer probe. Never reads Misviz test images or trains on real charts."""
import csv, json
from pathlib import Path
import numpy as np, cv2
from PIL import Image
from sklearn.svm import LinearSVC
from sklearn.metrics import confusion_matrix,balanced_accuracy_score,precision_score,recall_score,f1_score,average_precision_score
from generate import HERE,DEST,digest
from verify_render import verify
from benchmark import ROOT,records

hog=cv2.HOGDescriptor((160,112),(32,32),(16,16),(16,16),9)
def features(path):
    if isinstance(path,Image.Image):
        return features_from_image(path)
    with Image.open(path) as im:
        return features_from_image(im)

def features_from_image(im):
    im.thumbnail((160,112))
    image=Image.new('RGB',(160,112),'white')
    image.paste(im,((160-im.width)//2,(112-im.height)//2),im.getchannel('A') if 'A' in im.getbands() else None)
    return hog.compute(np.asarray(image.convert('L'))).flatten()
def run():
    rows=verify()
    model=LinearSVC(C=1,class_weight='balanced',random_state=0,dual=True,max_iter=10000)
    fit=[r for r in rows if r['split']=='fit']
    model.fit([features(DEST/r['file']) for r in fit],[int(r['kind']=='truncation') for r in fit])
    scores={}
    def score(name,X,y):
        margin=model.decision_function(X)
        pred=margin>=0
        tn,fp,fn,tp=map(int,confusion_matrix(y,pred,labels=[0,1]).ravel())
        scores[name]=dict(n=len(y),tp=tp,fp=fp,fn=fn,tn=tn,precision=precision_score(y,pred,zero_division=0),
          recall=recall_score(y,pred),f1=f1_score(y,pred),balanced_accuracy=balanced_accuracy_score(y,pred),
          average_precision=average_precision_score(y,margin),prevalence=float(np.mean(y)))
        return margin
    check=[r for r in rows if r['split']=='check']
    score('same_renderer_new_tables',[features(DEST/r['file']) for r in check],[int(r['kind']=='truncation') for r in check])
    actual=dict(records('val'))
    with (HERE/'audit.csv').open() as f:
        eligible=[r for r in csv.DictReader(f) if r['split']=='val' and r['status']=='ok']
    X=[];y=[]
    for row in eligible:
        i=int(row['row'])
        path=ROOT/f'{i}.img'
        if not path.exists() or digest(path.read_bytes())!=row['sha256']:raise ValueError(f'Missing or different image {i}. Reproduce the frozen cohort before scoring.')
        X.append(features(path))
        y.append(int('truncated axis' in actual[i]['misleader']))
    margins=score('misviz_validation_original_labels',X,y)
    print(json.dumps(scores,indent=2))
    (HERE/'transfer.json').write_text(json.dumps(scores,indent=2))
    with (HERE/'transfer.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['misviz_val_row','truncation_annotation','svm_margin','flag'])
        writer.writerows((row['row'],label,float(m),int(m>=0)) for row,label,m in zip(eligible,y,margins))
if __name__=='__main__':run()
