"""Use the house viewer's ramp bake for every body and staff variant, retaining the carrier's animation."""
from pathlib import Path
import copy, hashlib, io, json, sys
from PIL import Image

P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parent / f) for f in ('claude_shared', 'mm7_m274_texpass_claude/scripts')]
from region_variants import read_glb, write_glb, _compact
from viewer_variants import image, bake


import os
sys.path.insert(0,str(P.parents[2]/'tools'))
from creature_workspace import project_guard
viewer=P/'review/viewer'
ext='KHR_materials_variants'
revision='Astra S4'
doc,binary=read_glb(P/'export/mm6_mep.glb')
staff,wood=read_glb(P.parents[2]/'assets_source/worlds/mm6/models/mm6_mep_staff.glb')
variants=doc['extensions'][ext]['variants']
assert variants==staff['extensions'][ext]['variants']
levels=doc['meshes'][0]['extras']
poles=[0]+staff['meshes'][0]['extras']['openyamm_lods']
models=[]
def build(source,binary,index,model_id,i,shadow=False):
    scene=copy.deepcopy(source)
    scene.pop('extensions')
    assert scene.pop('extensionsUsed')==[ext]
    scene['meshes']=[scene['meshes'][index]]
    scene['meshes'][0].pop('extras',None)
    data=bytearray(binary)
    primitives=scene['meshes'][0]['primitives']
    triangles=sum(scene['accessors'][p['indices']]['count']//3 for p in primitives)
    for prim in primitives:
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
        scene['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=buf.tell()))
        data.extend(buf.getvalue())
    out = viewer / (model_id + '.glb')
    scene, packed = _compact(scene, data)
    if shadow:
        del scene['images'],scene['textures']
    mats=sorted(m['name'] for m in scene['materials'])
    assert len(mats)==len(primitives)
    write_glb(out,scene,packed)
    h=hashlib.sha256(out.read_bytes()).hexdigest()
    return dict(url=out.name+'?v='+h[:12],triangles=triangles,materials=mats,sha256=h)

with project_guard(P,os.environ['CREATURE_3D_TOKEN']):
    viewer.mkdir(exist_ok=True)
    rods={}
    for level,idx in enumerate([0]+levels['openyamm_lods']):
        pole=poles[min(level,len(poles)-1)]
        for i,label in enumerate(['Follower','Mystic','Fanatic','Shadow mesh']):
            shadow=i==3
            j=0 if shadow else i
            name=variants[j]['name']
            if (pole,j) not in rods:
                rods[pole,j]=build(staff,wood,pole,f'{name}_staff_{pole}',j)
            prop=rods[pole,j]
            entry=('shadow' if shadow else name)+f'_lod{level}'
            mesh=levels['openyamm_shadow_lods'][level] if shadow else idx
            models.append(dict(id=entry,label=f'{label} · LOD {level}',palette='' if shadow else str(804+i),
                revision=revision,staff=prop['url'],staffTriangles=prop['triangles'],staffMaterials=prop['materials'],
                **build(doc,binary,mesh,entry,j,shadow)))
    assert len(models)==16 and len(rods)==9
    clips={}
    for anim in doc['animations']:
        k=anim['name']
        seconds=doc['accessors'][anim['samplers'][0]['input']]['max'][0]
        mode='loop' if k in ('Standing','Walking','Walk2','Jog','Sprint','Running','Dead') else 'once'
        source='Astra · MM6 · Baa'
        if k in ['Attack','Cast']:
            source+=f" · impact at {1.053 if k=='Attack' else 1.055:.3f} s"
        clips[k]=dict(label=k,duration=seconds,mode=mode,provenance=source,anchors=[])
    clips['Standing']['anchors']=[dict(label='Native stance',time=0,phase='MM6',
        source_images=['../../../mm6_mep/native_variants/mepsta'+str(i)+'_{palette}.png' for i in range(5)])]
    manifest=dict(revision=revision,default_model=models[0]['id'],default_clip='Standing',
                  models=models,clips=clips,issues=[],feedback='feedback/user_feedback.json',
                  model=models[0]['url'],model_sha256=models[0]['sha256'])
    (viewer/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    feedback=viewer/manifest['feedback']
    feedback.parent.mkdir(exist_ok=True)
    if not feedback.exists():feedback.write_text('{"findings":[]}\n')
