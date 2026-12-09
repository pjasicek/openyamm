"""Populate the common two-model review page using the actual MM6 binding and native references."""
import json,yaml,hashlib
from pathlib import Path
from surface import Glb,P
root=P/'review/viewer';root.mkdir(exist_ok=True)
s=(P.parent/'rework_20261202/compare_viewer/index.html').read_text()
s=s.replace('../../mm6_goblin/review_20261006','../../../mm6_goblin/review_20261006')
s=s.replace('MM6–MM8 Before / After','New Sorpigal villager').replace('MM6–MM8 before / after','New Sorpigal villager')
a=s.index('      <div style="color:var(--muted)">The installed');b=s.index('      <input id="search"',a)
s=s[:a]+'''      <a target="_blank" style="color:#9edfd4" href="../../../new_sorpigal_3d_stage1_20261006/pfem/source/generation_inputs/native_variants.png"><img alt="Original MM6 villager, three dress colours" src="../../../new_sorpigal_3d_stage1_20261006/pfem/source/generation_inputs/native_variants.png" style="width:100%;height:auto">MM6 sprite reference</a>
      <a style="color:#9edfd4" href="../outside/tiers.png" target="_blank">All three in New Sorpigal</a>
      <a style="color:#9edfd4" href="../inside/tiers.png" target="_blank">All three indoors</a>
      <a style="color:#9edfd4" href="../../references_hd/new_three_quarter.png" target="_blank">New modelling reference</a>
'''+s[b:]
s=s.replace('<div class="label" id="lb">Before','<div class="label" id="lb">Previous model').replace('id="la">Candidate','id="la">New model')
s=s.replace("const STREAMS = ['all', 'texture', 'clips', 'attack', 'rebuild'];","const STREAMS = ['all'];")
s=s.replace("role = s.includes('attack') || s.includes('rebuild') ? 'attack_melee' : s.includes('clips') ? 'hit' : 'standing';","role = 'standing';")
s=s.replace('</style>', '#search, #chips, #list { display:none }\n</style>')
(root/'index.html').write_text(s)
before=P/'work/mm6_pfem_before.glb';after=P/'export/mm6_pfem.glb'
def url(f):return '/'+str(f.relative_to(P.parents[2]))+'?r='+hashlib.sha256(f.read_bytes()).hexdigest()[:12]
g=Glb(after)
clips={a['name']:{'duration':max(float(g.acc(sm['input']).max()) for sm in a['samplers'])} for a in g.j['animations']}
tiers=[]
for row in yaml.safe_load((P/'work/mm6-original-bindings.yml').read_text()):
 cfg=dict(skin=row['skin'],scale=row['scale'],yaw=row['yaw_offset'],clips={**row['clips'],**{k:row['animation'][k] for k in ['cast','run']}},attachments=[])
 tiers.append(dict(descriptor=row['descriptor'],before=cfg,after=cfg))
model=dict(stem='mm6_pfem',name='MM6 female villager',worlds=['mm6'],streams=['rebuild'],tiers=tiers,before=url(before),after=url(after),notes=[dict(stream='rebuild',status='Original kept',text='The new body uses the MM9 PeasantFemale skeleton and the same nine bound clips as the previous model.')])
(root/'manifest.json').write_text(json.dumps(dict(clips=clips,models=[model]),indent=2)+'\n')
