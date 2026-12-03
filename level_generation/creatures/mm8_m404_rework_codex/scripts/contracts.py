"""Re-read both authoritative sources, four backups, both private roots, game bindings, textures and action keys."""
from common import *
import yaml,hashlib,struct
from collections import Counter
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
dest=ROOT/'review/contracts.json';rel=Path('worlds/mm8/models');rec={}
for line in (BEFORE/'hashes.txt').read_text().splitlines():
    h,s=line.split();f=REPO/s;backup=BEFORE/('runtime' if s.startswith('assets_dev') else '')/f.name
    assert sha(f)==sha(backup)==h;rec[str(f.relative_to(REPO))]=dict(backup=str(backup.relative_to(ROOT)),sha256=h)
entries=yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
consumers=[]
for path in sorted((REPO/'assets_dev/worlds').glob('*/models/actors.yml')):
    if not any(n in path.read_text() for n in ('mm8_m404.glb','mm8_m404_sword.glb')):continue
    for a in yaml.safe_load(path.read_text())['actors']:
        if a['model']==str(rel/BODY.name) or any(att.get('model')==str(rel/SWORD.name) for att in a.get('attachments',[])):
            consumers.append((path.parents[1].name,a))
assert [a for w,a in consumers]==entries and set(w for w,a in consumers)=={'mm8'}
data={}
for side,bodyfile in [('before',BODY),('candidate',EXPORT)]:
    folder=ROOT/'work/stage'/side
    root=ROOT/'work/stage/roots-mounted'/side
    installed=yaml.safe_load((root/rel/'actors.yml').read_text())['actors']
    assert [a for a in installed if a['model']==str(rel/BODY.name)]==entries
    result={}
    for asset in (bodyfile,SWORD):
        f=folder/'source'/rel/asset.name; cooked=folder/'cooked'/rel/asset.name
        assert sha(f)==sha(asset);h=sha(cooked);assert sha(root/rel/asset.name)==h
        gc=Glb(cooked);gs=Glb(f)
        assert gc.json['asset']['extras']['openyamm_cooked']['source_sha256']==sha(f)
        skin=lambda g: [(g.json['nodes'][i]['name']) for s in g.json.get('skins',[]) for i in s['joints']]
        assert skin(gc)==skin(gs);assert gc.json['nodes']==gs.json['nodes']
        if 'animations' in gs.json:
            mc,ms=Model(gc),Model(gs);assert mc.clips==ms.clips
            assert np.array_equal(mc.inverse_binds,ms.inverse_binds)
            for ca,sa in zip(gc.json['animations'],gs.json['animations']):
                assert ca['channels']==sa['channels']
                for cs,ss in zip(ca['samplers'],sa['samplers']):
                    for key in ('input','output'):assert np.array_equal(gc.accessor(cs[key]),gs.accessor(ss[key]))
        geometry=[]
        for orig,delivery in zip(gs.json['meshes'],gc.json['meshes']):
            def signature(glb,mesh):
                bag=Counter();skinweights=set()
                for pr in mesh['primitives']:
                    at=pr['attributes'];xyz=glb.accessor(at['POSITION']).round(6).astype('float32');idx=glb.accessor(pr['indices']).astype(int).reshape(-1,3)
                    verts=[v.tobytes() for v in xyz];bag.update(tuple(sorted(verts[i] for i in tri)) for tri in idx)
                    if 'WEIGHTS_0' in at:
                        joints=glb.accessor(at['JOINTS_0']).astype('uint8');weights=glb.accessor(at['WEIGHTS_0']).astype('float32')
                        skinweights.update((v,j.tobytes(),w.tobytes()) for v,j,w in zip(verts,joints,weights))
                return bag,skinweights
            s_tri,s_skin=signature(gs,orig);c_tri,c_skin=signature(gc,delivery)
            assert not (s_tri-c_tri) and c_skin<=s_skin
            geometry.append(dict(source_triangles=s_tri.total(),runtime_triangles=c_tri.total(),back_copies=c_tri.total()-s_tri.total()))
        assert sum(r['back_copies'] for r in geometry)==gc.json['asset']['extras']['openyamm_cooked']['geometry']['back_copies']
        tex={}
        for im in gc.json['images']:
            u=im['uri'];cf=cooked.parent/u;assert cf.suffix=='.oytex' and sha(root/rel/u)==sha(cf)
            if side=='before' or asset==SWORD:assert sha(REPO/'assets_dev'/rel/u)==sha(cf)
            hdr=struct.unpack('<15Q',cf.read_bytes()[:120])
            assert hdr[0]==int.from_bytes(b'OYTEX001','little') and hdr[1]==3 and hdr[11]+120==cf.stat().st_size
            tex[u]=dict(sha256=sha(cf),bytes=cf.stat().st_size,gpu_block_bytes=hdr[9],dimensions=hdr[5:7],levels=hdr[7],codec=hdr[2])
        result[asset.name]=dict(source=sha(f),cook=h,textures=tex,geometry=geometry,bytes=sum(t['bytes'] for t in tex.values()),gpu_block_bytes=sum(t['gpu_block_bytes'] for t in tex.values()))
    data[side]=result
old,new=Model(Glb(BODY)),Model(Glb(EXPORT))
assert list(old.clips)==list(new.clips)
for k in old.clips:assert old.clip_times(k)[-1]==new.clip_times(k)[-1]
for r in entries:
    an=r['animation'];assert r['scale']==105.14913859129197 and an['look']=={'nodes':['B_Neck','B_Head'],'max_yaw_degrees':25,'max_pitch_degrees':15}
    assert [an[k] for k in ('stride_length','run_stride_length','sprint_stride_length')]==[1.45,2.6519,4.4893]
    assert an['events']['attack_melee']['impact']==an['events']['attack_ranged']['impact']==.718
    assert an['sockets'][an['events']['attack_ranged']['release']]=='B_R_Hand'
assert data['before'][SWORD.name]==data['candidate'][SWORD.name]
orig=json.loads((ROOT.parent/'mm8_m404/3d_claude/creature_3d_progress.json').read_text())['meshy']['jobs']
jobs={k:{'task_id':v.get('task_id'),'credits':v.get('consumed_credits')} for k,v in orig.items() if v.get('task_id')}
table=[l.split('\t') for l in (REPO/'assets_dev/engine/data_tables/monster_data.txt').read_text(errors='replace').splitlines()]
monsters=[r for r in table if r[0] in ('4','5','6')]
assert [r[1] for r in monsters]==['Lizardman Soldier','Lizardman Sergeant','Lizardman Captain']
assert [r[2] for r in monsters]==[r['descriptor'] for r in entries]
assert all(r[19]=='0' and r[23]=='Arrow' and int(r[20])>0 for r in monsters)
save(dest,dict(backup_and_live=rec,stages=data,consumers=[(w,a['descriptor'],a['skin']) for w,a in consumers],bindings=entries,monsters=[dict(id=r[0],name=r[1],descriptor=r[2],secondary_projectile=r[23],secondary_chance=r[20]) for r in monsters],
               role_seconds={k:new.clip_times(k)[-1] for k in new.clips},historical_jobs=jobs,new_jobs=[],pilot_credits=0))
