from pathlib import Path
import csv,random,hashlib,requests
from collections import Counter
from decimal import Decimal
from PIL import Image
out=Path(__file__).resolve().parent
root=out.parent/'work'/'pairs'
root.mkdir(parents=True,exist_ok=True)
url='https://raw.githubusercontent.com/vis-nlp/Chart-to-text/main/statista_dataset/dataset/'
def get(path):
    p=root/Path(path).name
    if not p.exists():
        r=requests.get(url+path,timeout=40)
        r.raise_for_status()
        p.write_bytes(r.content)
    return p
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
meta=get('metadata.csv')
rows=list(csv.DictReader(meta.open(encoding='utf-8-sig')))
d={int(x['id']):x for x in rows}
assert len(rows)==len(d)
sets={}
files=[meta]
for split in ('train','val','test'):
    f=get('dataset_split/'+split+'_index_mapping.csv')
    files.append(f)
    ids=[int(x[8:-4]) for x in f.read_text().splitlines() if x.startswith('two_col-')]
    assert len(set(ids))==len(ids) and not any(set(ids)&s for s in sets.values())
    sets[split]=set(ids)
    print(split,Counter(d[i]['chartType'] for i in ids))
assert set.union(*sets.values())==set(d)
rng=random.Random(20261212)
sample=sum([rng.sample(sorted(i for i in sets['train'] if d[i]['chartType']==typ),12) for typ in ['column','bar']],[])
# Store only the length and digest of each manually reviewed display sequence.
def hashseq(seq):
    return hashlib.sha256('|'.join(str(v.normalize()) for v in seq).encode()).hexdigest()
visible={
    11754: (11, 'fb1ba9bde04041c722ea5514c4172cb33dcca3dbe2deb66bb16c0daed61237d4'),
    13022: (3, '48c23892baf77a2083bee07ca7b0b30c495e83ffb578fae7afddf3d69786de83'),
    12295: (5, '62cad2dc4145c8b0d07a2bb3c20dec45710d06863509d4c019a9d048a5ef2b85'),
    4993: (9, '476758196078f8100f6e0d66c07a32f24a59817e0fdc0eaef8a64ce8c3c4750b'),
    7326: (19, '6a5173bbf159e4621aa956641a416f3465a39efb0de1b7d9461b61efb7dd83fa'),
    27564: (8, 'd14f57dcab68546bb56ef9e44e730f577fd4738cc6f86dfb712e6c23dbe26473'),
    26045: (6, 'aa4a3fdef490929acf84f74d11b3f56a871fc91f6716d10dfcc5dc68e91f13ec'),
    20080: (0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
    25755: (17, 'c51c229f5656e8e188db994907f4400d9b70ef37460c75254c0be6dcb8ea5f36'),
    22145: (4, '867351eae01cbf69f656c77773e519d5d9000574201f78f70e37bcbdbd6fd03d'),
    24966: (8, '39c389ff761d49d5d94d665474c748c18b88c61eaaf90093dc38a5b18a06d244'),
    26120: (8, '44aa49ef6d8c1afde302f0cab88367f93f16a62546324671c55bff002efc29ee'),
    295: (9, '5106fcdccb1843746d01d45703137ab16d0b1ad8ab1add397f844b0c542b54ae'),
    2326: (10, 'dafdc0f70eac6ce8e5710a1ef043acc28b37c0212a6a2462cbe890c3b6560433'),
    4081: (10, '6fae33969d3edfd096643a933005489069fcdde81e6317c38b275faf541caa2b'),
    13921: (10, '5558e615f09bba06cd66fa19462831f58a52a3ac6e665d485e24a90ede71ee80'),
    17996: (9, '7784e09a59d24fc6e4839f0462e259265af5c7f31eac4422828e57097fd7896d'),
    8210: (6, 'd13030cd9cf1160d6bb5e30d3d733cd5f6aac70bf676918b55b592f7b56b412c'),
    19188: (30, '3d2958a2f14f8365d88e8e852b517d52c342171005cae71dda89916d385dd84b'),
    14370: (15, 'b719cd91107d9d21c5686026726d04b41c9c3c7e9dc34416f8c373ba841ba138'),
    10976: (10, '8f24137c4110fd32bad2ed6d4a56f787685e6e8b5b6bb39476965ac5ade95600'),
    22745: (16, 'ba1ee0a961338847e950f479e6db7256dc2e4271837aba42a4caea027a28271c'),
    2824: (0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
    19783: (5, '172142d028924b0473d5917ebcc5e1a9c88bd76c5763651e69cea057f3c2219e'),
}
assert sample==list(visible)
audit=[]
for i in sample:
    png=get('imgs/'+str(i)+'.png')
    table=get('data/'+str(i)+'.csv')
    files.extend([png,table])
    with Image.open(png) as im:
        im.load()
        w,h=im.size
    data=list(csv.reader(table.open(encoding='utf-8-sig')))[1:]
    assert all(len(r)==2 and r[0].strip() for r in data)
    v=[Decimal(s.strip().rstrip('%')) for _,s in data]
    count,expected=visible[i]
    order='no printed values' if not count else 'same' if expected==hashseq(v) else 'reverse' if expected==hashseq(v[::-1]) else 'inspect'
    if order=='inspect':raise ValueError(f'Review changed values for {i}')
    audit.append(dict(id=i,split='train',chart=d[i]['chartType'],width=w,height=h,rows=len(v),printed=count,numeric_order=order,negative=min(v)<0,percent=any('%' in s for _,s in data),unique_categories=len(set(r[0] for r in data))==len(data),image_sha256=sha(png),csv_sha256=sha(table)))
print(Counter(r['numeric_order'] for r in audit),sum(r['printed'] for r in audit),sum(r['rows'] for r in audit),len(set(r['image_sha256'] for r in audit)))
sources=[{d[i]['URL'].strip() for i in s if d[i]['URL'].strip() and d[i]['chartType'] in ('column','bar')} for s in sets.values()]
print('shared URLs', [len(sources[i]&sources[j]) for i,j in ((0,1),(0,2),(1,2))])
with (out/'Pair-review.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=audit[0]);writer.writeheader();writer.writerows(audit)
manifest=out/'Source-hashes.txt'
content=''.join(sha(f)+'  '+f.name+'\n' for f in files)
if manifest.exists() and content!=manifest.read_text():raise ValueError('Source revision changed, review again')
manifest.write_text(content)
