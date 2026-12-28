"""Generate a patch and a full private manifest from the current three rows."""
from pathlib import Path
import difflib,hashlib,yaml
p=Path(__file__).resolve().parents[1]
ready=p/'work/ready_b3';cand=p/'work/cand/cooked/worlds/mm8/models'
cand.mkdir(exist_ok=True,parents=True)
path='assets_dev/worlds/mm8/models/actors.yml'
text=(p.parents[2]/path).read_text()
result=text
rows=[]
for letter in 'ABC':
    key='- descriptor: Dark Dwarf '+letter+'\n'
    assert text.count(key)==1
    old=text[text.index(key):text.index('\n\n',text.index(key))]
    row=old
    for s,t in [('1.4009','1.375'),('2.896','2.565'),('3.1509','2.740'),('mm8_m632_crossbow.glb','mm8_m632_crossbow_astra.glb')]:
        assert row.count(s)==1
        row=row.replace(s,t)
    result=result.replace(old,row)
    r=yaml.safe_load(row)[0]
    assert r['skin']=='m632_'+letter.lower() and r['attachments'][0]['node']=='Crossbow'
    assert all(ev['impact']==1.05 for ev in r['animation']['events'].values())
    rows.append(row+'\n')
(ready/'actors_rows.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),result.splitlines(True),'a/'+path,'b/'+path)))
(p/'review/b/rows.yml').write_text('\n'.join(rows))
(cand/'actors.yml').write_text(result)
with (ready/'sha256.txt').open('w') as stream:
    for name in ['mm8_m632.glb','mm8_m632_crossbow_astra.glb','actors_rows.patch']:
        print(hashlib.sha256((ready/name).read_bytes()).hexdigest(),name,sep='  ',file=stream)
