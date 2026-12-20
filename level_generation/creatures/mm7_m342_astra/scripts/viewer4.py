"""Generate review copies of each colour LOD with the wool recoloured, plus the four shadow casters."""
from pathlib import Path
import copy, hashlib, io, json, sys
from PIL import Image

P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parent / f) for f in ('claude_shared', 'mm7_m274_texpass_claude/scripts')]
from region_variants import read_glb, write_glb, _compact
from viewer_variants import image, bake

stage = 6 if sys.argv[1:] == ['s6'] else 5 if sys.argv[1:] == ['s5'] else 4
revision = f'Astra · Stage {stage} candidate'
viewer = P / 'review/viewer'
doc, binary = read_glb(P / 'export/mm7_m342.glb')
ext = 'KHR_materials_variants'
variants = doc.pop('extensions')[ext]['variants']
assert doc.pop('extensionsUsed') == [ext]
viewer.mkdir(exist_ok=True)
levels = doc['meshes'][0]['extras']
models = []
paired = {}
def build(index, model_id, label, i=0, shadow=False, source=(doc,binary)):
    original,binary = source
    scene = copy.deepcopy(original)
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
        # Both sides of the comparison have identical embedded maps and ramps.
        if stage==6 and index==0 and original is not doc:
            png = paired.pop(base)
        else:
            mask = image(scene, binary, extras['openyamm_region_mask']['index'])
            colour = bake(image(scene, binary, base).convert('RGB'), mask, extras['openyamm_region_ramps'])
            buf = io.BytesIO()
            Image.fromarray(colour).save(buf, 'PNG')
            png = buf.getvalue()
            if stage==6 and index==0:
                paired[base] = png
        image_id = scene['textures'][base]['source']
        scene['images'][image_id]['bufferView'] = len(scene['bufferViews'])
        scene['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=len(png)))
        data.extend(png)
    out = viewer / (model_id + '.glb')
    scene, packed = _compact(scene, data)
    assert len(scene['materials']) == (1 if shadow else 2) and len(scene['images']) == (0 if shadow else 6)
    if shadow:
        del scene['images'], scene['textures']
    write_glb(out, scene, packed)
    h = hashlib.sha256(out.read_bytes()).hexdigest()
    models.append(dict(id=out.stem, label=label, palette=str(343+i) if not shadow else '', url=out.name+'?v='+h[:12],
                       sha256=h, revision=revision))

for level, idx in enumerate([0]+levels['openyamm_lods']):
    for i,tier in enumerate(variants):
        build(idx,tier['name']+f'_lod{level}',f"{tier['name'][5:]} · Palette {343+i} · LOD {level}",i)
        if stage==6 and level==0:
            if i==0:
                previous=read_glb(P/'work/before_reduce/mm7_m342.glb')
                previous[0].pop('extensions')
                previous[0].pop('extensionsUsed')
            build(idx,tier['name']+'_before',f"{tier['name'][5:]} · Stage 5 original · LOD 0",i,source=previous)
    build(levels['openyamm_shadow_lods'][level],f'shadow_lod{level}',f'Shadow mesh · LOD {level}',shadow=True)
assert len(models)==(49 if stage==6 else 40)
clips={}
for anim in doc['animations']:
    k=anim['name']
    seconds=doc['accessors'][anim['samplers'][0]['input']]['max'][0]
    mode='loop' if k in ('Standing','Walking','Jog','Walk2','Dead') else 'once'
    source='Astra · MM7 townswoman'
    if k=='Jog':source+=' · chase'
    clips[k]=dict(label=k,duration=seconds,mode=mode,provenance=source,anchors=[])
manifest = dict(revision=revision, default_model=models[0]['id'], default_clip='Standing',
                models=models, clips=clips, issues=[], feedback='feedback/user_feedback.json',
                model=models[0]['url'], model_sha256=models[0]['sha256'])
if stage==6:
    manifest['candidate_sha256']=hashlib.sha256((P/'export/mm7_m342.glb').read_bytes()).hexdigest()
(viewer/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')

template=P.parent/'mm6_pman_astra/review/viewer'
for name in ['index.html','review.js']:
    s=(template/name).read_text().replace('MM6','MM7').replace('mm6-pman','mm7-m342').replace('mm6:pman','mm7:m342')
    s=s.replace('mm6_pman','mm7_m342').replace('pman_astra','m342_astra').replace('PeasantM1','M342')
    s=s.replace('New Sorpigal villager','Townswoman').replace('New Sorpigal · Male villager','M342 · Townswoman')
    s=s.replace('Stage 6 review · Lighter distance levels',f'Stage {stage} · Candidate')
    (viewer/name).write_text(s)
feedback=viewer/'feedback/user_feedback.json'
feedback.parent.mkdir(exist_ok=True)
if not feedback.exists():feedback.write_text('{"findings":[]}\n')
