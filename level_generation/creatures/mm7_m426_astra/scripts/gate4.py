"""Audit the readback and prepare (only) the three proposed binding rows."""
from sheets4 import *
from floor_audit import audit, standing_sprite_scales
import copy,yaml,hashlib
def records(file):
    model=Glb(file)
    d=model.json
    def node(i):return d['nodes'][i]['name']
    parents={j:node(i) for i,a in enumerate(d['nodes']) for j in a.get('children',[])}
    def record(i,a):
        return {**{k:v for k,v in a.items() if k not in ['children']},'parent':parents.get(i)}
    nodes={node(i):record(i,a) for i,a in enumerate(d['nodes'])}
    assert len(nodes)==len(d['nodes'])
    clips={}
    for c in d.get('animations',[]):
        times= [model.accessor(s['input']).max() for s in c['samplers']]
        clips[c['name']]=dict(duration=round(float(max(times)),6),channels=len(c['channels']),
            targets=[node(ch['target']['node'])+'.'+ch['target']['path'] for ch in c['channels']])
    def describe(m):
        return dict(name=m['name'],triangles=sum(d['accessors'][p['indices']]['count']//3 for p in m['primitives']),
            formats=[list(p['attributes']) for p in m['primitives']],extras=m.get('extras',{}),
            mappings=[p.get('extensions',{}).get(ext) for p in m['primitives']])
    return dict(bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
        nodes=nodes,joints=[[node(i) for i in skin['joints']] for skin in d.get('skins',[])],
        clips=clips,variants=d['extensions'][ext]['variants'],materials=d['materials'],
        meshes=[describe(mesh) for mesh in d['meshes']],
        textures=[dict(name=i.get('name'),size=read(model,dict(index=k)).shape[:2]) for k,i in enumerate(d['images'])])
def compare_files():
    report={}
    for key,path,suffix in [('actor',actor,''),('wand',prop,'_wand')]:
        old=records(work/f'before_install/mm7_m426{suffix}.glb')
        new=records(path)
        assert old['variants']==new['variants'] and old['clips'].keys()==new['clips'].keys()
        assert [x['name'] for x in new['variants']]==['m426_a','m426_b','m426_c']
        for m in new['materials']:assert m['pbrMetallicRoughness']['metallicFactor']==0
        for mesh in new['meshes']:
            for mapping in mesh['mappings']:
                assert sorted(i for k in mapping['mappings'] for i in k['variants'])==[0,1,2]
        before,after=old['nodes'],new['nodes']
        removed=sorted(before.keys()-after.keys())
        added=sorted(after.keys()-before.keys())
        changed=sorted(i for i in before.keys()&after.keys() if before[i]!=after[i])
        print(key,'removed',removed,'added',added,'changed',len(changed),flush=True)
        for k in ['Staff','Socket_Staff_Head','Socket_Palm_L','Socket_Palm_R','M426']:
            if k in before: print(k,before[k]['parent'],after[k]['parent'])
        report[key]=dict(before=old,after=new,removed=removed,added=added,changed=changed)
    (r4/'comparison.json').write_text(json.dumps(report,indent=2))
    sockets=report['actor']['after']['nodes']
    assert sockets['Staff']['parent']=='B_L_Hand' and sockets['Socket_Staff_Head']['parent']=='Staff'
    assert sockets['M426']['mesh']==0 and 'mesh' not in sockets['Staff']
    assert set(model.clips)==set(main)
    old=Model(Glb(work/'before_install/mm7_m426.glb'))
    heights={}
    for key,m in [('old',old),('new',model)]:
        poses=[m.highest('Standing',t)*109 for t in m.clip_times('Standing')]
        heights[key]=[min(poses),poses[0],max(poses)]
    print(heights,flush=True)
    assert max(abs(np.array(heights['new'])/heights['old']-1))<.03
    errors={}
    for clip in main:
        q=read_clip(clip)
        positions=[]
        for j in range(len(q['p'])):
            tr=model.world(model.sample(clip,j/60))
            positions.append(tr[:,:3,3]@C*1000)
        err=float(abs(np.array(positions)-q['p']*scale4).max())
        assert err<.01
        errors[clip]=err
    (r4/'joints.json').write_text(json.dumps(dict(heights=heights,max_delta_mm=errors),indent=2))
def rows():
    raw=P.parents[2]/'assets_dev/worlds/mm7/models/actors.yml'
    actors=[a for a in yaml.safe_load(raw.read_text())['actors'] if a['descriptor'] in ['Warlock '+k for k in 'ABC']]
    assert actors==yaml.safe_load((P/'review/ACTORS_ROWS.yml').read_text())
    scales=standing_sprite_scales('mm7')
    assert all(scales[a['descriptor']]==1 and a['scale']==109 for a in actors)
    for a in actors:a['model']=str(actor)
    results=audit('mm7',None,2.5,.01,actors)
    (r4/'floor.json').write_text(json.dumps(results,indent=2))
    assert len(results)==3 and not any(a['problems'] for a in results)
if __name__=='__main__':
    compare_files()
    rows()
