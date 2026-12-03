"""Populate the standard comparison viewer with each painted tier and its six actor-manifest attachments."""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import yaml
p = Path(__file__).resolve().parents[1]
v = p / 'review/viewer'
sys.path.insert(0,str(p.parents[2]/'tools'))
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from build_actor_lods import read_glb, write_glb
from glb_pose import Glb, Model

template = p.parent/'mm9_peasantm2d_claude/review/viewer'
html = re.sub(r'<title>.*?</title>', '<title>MM8 Naga reduction review</title>', (template/'index.html').read_text())
html = re.sub(r'<header>.*?</header>', '<header><h1>MM8 Naga reduction review</h1><p>Installed body and deepest trial with all six swords.</p></header>', html)
html = html.replace('Arms / wrists','Arms / grips').replace('Shoulders / wings','Shoulders').replace('>Boots<','>Coils<')
(v/'index.html').write_text(html)
actors = yaml.safe_load((p/'work/before_rework/actors_at_launch.yml').read_text())['actors']
attachments = actors[0]['attachments']
assert len(attachments)==6 and all(a['attachments']==attachments for a in actors)
(v/'swords').mkdir(exist_ok=True)
props = {}
for item in attachments:
    source = p.parents[2]/'assets_source'/item['model']
    shutil.copyfile(source,v/'swords'/source.name)
    props[item['node']] = 'swords/'+source.name
js = (template/'review.js').read_text().replace('mm6-natm-claude','mm8-m624-reduce2').replace('MM9 Highwayman','MM8 Naga').replace('mm9:highwayman','mm8:m624').replace('mm9_highwayman_claude','mm8_m624_reduce2_codex').replace('barbarian_${current}','naga_${current}').replace('Meshy preset. No native running animation and no claimed sprite-frame correspondence.','')
js = re.sub(r'const focuses = \{.*?\};','const focuses = {body:[0,1.35,-0.23,5.8],head:[-.02,2.03,.03,.87],arms:[0,1.48,.08,3.2],shoulders:[0,1.6,0,2.3],skirt:[0,.9,-.15,2],feet:[0,.28,-.48,3.4]};',js)
marker = '  if(serial!==loadSerial)'
assert js.count(marker)==1
js = js.replace(marker,'''  await Promise.all(Object.entries('''+json.dumps(props)+''').map(async ([name,url])=>{
    const socket=gltf.scene.getObjectByName(name);
    if(!socket)throw new Error('Missing sword socket '+name);
    const sword=await new GLTFLoader().loadAsync(url);
    sword.scene.traverse(o=>{o.name='held_'+o.name;});
    socket.add(sword.scene);
  }));
'''+marker)
(v/'review.js').write_text(js)
src=p/'work/before_rework/mm8_m624.glb'
model=Model(Glb(src))
clips={k:dict(label=k,duration=model.clip_times(k)[-1],mode='once' if k in ('Attack','Hit','Death','Cast') else 'loop',
              provenance='Installed MM8 Naga clip',anchors=[]) for k in model.clips}
models=[]
for label,path in [('before',src),('r20',p/'work/r20.glb')]:
    for tier,actor in enumerate(actors):
        d,b=read_glb(path)
        skin=actor['skin']
        assert d['extensions']['KHR_materials_variants']['variants'][tier]['name']==skin
        prim,=d['meshes'][0]['primitives']
        mat=next(m['material'] for m in prim.pop('extensions')['KHR_materials_variants']['mappings'] if tier in m['variants'])
        prim['material']=mat
        base=d['materials'][mat]['pbrMetallicRoughness']['baseColorTexture']
        tex=dict(d['textures'][base['index']])
        img=p/'work/tiers'/f'tex_Naga_A_{skin}.png'
        assert img.exists()
        tex['source']=len(d['images'])
        d['images'].append({'uri':'../../work/tiers/'+img.name})
        base['index']=len(d['textures'])
        d['textures'].append(tex)
        d['meshes'][0].pop('extras')
        d['meshes']=d['meshes'][:1]
        d['extensions'].pop('KHR_materials_variants')
        d['extensionsUsed'].remove('KHR_materials_variants')
        out=v/f'{skin}_{label}.glb'
        write_glb(out,d,b)
        models.append(dict(id=out.stem,label=f"{['Naga','Naga Warrior','Naga Queen'][tier]} · {label}",
                           revision=label,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),url=out.name))
(v/'manifest.json').write_text(json.dumps(dict(default_model='naga_a_before',default_clip='Standing',
    revision='mm8-naga-reduce2',model='MM8 Naga',clips=clips,models=models,feedback='feedback.json'),indent=2)+'\n')
if not (v/'feedback.json').exists():
    (v/'feedback.json').write_text('{"findings":[]}\n')
