"""One baked preview for each runtime combination. Three.js does not select house LODs or apply ramps."""
from pathlib import Path
import copy,hashlib,io,json,sys
from PIL import Image
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/x) for x in ('claude_shared','lod_repair_claude/scripts','mm7_m274_texpass_claude/scripts')]
from region_variants import read_glb,write_glb,_compact
from splice_lods import compact
from viewer_variants import image,bake

out=P/'review/viewer'
ext='KHR_materials_variants'
body=read_glb(P/'export/mm6_sor1_astra.glb')
staff=read_glb(P/'export/mm6_sor1_staff_astra.glb')
def piece(source,lod,i,stem,shadow=False):
    doc,buf=source
    scene=copy.deepcopy(doc)
    scene.pop('extensions')
    scene.pop('extensionsUsed')
    scene['meshes']=[scene['meshes'][lod]]
    scene['meshes'][0].pop('extras',None)
    data=bytearray(buf)
    for p in scene['meshes'][0]['primitives']:
        mappings=p.pop('extensions')[ext]['mappings']
        if shadow:
            p['material']=0
            scene['materials'][0]=dict(name='Caster',pbrMetallicRoughness=dict(
                baseColorFactor=[.17,.18,.20,1],metallicFactor=0,roughnessFactor=1))
            continue
        p['material']=next(m['material'] for m in mappings if i in m['variants'])
        mat=scene['materials'][p['material']]
        extras=mat.pop('extras')
        base=mat['pbrMetallicRoughness']['baseColorTexture']['index']
        mask=image(scene,buf,extras['openyamm_region_mask']['index'])
        color=bake(image(scene,buf,base).convert('RGB'),mask,extras['openyamm_region_ramps'])
        blob=io.BytesIO()
        Image.fromarray(color).save(blob,'PNG',compress_level=2)
        source_image=scene['images'][scene['textures'][base]['source']]
        source_image['bufferView']=len(scene['bufferViews'])
        data+=bytes(-len(data)%4)
        scene['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=blob.tell()))
        data.extend(blob.getvalue())
    scene,packed=_compact(scene,data)
    if shadow:del scene['images'],scene['textures']
    file=out/(stem+'.glb')
    write_glb(file,scene,bytes(compact(scene,packed)))
    sha=hashlib.sha256(file.read_bytes()).hexdigest()
    return file.name+'?v='+sha[:12],sha

models=[]
for level in range(4):
    for i,shade in enumerate(['Sorcerer','Magician','Warlock','Shadow']):
        caster=i==3
        k=0 if caster else i
        stem=('shadow' if caster else 'sor1_'+'abc'[i])+f'_lod{level}'
        url,sha=piece(body,level+4*caster,k,stem,caster)
        if not caster:prop=piece(staff,level,k,'staff_'+stem)[0]
        else:prop=models[-3]['staff']
        models.append(dict(id=stem,label=shade+f' · LOD {level}',url=url,staff=prop,sha256=sha,
                           revision='Astra S4',palette=str(819+k)))
    print('Preview',level,flush=True)
clips={}
for name,(source,frames) in json.loads((P/'work/s2/clips.json').read_text()).items():
    label=dict(Attack='Left palm at 0.750 s',Cast='Staff head at 0.850 s',Strike='Staff impact at 0.600 s',
               Fidget='Beard gesture',Dead='End of Death').get(name,'Lich King · '+source)
    mode='loop' if name in ('Standing','Walking','Jog','Dead','Fidget') else 'once'
    clips[name]=dict(label=name,duration=frames/30,mode=mode,provenance=label,anchors=[])
clips['Standing']['anchors']=[dict(label='Native stance',time=0,phase='MM6',
    source_images=['../../../mm6_sor1/native_variants/sor1sta'+str(i)+'_{palette}.png' for i in range(5)])]
assert len(models)==16 and len(clips)==10
manifest=dict(revision='Astra S4',default_model=models[0]['id'],default_clip='Standing',
    models=models,clips=clips,issues=[],feedback='feedback/user_feedback.json',model=models[0]['url'],
    model_sha256=models[0]['sha256'])
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
