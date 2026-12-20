"""Generate review copies of each colour LOD with the hair and hose recoloured, plus the four shadow casters."""
from pathlib import Path
import copy, hashlib, io, json, sys
from PIL import Image

P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parent / f) for f in ('claude_shared', 'mm7_m274_texpass_claude/scripts')]
from region_variants import read_glb, write_glb, _compact
from viewer_variants import image, bake

revision='Astra · Stage 4 candidate'
palettes=[333,334,59,60,61,62,339,340,341]
viewer = P / 'review/viewer'
doc, binary = read_glb(P / 'export' / 'mm7_m332.glb')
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
        base = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        mask = image(scene, binary, extras['openyamm_region_mask']['index'])
        colour = bake(image(scene, binary, base).convert('RGB'), mask, extras['openyamm_region_ramps'])
        buf = io.BytesIO()
        Image.fromarray(colour).save(buf, 'PNG')
        image_id = scene['textures'][base]['source']
        scene['images'][image_id]['bufferView'] = len(scene['bufferViews'])
        data+=bytes(-len(data)%4)
        scene['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=buf.tell()))
        data.extend(buf.getvalue())
    out = viewer / (model_id + '.glb')
    scene, packed = _compact(scene, data)
    assert len(scene['materials']) == (1 if shadow else 2) and len(scene['images']) == (0 if shadow else 6)
    if shadow:
        del scene['images'], scene['textures']
    write_glb(out, scene, packed)
    h = hashlib.sha256(out.read_bytes()).hexdigest()
    models.append(dict(id=out.stem, label=label, palette=str(palettes[i]) if not shadow else '', url=out.name+'?v='+h[:12],
                       sha256=h, revision=revision))

for level, idx in enumerate([0]+levels['openyamm_lods']):
    for i,tier in enumerate(variants):
        build(idx,tier['name']+f'_lod{level}',f"{tier['name'][5:]} · Palette {palettes[i]} · LOD {level}",i)
    build(levels['openyamm_shadow_lods'][level],f'shadow_lod{level}',f'Shadow mesh · LOD {level}',shadow=True)
assert len(models)==40
clips={}
for anim in doc['animations']:
    k=anim['name']
    seconds=doc['accessors'][anim['samplers'][0]['input']]['max'][0]
    mode='loop' if k in ('Standing','Walking','Jog','Running','Dead') else 'once'
    source='Astra · MM7 elven villager'
    if k=='Jog':source+=' · chase'
    clips[k]=dict(label=k,duration=seconds,mode=mode,provenance=source,anchors=[])
manifest = dict(revision=revision, source_sha256=hashlib.sha256((P/'export/mm7_m332.glb').read_bytes()).hexdigest(),
                default_model=models[0]['id'], default_clip='Standing',
                models=models, clips=clips, issues=[], feedback='feedback/user_feedback.json',
                model=models[0]['url'], model_sha256=models[0]['sha256'])
(viewer/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')

template=P.parent/'mm6_pman_astra/review/viewer'
for name in ['index.html','review.js']:
    s=(template/name).read_text().replace('MM6','MM7').replace('mm6-pman','mm7-m332').replace('mm6:pman','mm7:m332')
    s=s.replace('mm6_pman','mm7_m332').replace('pman_astra','m332_astra').replace('PeasantM1','M332')
    s=s.replace('New Sorpigal villager','Elven villager').replace('New Sorpigal · Male villager','M332 · Elven villager')
    s=s.replace('Stage 6 review · Lighter distance levels','Stage 4 candidate')
    s=s.replace('Tunic hem','Belt and sheath').replace('See Standing for the five native views of this tier.', 'See S4 and S3 comparison sheets in review.')
    s=s.replace('head:[0,1.599,0.01,0.68]', 'head:[0,1.605,0.04,0.71]')
    s=s.replace('[-0.12,0.13,-0.78,3.66]', '[0.1,0.13,-0.83,4.0]')
    (viewer/name).write_text(s)
feedback=viewer/'feedback/user_feedback.json'
feedback.parent.mkdir(exist_ok=True)
if not feedback.exists():feedback.write_text('{"findings":[]}\n')
