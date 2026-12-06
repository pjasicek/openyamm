"""Cross-reference every measured failure, including LOD duplicates, to both reference sources and phase-locked poses."""
from common import *
from html import escape
from urllib.parse import urlencode
from collections import Counter
import csv
rv=ROOT/'review/correction1';qa=[json.loads(path.read_text()) for path in
 [ROOT/'review/before/body-gates/gates.json',ROOT/'work/review1_before/review/after/body-gates/gates.json',ROOT/'review/after/body-gates/gates.json']]
def key(r):return tuple(r[v] for v in ['asset','clip','lod','gate','region'])
maps=[{key(r):r for r in j['gates']} for j in qa]
for j,m in zip(qa,maps):assert len(j['gates'])==len(m)
keys=sorted({k for m in maps for k,r in m.items() if r['status'] in ['FAIL','UNVERIFIED']})
duration=json.loads((ROOT/'review/contracts.json').read_text())['role_seconds']
labels=['installed','previous','revised']
def url(r,baseline,t):
    clip=r['clip'];view='feet' if any(k in r['gate'] for k in ('sole','foot','knee','contact_pct','airborne','lift')) else 'grip' if r['gate'].startswith('grip_') else 'three-quarter'
    q=dict(take='Standing' if clip=='static' else clip,view=view,t=round((t or 0)/duration.get(clip,1),7),level=int(r['lod'][-1]) if r['lod'][-1].isdigit() else 0)
    if 'shadow' in r['lod']:q['shadow']=1
    if baseline=='live':q['baseline']='live'
    return '../viewer/?'+urlencode(q)
entries=[];ht=["<!doctype html><meta charset=utf-8><title>Warrior gate inventory</title><style>body{font:15px system-ui;color:#222;max-width:1550px;margin:2em auto}table{border-collapse:collapse;width:100%}td,th{padding:.35em .6em;border-bottom:1px solid #ccc;text-align:left}th{position:sticky;top:0;background:#e6ecef}a{color:#16578c}.FAIL,.UNVERIFIED{background:#ffeadc}</style><h1>Physical and motion gate inventory</h1><p>Each row gives the worst measurement and its time for each file. Pose links synchronize both actors at the corresponding witness time. Whole-cycle limits and static geometry have no single failure frame. Amounts use the units in the gate name.</p><p><a href='index.html'>Hand surface witnesses</a> · <a href='stance.png'>Planted and airborne feet</a> · <a href='gate-inventory.csv'>Download rows</a></p><table><thead><tr><th>Gate / region</th><th>Clip / mesh</th><th>Limit</th><th>Installed</th><th>Previous</th><th>Revised</th></tr></thead><tbody>"]
for k in sorted(keys,key=lambda k:(maps[-1].get(k,{}).get('status')!='FAIL',k[3],k)):
    rows=[m.get(k) for m in maps];r=next(v for v in reversed(rows) if v);entry=dict(zip(['asset','clip','lod','gate','region'],k))
    cells=[]
    for label,v in zip(labels,rows):
        entry.update({label+'_'+c:v[c] if v else None for c in ('status','threshold','worst','time_s','samples')})
        if not v:cells.append('<td>—</td>');continue
        txt=f"{v['status']} {v['worst']:.3f}" if v['worst'] is not None else v['status']
        if v['time_s'] is not None:txt+=f" · {v['time_s']:.4f} s"
        link=url(r,'live' if label=='installed' else 'previous',v['time_s'])
        cells.append(f"<td class='{v['status']}'><a href='{escape(link)}'>{txt}</a></td>")
    entries.append(entry);ht.append(f"<tr><td>{r['asset']} · {r['gate']}<br>{r['region']}</td><td>{r['clip']}<br>{r['lod']}</td><td>{escape(r['comparison'])} {r['threshold']}</td>{''.join(cells)}</tr>")
with (rv/'gate-inventory.csv').open('w') as f:
    writer=csv.DictWriter(f,fieldnames=entries[0]);writer.writeheader();writer.writerows(entries)
(rv/'failures.html').write_text(''.join(ht)+'</tbody></table>')
save(rv/'gate-counts.json',{s:{'source':j['assets'][0]['sha256'],'counts':j['counts'],'failures':dict(Counter(r['gate'] for r in j['gates'] if r['status']=='FAIL'))} for s,j in zip(labels,qa)})
