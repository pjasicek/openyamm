"""Rebake from Stage 4's saved surface correspondence and replace only maps in the two accepted exports."""
import hashlib
import json
import shutil
import sys
from palette import Glb, P, R, W, models

original = W/'before_4b/export'
build = W/'s4b'
inputs = W/'final'/P.name
textures = P/'textures'
far = P.parent/'lod_repair_claude/scripts'
actor = 'mm6_nobl_astra.glb'
sword = 'mm6_nobl_sword_astra.glb'
ramps = json.loads((textures/'ramps.json').read_text())
ramp_key = 'openyamm_region_ramps'

def data(g, i):
    view = g.json['bufferViews'][i]
    start = view.get('byteOffset', 0)
    return g.bin[start:start+view['byteLength']]

def patch(source, target, images):
    g = Glb(source)
    doc = g.json
    ids = {im['name']:im['bufferView'] for im in doc['images']}
    assert images.keys() <= ids.keys()
    replacements = {ids[name]:path.read_bytes() for name,path in images.items()}
    binary = bytearray()
    for i,view in enumerate(doc['bufferViews']):
        blob = replacements[i] if i in replacements else data(g,i)
        binary.extend(bytes(-len(binary)%4))
        view.update(byteOffset=len(binary),byteLength=len(blob))
        binary.extend(blob)
    g.bin = binary
    doc['buffers'][0]['byteLength'] = len(binary)
    for mat in doc['materials']:
        if mat['name'].startswith('Noble_body_'):
            idx = 'ABC'.index(mat['name'].split('_')[2])
            mat['extras'][ramp_key][1]['colors'] = ramps[idx][1]['colors']
    g.write(target)
    result = Glb(target)
    assert all(data(result,i) == blob for i,blob in replacements.items())

def prepare():
    folder = build/'bake_morning'
    folder.mkdir(parents=True,exist_ok=True)
    for level in (2,3):
        file = f'lod{level}.npz'
        shutil.copyfile(inputs/'bake_fitted'/file,folder/file)
    patch(inputs/'fitted.built.glb',build/'morning.built.glb',near)

def proof(file, images):
    source = models/file.replace('_astra','')
    target = build/file
    assert source.read_bytes() == (original/file).read_bytes()
    a,b = Glb(source),Glb(target)
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    stats = dict(installed_source=sha(source),export=sha(target),changed_images=[],tunic_ramps=0)
    # Normalize only offsets, sizes of replaced PNGs and the one approved ramp. Compare all remaining JSON.
    b.json['buffers'][0]['byteLength'] = a.json['buffers'][0]['byteLength']
    for src,dst in zip(a.json['materials'],b.json['materials'],strict=True):
        if src['name'].startswith('Noble_body_'):
            k = 'ABC'.index(src['name'].split('_')[2])
            assert dst['extras'][ramp_key] == ramps[k]
            dst['extras'][ramp_key][1]['colors'] = src['extras'][ramp_key][1]['colors']
            stats['tunic_ramps'] += 1
    assert stats['tunic_ramps'] == (9 if file == actor else 0)
    pngs = {im['bufferView']:im['name'] for im in a.json['images']}
    totals = [0,0]
    hashes = [hashlib.sha256(),hashlib.sha256()]
    for i,(l,r) in enumerate(zip(a.json['bufferViews'],b.json['bufferViews'],strict=True)):
        x,y = data(a,i),data(b,i)
        if i not in pngs:
            assert x == y, (file,i)
            totals[0] += 1
            totals[1] += len(y)
            hashes[0].update(x)
            hashes[1].update(y)
        elif x != y:
            assert pngs[i] in images
            stats['changed_images'].append(pngs[i])
            r['byteLength'] = l['byteLength']
        r.pop('byteOffset',None)
        l.pop('byteOffset',None)
    assert a.json == b.json
    assert set(stats['changed_images']) == set(images)
    assert {v['bufferView'] for v in b.json['accessors']} == set(range(len(b.json['bufferViews']))) - pngs.keys()
    stats.update(non_image_views=totals[0],bytes_compared=totals[1],installed_payload=hashes[0].hexdigest(),
                 export_payload=hashes[1].hexdigest(),all_non_map_json_identical=True)
    return stats

near = {name:textures/(name+'.png') for name in ('body_basecolor','head_basecolor','body_normal')}

def publish():
    sys.path.insert(0,str(far))
    from balance import balance
    filtered = balance(build,'morning')
    changed = {actor:near.copy(),sword:{'sword_basecolor':textures/'sword_basecolor.png'}}
    for level in (2,3):
        for i,part in enumerate(('body','head')):
            for channel in (['basecolor','normal'] if not i else ['basecolor']):
                name = f'Noble_{part}_A_lod{level}_{channel}'
                changed[actor][name] = filtered/f'lod{level}_p{i}_{channel}.png'
    results = {}
    for file,images in changed.items():
        patch(original/file,build/file,images)
        results[file] = proof(file,images)
    for file in changed:
        shutil.copyfile(build/file,P/'export'/file)
        assert (P/'export'/file).read_bytes()==(build/file).read_bytes()
    (R/'s4b').mkdir(exist_ok=True)
    (R/'s4b/identity.json').write_text(json.dumps(results,indent=2)+'\n')
    print(results,flush=True)

if __name__ == '__main__':
    {'prepare':prepare, 'publish':publish}[sys.argv[1]]()
