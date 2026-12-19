"""Generate review copies of each colour LOD with both sets recoloured, plus the four shadow casters."""
from pathlib import Path
import copy, hashlib, io, json, sys
from PIL import Image

P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parent / f) for f in ('claude_shared', 'mm7_m274_texpass_claude/scripts')]
from region_variants import read_glb, write_glb, _compact
from viewer_variants import image, bake

viewer = P / 'review/viewer'
doc, binary = read_glb(P / 'export' / (P.name + '.glb'))
ext = 'KHR_materials_variants'
variants = doc.pop('extensions')[ext]['variants']
assert doc.pop('extensionsUsed') == [ext]
viewer.mkdir(exist_ok=True)
levels = doc['meshes'][0]['extras']
models = []
colours = {}
def build(index, model_id, label, i=0, shadow=False, doc=doc, binary=binary):
    scene = copy.deepcopy(doc)
    scene['meshes'] = [scene['meshes'][index]]
    scene['meshes'][0].pop('extras', None)
    data = bytearray(binary)
    for prim in scene['meshes'][0]['primitives']:
        maps = prim.pop('extensions')[ext]['mappings']
        if shadow:
            prim['material'] = 0
            scene['materials'][0] = dict(name='Caster', pbrMetallicRoughness=dict(
                baseColorFactor=[.17,.18,.20,1], metallicFactor=0, roughnessFactor=1))
            continue
        prim['material'] = next(x['material'] for x in maps if i in x['variants'])
        mat = scene['materials'][prim['material']]
        extras = mat.pop('extras')
        base = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        key = (model_id.split("_")[0] if not label else "fighter",prim['material'])
        if key not in colours:
            mask = image(scene, binary, extras['openyamm_region_mask']['index'])
            colour = bake(image(scene, binary, base).convert('RGB'), mask, extras['openyamm_region_ramps'])
            buf = io.BytesIO()
            Image.fromarray(colour).save(buf, 'PNG')
            colours[key] = buf.getvalue()
        image_id = scene['textures'][base]['source']
        scene['images'][image_id]['bufferView'] = len(scene['bufferViews'])
        scene['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=len(colours[key])))
        data.extend(colours[key])
    out = viewer / (model_id + '.glb')
    scene, packed = _compact(scene, data)
    if label:
        assert len(scene['materials']) == (1 if shadow else 2) and len(scene['images']) == (0 if shadow else 6)
    if shadow:
        del scene['images'], scene['textures']
    write_glb(out, scene, packed)
    if not label:
        return
    h = hashlib.sha256(out.read_bytes()).hexdigest()
    models.append(dict(id=out.stem, label=label, palette=str(212-i), url=out.name+'?v='+h[:12],
                       sha256=h, revision='Astra S8'))

for level, idx in enumerate([0] + levels['openyamm_lods']):
    for i, (tier, shade) in enumerate(zip(variants, ['Fighter','Soldier','Veteran'])):
        build(idx, tier['name']+f'_lod{level}', f"Tier {'ABC'[i]} · {shade} · LOD {level}", i)
for level, idx in enumerate(levels['openyamm_shadow_lods']):
    build(idx, f'shadow_lod{level}', f'Shadow mesh · LOD {level}', shadow=True)
assert len(models) == 16

durations = json.loads((P/'work/inputs.json').read_text())['clips_s']
assert set(durations)=={clip['name'] for clip in doc['animations']}
for prop in ('axe','shield'):
    gear, data = read_glb(P/'work'/f'mm6_figc_{prop}.glb')
    assert gear.pop('extensions')[ext]['variants']==variants
    gear.pop('extensionsUsed')
    for i, tier in enumerate(variants):
        build(0,prop+'_'+str(212-i),None,i,doc=gear,binary=data)
    build(0,prop+'_shadow',None,shadow=True,doc=gear,binary=data)
clips = {}
for name, seconds in durations.items():
    take = {'Attack':'AttackMelee · impact at 0.85 s','Hit':'Hit','Death':'Death2','Dead':'Death2 · last pose'}
    if name in take:
        source = ('MM9 dwarf · ' if name=='Attack' else 'MM9 clan soldier · ')+take[name]+' · Astra retarget'
    elif name=='Standing':
        source = 'Astra · authored motion'
    else:
        donor = {'Sprint':'Running','Jog':'Running','Running':'Walking'}.get(name,name)
        source = 'MM9 clan soldier · '+donor+' · Astra retarget'
    mode = 'loop' if name in ('Standing','Walking','Sprint','Jog','Running','Dead') else 'once'
    clips[name] = dict(label=name, duration=seconds, mode=mode, provenance=source, anchors=[])
clips['Standing']['anchors'] = [dict(label='Native stance', time=0, phase='MM6',
    source_images=['../../../mm6_figc/native_variants/figcsta'+str(i)+'_{palette}.png' for i in range(5)])]
manifest = dict(revision=models[0]['revision'], default_model=models[0]['id'], default_clip='Standing',
                models=models, clips=clips, issues=[], feedback='feedback/user_feedback.json',
                model=models[0]['url'], model_sha256=models[0]['sha256'])
(viewer/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
