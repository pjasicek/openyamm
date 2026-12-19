"""Build browser models for each colour tier and the requested distance levels."""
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
light = '--light' in sys.argv
meshes = doc['meshes']
models = []
for level in range(4 if light else 1):
    doc['meshes'] = [meshes[level]]
    doc['meshes'][0].pop('extras',None)
    for i, (tier, shade) in enumerate(zip(variants, ['Green', 'Brown', 'Teal'])):
        scene = copy.deepcopy(doc)
        for prim in scene['meshes'][0]['primitives']:
            maps = prim.pop('extensions')[ext]['mappings']
            prim['material'] = next(x['material'] for x in maps if i in x['variants'])
        mat = scene['materials'][scene['meshes'][0]['primitives'][0]['material']]
        extras = mat.pop('extras')
        base = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        mask = image(scene, binary, extras['openyamm_region_mask']['index'])
        colour = bake(image(scene, binary, base).convert('RGB'), mask, extras['openyamm_region_ramps'])
        buf = io.BytesIO()
        Image.fromarray(colour).save(buf, 'PNG')
        image_id = scene['textures'][base]['source']
        scene['images'][image_id]['bufferView'] = len(scene['bufferViews'])
        scene['bufferViews'].append(dict(buffer=0, byteOffset=len(binary), byteLength=buf.tell()))
        suffix = f'_lod{level}' if level else ''
        out = viewer / (tier['name'] + '_astra' + suffix + '.glb')
        scene, packed = _compact(scene, binary + buf.getvalue())
        assert len(scene['materials']) == 2 and len(scene['images']) == 6
        write_glb(out, scene, packed)
        h = hashlib.sha256(out.read_bytes()).hexdigest()
        models.append(dict(id=out.stem, label='PeasantF1 ' + 'ABC'[i] + ' · ' + shade + (f' · LOD{level}' if light else ''),
                           palette=str(786+i), url=out.name+'?v='+h[:12], sha256=h, revision=f'Astra light LOD{level}' if light else 'Astra S4'))

gate = json.loads((P/'review/gate_s4.json').read_text())
sources = json.loads((P/'review/gate_s2.json').read_text())['clips']
credits = dict(Attack='Authored shooing gesture · impact at 0.500 s, frame 15',
               Dead='Hold of the final Death pose')
clips = {}
for name, data in gate['clips'].items():
    source = credits.get(name) or 'MM9 PeasantFemale · ' + sources[name]['source'] + ' · fitted to Astra'
    mode = 'loop' if name in ('Standing','Walking','Running','Dead') else 'once'
    clips[name] = dict(label=name, duration=data['seconds'], mode=mode, provenance=source, anchors=[])
clips['Standing']['anchors'] = [dict(label='Native stance', time=0, phase='MM6',
    source_images=['../../../mm6_pfem/native_variants/pfemsta'+str(i)+'_{palette}.png' for i in range(5)])]
manifest = dict(revision='Astra light' if light else 'Astra S4', default_model=models[0]['id'], default_clip='Standing',
                models=models, clips=clips, issues=[], feedback='feedback/user_feedback.json',
                model=models[0]['url'], model_sha256=models[0]['sha256'])
(viewer/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
