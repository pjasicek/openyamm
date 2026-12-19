"""Generate review copies of each colour LOD with both sets recoloured, plus the four shadow casters."""
from pathlib import Path
import copy, hashlib, io, json, sys
from PIL import Image

P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parent / f) for f in ('claude_shared', 'mm7_m274_texpass_claude/scripts')]
from region_variants import read_glb, write_glb, _compact
from viewer_variants import image, bake

viewer = P / 'review/viewer'
stage = 's5' if 's5' in sys.argv else 's4'
if stage == 's5':
    staff, buf = read_glb(P / 'export/mm6_cle_staff_astra.glb')
    for i in range(4):
        piece = copy.deepcopy(staff)
        piece['meshes'] = [piece['meshes'][i]]
        piece['meshes'][0].pop('extras', None)
        write_glb(P / f'work/staff_lod{i}.glb', *_compact(piece, bytearray(buf)))
doc, binary = read_glb(P / 'export' / 'mm6_cle.glb')
ext = 'KHR_materials_variants'
variants = doc.pop('extensions')[ext]['variants']
assert doc.pop('extensionsUsed') == [ext]
viewer.mkdir(exist_ok=True)
levels = doc['meshes'][0]['extras']
models = []
def build(index, model_id, label, i=0, shadow=False):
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
        if 'openyamm_region_mask' not in extras:continue
        base = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        mask = image(scene, binary, extras['openyamm_region_mask']['index'])
        colour = bake(image(scene, binary, base).convert('RGB'), mask, extras['openyamm_region_ramps'])
        buf = io.BytesIO()
        Image.fromarray(colour).save(buf, 'PNG')
        image_id = scene['textures'][base]['source']
        scene['images'][image_id]['bufferView'] = len(scene['bufferViews'])
        scene['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=buf.tell()))
        data.extend(buf.getvalue())
    out = viewer / (model_id + '.glb')
    scene, packed = _compact(scene, data)
    assert len(scene['materials']) == (1 if shadow else 2) and len(scene['images']) == (0 if shadow else 6)
    if shadow:
        del scene['images'], scene['textures']
    write_glb(out, scene, packed)
    h = hashlib.sha256(out.read_bytes()).hexdigest()
    staff='staff_lod'+model_id[-1]+'.glb'
    prop=P/'work'/staff
    sha=hashlib.sha256(prop.read_bytes()).hexdigest()
    models.append(dict(staff='../../work/'+staff+'?v='+sha[:12],id=out.stem, label=label, palette=str(674+i), url=out.name+'?v='+h[:12],
                       sha256=h, revision='Astra ' + stage.upper()))

for level, idx in enumerate([0] + levels['openyamm_lods']):
    for i, (tier, shade) in enumerate(zip(variants, ['Acolyte','Cleric','Priest'])):
        build(idx, tier['name']+f'_lod{level}', f"Cleric {'ABC'[i]} · {shade} · LOD {level}", i)
for level, idx in enumerate(levels['openyamm_shadow_lods']):
    build(idx, f'shadow_lod{level}', f'Shadow mesh · LOD {level}', shadow=True)
assert len(models) == 16

gate = json.loads((P/'review'/stage/'gate.json').read_text())
clips = {}
for name, data in gate['clips'].items():
    source = dict(Attack='Spell Cast · staff at 0.5333 s',Cast='Mirrored Spell Cast · palm at 0.5500 s',
                  Death='Dying (7)',Dead='End of Death').get(name,'Cleric · Astra')
    mode = 'loop' if name in ('Standing','Walking','Jog','Dead') else 'once'
    clips[name] = dict(label=name, duration=data['seconds'], mode=mode, provenance=source, anchors=[])
clips['Standing']['anchors'] = [dict(label='Native stance', time=0, phase='MM6',
    source_images=['../../../mm6_cle/native_variants/clesta'+str(i)+'_{palette}.png' for i in range(5)])]
manifest = dict(revision='Astra ' + stage.upper(), default_model=models[0]['id'], default_clip='Standing',
                models=models, clips=clips, issues=[], feedback='feedback/user_feedback.json',
                model=models[0]['url'], model_sha256=models[0]['sha256'])
(viewer/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
