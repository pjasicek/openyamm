"""Populate the standard review viewer using the installed tier materials and the ladder's baked ramp images."""
import hashlib
import json
import re
import sys
from pathlib import Path

p = Path(__file__).resolve().parents[1]
v = p / 'review/viewer'
sys.path.insert(0,str(p.parents[2]/'tools'))
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from build_actor_lods import read_glb, write_glb
from glb_pose import Glb, Model

template = p.parent/'mm9_peasantm2d_claude/review/viewer'
html = re.sub(r'<title>.*?</title>', '<title>MM7 Hydra reduction review</title>', (template/'index.html').read_text())
html = re.sub(r'<header>.*?</header>', '<header><h1>MM7 Hydra reduction review</h1><p>Compare the installed Hydra and the deepest trial at the same pose and camera.</p></header>', html)
html = html.replace('Arms / wrists','Front legs').replace('Shoulders / wings','Necks').replace('>Hands<','>Torso<').replace('Left palm faces backward during the sweep.','Head or body detail to inspect.')
(v/'index.html').write_text(html)
js = (template/'review.js').read_text()
for old,new in [('mm6-natm-claude','mm7-m266-reduce2'),('MM9 Highwayman','MM7 Hydra'),('mm9:highwayman','mm7:m266'),('mm9_highwayman_claude','mm7_m266_reduce2_codex'),('Meshy preset. No native running animation and no claimed sprite-frame correspondence.','')]:
    js = js.replace(old,new)
config = json.loads((p.parent/'mm7_m266_texpass_claude/texpass.json').read_text())
js = re.sub(r'const focuses = \{.*?\};','const focuses = '+json.dumps(config['focuses'])+';',js)
(v/'review.js').write_text(js)
src = p/'work/before_rework/mm7_m266.glb'
model = Model(Glb(src))
clips = {k:dict(label=k,duration=model.clip_times(k)[-1],mode='once' if k in ('Attack','Hit','Death') else 'loop',
                provenance='Installed MM7 Hydra clip',anchors=[]) for k in model.clips}
models = []
for tag,path in [('before',src),('r20',p/'work/r20.glb')]:
    for tier,name in enumerate(('Fire Hydra','Air Hydra','Chaos Hydra')):
        d,b = read_glb(path)
        keys = d['extensions']['KHR_materials_variants']['variants']
        skin = keys[tier]['name']
        for prim in d['meshes'][0]['primitives']:
            base = d['materials'][prim['material']]['name']
            mat = next(mp['material'] for mp in prim.pop('extensions')['KHR_materials_variants']['mappings'] if tier in mp['variants'])
            prim['material'] = mat
            colour = d['materials'][mat]['pbrMetallicRoughness']['baseColorTexture']
            texture = dict(d['textures'][colour['index']])
            image = p/'work/tiers'/f'tex_{base}_{skin}.png'
            assert image.is_file()
            texture['source'] = len(d['images'])
            d['images'].append({'uri':'../../work/tiers/'+image.name})
            colour['index'] = len(d['textures'])
            d['textures'].append(texture)
        # three.js displays the scene's LOD0. Keep only scene meshes to avoid loading unused alternate materials.
        assert [n['mesh'] for n in d['nodes'] if 'mesh' in n] == [0]
        d['meshes'][0].pop('extras',None)
        d['meshes'] = d['meshes'][:1]
        d['extensions'].pop('KHR_materials_variants')
        d['extensionsUsed'].remove('KHR_materials_variants')
        outfile = v/f'{skin}_{tag}.glb'
        write_glb(outfile,d,b)
        h = hashlib.sha256(outfile.read_bytes()).hexdigest()
        label = 'installed' if tag == 'before' else 'trial'
        models.append(dict(id=outfile.stem,label=f'{name} · {label}',revision=tag,sha256=h,url=outfile.name))
(v/'manifest.json').write_text(json.dumps(dict(default_model='m266_a_before',default_clip='Standing',
    revision='mm7-hydra-reduce2',model='MM7 Hydra',clips=clips,models=models,feedback='feedback.json'),indent=2)+'\n')
if not (v/'feedback.json').exists():
    (v/'feedback.json').write_text('{"findings":[]}\n')
