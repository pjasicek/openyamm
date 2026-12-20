"""Use the shared renderer at fixed locations when there are no escaping triangles to frame."""
import json,sys
from PIL import Image
from sheets import grid,P

stage=P/'work/s6'
review=P/'review/s6'
views=[
    ('Face',[0,-70,1580],[0,-1,0],.25),
    ('Left hand',[389,0,891],[.83,-.56,0],.228),
    ('Right hand',[-389,0,891],[-.83,-.56,0],.228),
    ('Belt',[0,-100,1070],[0,-1,0],.396),
    ('Hair',[0,-36,1590],[0,1,.48],.3)]
if sys.argv[1]=='plan':
    audit=json.loads((review/'uv_audit.json').read_text())
    assert all(not (p['escaping'] or p['off'] or p['cross']) for p in audit['nodes']['M362'][0])
    clusters=[dict(center=[x/1000,z/1000,-y/1000],normal=[a,c,-b],size=size,tris=[])
              for _,(x,y,z),(a,b,c),size in views]
    plan=dict(source=audit['source'],reduced=audit['reduced'],node='M362',clusters=clusters,
              tiers=[dict(name='base',map={})],cells=str(stage/'cells'))
    (stage/'closeups.json').write_text(json.dumps(plan,indent=2))
else:
    assert sys.argv[1]=='sheet'
    grid('s6/uv_closeups',2,[(f'{view[0]}   /   {label}   /   base colour',
          Image.open(stage/f'cells/{j}_{version}_base_close.png').convert('RGB'))
          for j,view in enumerate(views) for version,label in [('src','S5'),('red','S6')]])
