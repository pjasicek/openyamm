"""Private PhysFS mount and fixed-camera game tour. Every override replaces its private directory entry."""
from common import *
import os,copy,yaml,subprocess,shutil,hashlib
from glb_pose import Glb
from build_actor_lods import write_glb
from merge_head_material import TEXTURE_SLOTS,slot
REL=Path('worlds/mm7/models')
STAGE=P/'work/runtime_root'
GAME=P/'review/game'
LIVE=ROOT/'assets_dev'
def private(path,data):
    temp=path.with_suffix(path.suffix+'.new')
    temp.write_bytes(data);temp.replace(path)

def preview(body,axe,tier,dest):
    """Debug-model commands cannot bind props or change skins. Assemble the same rigid socket and default variant."""
    a,b=Glb(axe),Glb(body);doc=b.json;sub=a.json
    shift={k:len(doc.get(k,[])) for k in ('bufferViews','accessors','materials','meshes','textures','images','samplers')}
    b.bin+=b'\0'*(-len(b.bin)%4)
    for v in sub['bufferViews']:v['byteOffset']=v.get('byteOffset',0)+len(b.bin)
    b.bin+=a.bin
    for v in sub['accessors']:v['bufferView']+=shift['bufferViews']
    for v in sub['textures']:
        v['source']+=shift['images']
        if 'sampler' in v:v['sampler']+=shift['samplers']
    for mat in sub['materials']:
        for keys in TEXTURE_SLOTS:
            ref=slot(mat,keys)
            if ref:ref['index']+=shift['textures']
    for mesh in sub['meshes']:
        for key in ('openyamm_lods','openyamm_shadow_lods'):
            if key in mesh.get('extras',{}):mesh['extras'][key]=[i+shift['meshes'] for i in mesh['extras'][key]]
        for pr in mesh['primitives']:
            pr['indices']+=shift['accessors'];pr['attributes']={k:i+shift['accessors'] for k,i in pr['attributes'].items()}
            pr['material']+=shift['materials']
            for m in pr.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):m['material']+=shift['materials']
    for k in shift:doc.setdefault(k,[]).extend(sub.get(k,[]))
    for mesh in doc['meshes']:
        for pr in mesh['primitives']:
            for m in pr.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):
                if tier in m['variants']:pr['material']=m['material']
    socket=next(n for n in doc['nodes'] if n['name']=='Sword')
    node=copy.deepcopy(sub['nodes'][0]);assert node['mesh']==0 and 'children' not in node
    node.update(name='ReviewAxe',mesh=shift['meshes']);socket.setdefault('children',[]).append(len(doc['nodes']));doc['nodes'].append(node)
    assert all((STAGE/REL/i['uri']).is_file() for i in doc['images'])
    write_glb(dest,doc,b.bin)

def stage():
    GAME.mkdir(exist_ok=True)
    if not STAGE.exists():
        tmp=STAGE.with_name('runtime_root_preparing')
        subprocess.run(['cp','-al',str(LIVE)+'/.',str(tmp)],check=True);tmp.rename(STAGE)
    src=P/'work/cook_input';dst=P/'work/cook_output';(src/REL).mkdir(parents=True,exist_ok=True)
    shutil.copyfile(OUT,src/REL/OUT.name)
    subprocess.run([sys.executable,str(ROOT/'tools/cook_models.py'),'--source',str(src),'--output',str(dst),
                    '--profile','desktop','--only',str(REL/OUT.name)],check=True)
    folder=STAGE/REL;cooked=dst/REL
    for f in [cooked/OUT.name,*(cooked/'textures').glob('*.oytex')]:
        private(folder/f.relative_to(cooked),f.read_bytes())
    # Replace even the baseline axe entry with the verified cooked snapshot.
    private(folder/AXE.name,(OLD.parent/'runtime'/AXE.name).read_bytes())
    rows=yaml.safe_load((P/'integration/mm7_actors.yml').read_text())
    baseline=yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text())
    actors=yaml.safe_load((LIVE/REL/'actors.yml').read_text())
    assert [r for r in actors['actors'] if r.get('model')==str(REL/OUT.name)]==baseline
    updated={r['descriptor']:r for r in rows};actors['actors']=[updated.get(r['descriptor'],r) for r in actors['actors']]
    private(folder/'actors.yml',yaml.safe_dump(actors,sort_keys=False).encode())
    for side,body in [('before',OLD.parent/'runtime'/OUT.name),('after',cooked/OUT.name)]:
        for i in range(3):preview(body,folder/AXE.name,i,folder/f'm190_review_{side}_{i}.glb')
    for lod in range(4):
        for kind in ('visible','proxy'):
            derived=Glb(folder/'m190_review_after_0.glb')
            for n in derived.json['nodes']:
                if 'mesh' not in n:continue
                base=n['mesh'];mesh=derived.json['meshes'][base];chain=mesh.get('extras',{})
                if kind=='proxy' and 'openyamm_shadow_lods' in chain:
                    n['mesh']=chain['openyamm_shadow_lods'][lod]
                else:n['mesh']=([base]+chain['openyamm_lods'])[lod]
                mesh.pop('extras',None)
            write_glb(folder/f'm190_review_{kind}_{lod}.glb',derived.json,derived.bin)
    save(MET/'cook.json',doc_contract(OLD,OLD.parent/'runtime'/OUT.name)|{'candidate':doc_contract(OUT,cooked/OUT.name),
        'axe':doc_contract(AXE,folder/AXE.name),'stage':str(STAGE)})
    arena=dict(name='mm7_m190_pilot',world='mm7',map='7d05.blv',party=dict(position=[3840,3900,1],yaw_degrees=90,invulnerable=True),
               monsters=[dict(monster_id=229+i,position=[x,4240,1],yaw_degrees=270,hostile=False,
                         overrides=dict(hold_post='true',post_leash_radius='0')) for i,x in enumerate((2540,3840,5140))])
    (GAME/'arena.yml').write_text(yaml.safe_dump(arena,sort_keys=False))
    tour=[dict(name='live_'+s,position=[x,3900,1],pitch=-.18,yaw=1.5708) for s,x in zip('ABC',(2540,3840,5140))]
    # Keep both the camera and the model transform identical between the individual exposures.
    def exposure(name,file,scale,clip,time):
        cmds=['model stop all',f'model spawn {REL}/{file} 3066 4240 1 {scale} 3.141593',
              f'model play 0 {clip}','model pause 0',f'model scrub 0 {time:.5f}']
        return dict(name=name,position=[3140,3996,1],pitch=-.39,yaw=1.5708,commands=cmds)
    scales=effective_scales(rows)
    for i,letter in enumerate('ABC'):
        for role,frac in [('Standing',0),('Walk2',.26),('Attack',.56),('Hit',.46)]:
            for side,source in [('before',OLD),('after',OUT)]:
                duration=max(Model(Glb(source)).clip_times(role))
                tour.append(exposure(f'{letter}_{role}_{side}',f'm190_review_{side}_{i}.glb',scales[i],role,frac*duration))
    for lod in range(4):
        for kind in ('visible','proxy'):
            tour.append(exposure(f'LOD{lod}_{kind}',f'm190_review_{kind}_{lod}.glb',scales[0],'Standing',0.))
    (GAME/'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(GAME/'frames'),settle_seconds=.45,exit=True,shots=tour),sort_keys=False))
def doc_contract(src,cooked):
    a=Glb(src).json;b=Glb(cooked).json;receipt=b['asset']['extras']['openyamm_cooked']
    sha=hashlib.sha256(src.read_bytes()).hexdigest();assert receipt['source_sha256']==sha
    for k in ['nodes','extensions']:
        assert a.get(k)==b.get(k),k
    original,runtime=Glb(src),Glb(cooked)
    for x,y in zip(a.get('skins',[]),b.get('skins',[]),strict=True):
        assert x['joints']==y['joints'] and np.array_equal(original.accessor(x['inverseBindMatrices']),runtime.accessor(y['inverseBindMatrices']))
    for x,y in zip(a.get('animations',[]),b.get('animations',[]),strict=True):
        assert x['channels']==y['channels']
        for aa,bb in zip(x['samplers'],y['samplers'],strict=True):
            for key in ('input','output'):
                assert np.array_equal(original.accessor(aa[key]),runtime.accessor(bb[key])),(x['name'],key)
            assert aa.get('interpolation','LINEAR')==bb.get('interpolation','LINEAR')
    assert [m['name'] for m in a['meshes']]==[m['name'] for m in b['meshes']]
    assert [c['name'] for c in a.get('animations',[])]==[c['name'] for c in b.get('animations',[])]
    return dict(source_sha256=sha,cooked_sha256=hashlib.sha256(cooked.read_bytes()).hexdigest(),geometry=receipt['geometry'],
                external_images=len(b['images']),node_names_match=True,clip_names_match=True)
if __name__=='__main__':stage()
