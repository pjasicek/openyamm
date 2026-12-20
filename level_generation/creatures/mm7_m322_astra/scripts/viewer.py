"""Use the existing Astra viewer. Bake a preview of each ramp and attach the matching read-only staff level."""
from study import *
import io,copy,hashlib
from functools import lru_cache
sys.path[:0]=[str(C/d) for d in ('claude_shared','mm7_m274_texpass_claude/scripts')]
from region_variants import read_glb,write_glb,_compact
from viewer_variants import image,bake

stage=next((s for s in (7,6,5) if f'--s{s}' in sys.argv),4)
revision=f'Astra S{stage}'
out=P/'review/viewer'
out.mkdir(exist_ok=True)
template=C/'mm6_cle_astra/review/viewer'
for f in ('index.html','review.js'):
    s=(template/f).read_text()
    for old,new in [('MM6 Cleric','MM7 Elf'),('MM6','MM7'),('Cleric of Baa','Elf with walking staff'),
                    ('Stage 5 arm review',f'Stage {stage}'),('Mail hem','Trouser lacing'),('mm6-cle','mm7-m322'),
                    ('mm6:cle','mm7:m322'),('mm6_cle','mm7_m322'),('cle_astra','m322_astra'),
                    ("getObjectByName('Staff')","getObjectByName('Sword')"),
                    ('joint.add(weapon.scene);',"weapon.scene.getObjectByName('Sword').name='WalkingStick'; joint.add(weapon.scene);"),
                    ('0.54,1.08,0.18,0.52','0.28,1.05,0.21,0.49'),('0,1.45,0.01,0.75','0,1.595,0.04,0.69'),
                    ('0.1,0.81,0,3.15','0.03,0.87,0,3.35'),('during the sweep','during Walking')]:
        s=s.replace(old,new)
    (out/f).write_text(s)
feedback=out/'feedback/user_feedback.json'
feedback.parent.mkdir(exist_ok=True)
if not feedback.exists():feedback.write_text(json.dumps(dict(findings=[])))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
file=P/'export/mm7_m322_astra.glb'
staff,wood=read_glb(R/'assets_source/worlds/mm7/models/mm7_m322_staff.glb')
doc,binary=read_glb(file)
gate=json.loads((P/f'review/s{stage}/gate.json').read_text())
assert gate['sha256']==sha(file)
ext='KHR_materials_variants'
names=[v['name'] for v in doc.pop('extensions')[ext]['variants']]
assert doc.pop('extensionsUsed')==[ext]
models=[]
@lru_cache(None)
def baked(j):
    mat=doc['materials'][j]
    props=mat['extras']
    base=image(doc,binary,mat['pbrMetallicRoughness']['baseColorTexture']['index'])
    mask=image(doc,binary,props['openyamm_region_mask']['index'])
    canvas=Image.fromarray(bake(base.convert('RGB'),mask,props['openyamm_region_ramps']))
    buf=io.BytesIO()
    canvas.save(buf,'PNG',compress_level=1)
    return buf.getvalue()

def extract(scene,index):
    scene=copy.deepcopy(scene)
    scene['meshes']=[scene['meshes'][index]]
    scene['meshes'][0].pop('extras',None)
    return scene
for level in range(4):
    stick=out/f'staff_lod{level}.glb'
    write_glb(stick,*_compact(extract(staff,level),wood))
    for i,name in enumerate(names+['shadow']):
        shadow=i==9
        scene=extract(doc,level+4*shadow)
        data=bytearray(binary)
        for pr in scene['meshes'][0]['primitives']:
            mappings=pr.pop('extensions')[ext]['mappings']
            if shadow:
                pr['material']=0
                scene['materials'][0]=dict(name='Caster',pbrMetallicRoughness=dict(
                    baseColorFactor=[.17,.18,.20,1],metallicFactor=0,roughnessFactor=1))
                continue
            j=mappings[i]['material']
            pr['material']=j
            mat=scene['materials'][j]
            mat.pop('extras')
            base=mat['pbrMetallicRoughness']['baseColorTexture']['index']
            img=scene['images'][scene['textures'][base]['source']]
            png=baked(j)
            data+=bytes(-len(data)%4)
            img['bufferView']=len(scene['bufferViews'])
            scene['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(png)))
            data.extend(png)
        scene,buf=_compact(scene,data)
        assert len(scene['materials'])==(1 if shadow else 2) and len(scene['images'])==(0 if shadow else 6)
        if shadow:del scene['textures'],scene['images']
        path=out/f'{name}_lod{level}.glb'
        write_glb(path,scene,buf)
        h=sha(path)
        label='Shadow' if shadow else f'{name[-2:].upper()} · {323+i}'
        models.append(dict(id=path.stem,label=f'{label} · LOD {level}',palette=str(323+i%9),
            staff=stick.name+'?v='+sha(stick)[:12],url=path.name+'?v='+h[:12],sha256=h,revision=revision))
    print('Viewer files',level,flush=True)
clips={k:dict(label=k,duration=r['seconds'],mode='loop' if k in ('Standing','Walking','Jog','Dead') else 'once',
              provenance='MM9 FHP · '+r['source'],anchors=[]) for k,r in gate['clips'].items()}
clips['Standing']['anchors']=[dict(label='Native stance',time=0,phase='MM7',
    source_images=['../../../mm7_m322_claude/references_native/standing_{palette}.png']+
                  [f'../../../mm7_m322/native/m322sa{i}.png' for i in range(1,5)])]
assert len(models)==40 and len(clips)==7
manifest=dict(revision=revision,default_model=models[0]['id'],default_clip='Standing',models=models,clips=clips,
              issues=[],feedback='feedback/user_feedback.json',model=models[0]['url'],model_sha256=models[0]['sha256'])
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
