"""Generate review copies of each colour LOD with the wool recoloured, plus the four shadow casters."""
from pathlib import Path
import copy, hashlib, io, json, sys
from PIL import Image

P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parent / f) for f in ('claude_shared', 'mm7_m274_texpass_claude/scripts')]
from region_variants import read_glb, write_glb, _compact
from viewer_variants import image, bake

round6='--s6b' in sys.argv
revision='Astra S6b' if round6 else 'Astra S5'
viewer = P / 'review/viewer'
doc, binary = read_glb(P / 'export' / (P.name + '.glb'))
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
        if 'openyamm_region_mask' not in extras:
            assert mat['name'].startswith('MageHead')
            continue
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
    models.append(dict(id=out.stem, label=label, palette=str(801+i) if i<3 and not shadow else '', staff=staff_url, url=out.name+'?v='+h[:12],
                       sha256=h, revision=revision))

staff,wood=read_glb(P/'export/mm6_pmn2_staff_astra.glb')
staff_levels=[0]+staff['meshes'][0]['extras']['openyamm_lods']
for level, idx in enumerate([0]+levels['openyamm_lods']):
    pole=copy.deepcopy(staff)
    pole['meshes']=[pole['meshes'][staff_levels[level]]]
    pole['meshes'][0].pop('extras',None)
    out=viewer/f'ash_lod{level}.glb'
    write_glb(out,*_compact(pole,wood))
    staff_url=out.name+'?v='+hashlib.sha256(out.read_bytes()).hexdigest()[:12]
    for i,(tier,shade) in enumerate(zip(variants,['Crimson','Green','Steel blue','Violet'],strict=True)):
        build(idx,tier['name']+f'_lod{level}',f"Mage {'ABCD'[i]} · {shade} · LOD {level}",i)
    build(levels['openyamm_shadow_lods'][level],f'shadow_lod{level}',f'Shadow mesh · LOD {level}',shadow=True)
assert len(models)==20
clips={}
for anim in doc['animations']:
    k=anim['name']
    seconds=doc['accessors'][anim['samplers'][0]['input']]['max'][0]
    mode='loop' if k in ('Standing','Walking','Jog','Running','Dead') else 'once'
    source='Astra · MM6 mage'
    if k in ['Attack','Cast']:
        release=(46 if k=='Cast' else 48)/60 if round6 else .98
        source+=f' · staff release at {release:.3f} s'
    if k=='Jog':source+=' · chase'
    clips[k]=dict(label=k,duration=seconds,mode=mode,provenance=source,anchors=[])
clips['Standing']['anchors']=[dict(label='Native stance',time=0,phase='MM6',
    source_images=['../../../mm6_pmn2/native_variants/pmn2sta'+str(i)+'_{palette}.png' for i in range(5)])]
manifest = dict(revision=revision, default_model=models[0]['id'], default_clip='Standing',
                models=models, clips=clips, issues=[], feedback='feedback/user_feedback.json',
                model=models[0]['url'], model_sha256=models[0]['sha256'])
(viewer/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
