"""Build a local scorecard from the row-level audit, without embedding source images."""
import csv
from collections import Counter
from pathlib import Path
base=Path(__file__).parent
rows=list(csv.DictReader((base/'audit.csv').open()))
def pct(n,total):return f'{100*n/total:.1f}%' if total else 'n/a'
html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DISTORT · Benchmark report</title><style>
body{margin:40px auto;padding:0 24px;max-width:950px;background:#f5f6f1;color:#17383b;font:16px/1.55 system-ui}
header{border-bottom:1px solid #bacbca;padding-bottom:12px;letter-spacing:.12em}
h1{font-size:36px;letter-spacing:-.04em;line-height:1.2}article{background:white;padding:20px;border-radius:12px;margin-bottom:20px}
h2{margin:0 0 10px}a{color:#006e61}section{display:flex;gap:2rem;flex-wrap:wrap}b{display:block;font-size:30px}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
td,th{padding:7px;border-bottom:1px solid #cbdcd9;text-align:right}td:first-child,th:first-child{text-align:left}
aside{background:#e0eee7;padding:14px;border-radius:8px}small{color:#446164}summary{cursor:pointer}
</style><header>DISTORT　 /　 0.3　 ·　 BENCHMARK</header>
<h1>Exploratory Misviz results</h1><aside><strong>Exploratory scores only · Dataset review pending</strong><p>We found two pie charts tagged as bar charts (246 and 1736), a disputed truncation label (258) and uneven availability by host. Horizontal and unlabelled charts also fall outside the left-axis rule. Counts below retain all original annotations. These numbers cannot establish product accuracy.</p><a href="Dataset-review.md">Read the input audit</a> · <a href="input_review.csv">Inspect the inventory</a></aside>
<p>Misviz records tagged exclusively as bar charts. The test split is reserved. The tool checks for a truncated left axis and separately attempts to measure bars. These outputs answer different questions.</p>"""
for split in ['val','dev']:
    pool=[r for r in rows if r['split']==split]
    ok=[r for r in pool if r['status']=='ok']
    n=len(ok)
    counts=Counter((r['truth'],r['axis']) for r in ok)
    tp,fp=counts['1','flag'],counts['0','flag']
    positives=sum(r['truth']=='1' for r in ok)
    methods=Counter(r['method'] for r in ok)
    label='Validation' if split=='val' else 'Development'
    html+=f"""<article><h2>{label}</h2><section>
    <div>Unique images scored<b>{n} / {len(pool)}</b></div>
    <div>Flag precision<b>{pct(tp,tp+fp)}</b>{tp} of {tp+fp} flags</div>
    <div>Flag recall<b>{pct(tp,positives)}</b>{tp} of {positives} positives</div></section>
    <p>Records outside scoring: {', '.join(f'{k} ({v})' for k,v in Counter(r['status'] for r in pool if r['status']!='ok').items()) or 'none'}.
    The complete split contains {sum(r['truth']=='1' for r in pool)} positive labels.</p>
    <table><tr><th>Misviz annotation</th><th>Flag</th><th>Zero visible</th><th>Review</th></tr>"""
    for t in ['1','0']:
        html+='<tr><td>'+('Truncated axis' if t=='1' else 'Other')+'</td>'+''.join(f'<td>{counts[t,d]}</td>' for d in ['flag','zero visible','review'])+'</tr>'
    review=sum(r['axis']=='review' for r in ok)
    html+=f"""</table><p>{review} images ({pct(review,n)}) need axis review. Unflagged positives count as misses in recall. A zero tick alone cannot rule out all distortion.</p>
    <aside>Bar measurements proposed on {n-methods['manual']} of {n} charts ({pct(n-methods['manual'],n)}). The system used printed labels on {methods['Printed labels']} and axis interpolation on {methods['Axis estimate']}. This is availability, not numerical accuracy.</aside>"""
    for title,selection in [('Flagged rows',[r for r in ok if r['axis']=='flag']),('Missed positives',[r for r in ok if r['axis']!='flag' and r['truth']=='1']),('Possible visual duplicates',[r for r in ok if r['near']])]:
        html+=f'<details><summary>{title} ({len(selection)})</summary>'+', '.join(r['row'] for r in selection)+'</details>'
    html+='</article>'
html+="""<h2>Interpretation</h2><p>The images are a convenience subset of a curated benchmark. Missing links and rate limits can bias results. Exact duplicate files are excluded in development-first order. A coarse perceptual hash flags near matches for review but may miss duplicates. No claim about accuracy on arbitrary screenshots follows from these scores.</p>
<p><a href="audit.csv">Download row-level data</a> · <a href="https://aclanthology.org/2026.acl-long.398/">Misviz paper</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0 annotations</a></p>"""
(base/'Benchmark.html').write_text(html,encoding='utf8')
