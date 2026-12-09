import csv
import hashlib
import json
import struct
from pathlib import Path
p=Path(__file__).resolve().parents[2];w=p/'work/review1'
def scores(folder,stem):
    with (folder/'scores.tsv').open() as stream:
        return {int(r['lod']):[float(r['outline_pct']),float(r['colour_diff'])] for r in csv.DictReader(stream,delimiter='\t') if r['model']==stem}
def sha(f):
    with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
prior=scores(w/'references','december');signed=scores(w/'references','signed')
def score_entry(file,audit):
    m=scores(audit,file.stem)
    with file.open('rb') as stream:
        n=struct.unpack_from('<I',stream.read(20),12)[0];g=json.loads(stream.read(n))
    count=lambda mesh:sum(g['accessors'][pr['indices']]['count']//3 for pr in g['meshes'][mesh]['primitives'])
    extras=g['meshes'][0]['extras']
    missed={k:[label for label,failed in [
                ('absolute outline',m[k][0]>(6 if k==2 else 13)),
                ('absolute colour',m[k][1]>(max(16,m[1][1]+3) if k==2 else 19.5)),
                ('December outline',m[k][0]>prior[k][0]+.5),('December colour',m[k][1]>prior[k][1]+1),
                ('v1 outline',m[k][0]>signed[k][0]+.5),('v1 colour',m[k][1]>signed[k][1]+1)] if failed] for k in (2,3)}
    return dict(model=file.stem,file=str(file),sha256=sha(file),audit=str(audit),scores=m,
                color=list(map(count,[0,*extras['openyamm_lods']])),shadow=list(map(count,extras['openyamm_shadow_lods'])),
                missed=missed,passes=not any(missed.values()))
all_rows=[score_entry(w/(m+'.glb'),w/'references') for m in ['december','signed']]
for d in [w/'mm6_hrp',p/'work/review1-curved/mm6_hrp']:
    for entry in json.loads((d/'result.json').read_text())['steps']:
        step=entry['step'];all_rows.append(score_entry(d/(step+'.glb'),d/('audit_'+step)))
all_rows.append(score_entry(w/'param.glb',w/'map-audit'))
assert all_rows[-1]['passes'] and all(not row['passes'] for row in all_rows[2:-1])
(p/'review/review1/ladder.json').write_text(json.dumps(all_rows,indent=2))
