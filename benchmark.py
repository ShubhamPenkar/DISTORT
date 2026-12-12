from pathlib import Path
import hashlib, json, requests, concurrent.futures, sys
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent.parent/'work'
DATA=ROOT/'misviz.json'
URL='https://raw.githubusercontent.com/UKPLab/acl2026-misviz/6a6612b4a3216ea4eaef157043347c0405d70f0a/data/misviz/misviz.json'
def records(split):
    ROOT.mkdir(exist_ok=True)
    if not DATA.exists():
        r=requests.get(URL,timeout=60)
        r.raise_for_status()
        DATA.write_bytes(r.content)
    assert hashlib.sha256(DATA.read_bytes()).hexdigest()=='32c7592003c4507ae4edae3d52a553e512d44a30d48a6167dbce750e48e2c966'
    return [(i,x) for i,x in enumerate(json.loads(DATA.read_bytes())) if x['split']==split and x['chart_type']==['bar chart']]
def fetch(pair):
    i,x=pair
    p=ROOT/f'{i}.img'
    if p.exists(): return 'cached'
    u=x['image_url']
    if urlparse(u).hostname not in {'i.redd.it','64.media.tumblr.com','i.imgur.com','raw.githubusercontent.com','i.reddituploads.com','specials-images.forbesimg.com','cdn.static-economist.com','cf.broadsheet.ie','offlinehbpl.hbpl.co.uk','imgur.com'}:return 'skipped'
    try:
        r=requests.get('https://'+u.split('://',1)[1],timeout=12,allow_redirects=False)
        if r.status_code==200 and r.headers.get('Content-Type','').startswith('image/') and len(r.content)<15000000:
            p.write_bytes(r.content)
            return 'saved'
        return str(r.status_code)
    except requests.RequestException:return 'unavailable'
if __name__=='__main__':
    from collections import Counter
    split=sys.argv[1]
    if split not in ['dev','val','test']:raise ValueError(split)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        print(Counter(pool.map(fetch,records(split))))
