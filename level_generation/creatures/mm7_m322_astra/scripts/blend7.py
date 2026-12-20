"""Patch the editable S6 rig in place in memory and verify the saved rig and local contacts."""
from pathlib import Path
import bpy,json,sys,numpy as np
from mathutils.bvhtree import BVHTree

P=Path(__file__).resolve().parents[1]
W=P/'work'
a=P/'review/s7'
data=np.load(W/'motion.npz')
edit=np.load(W/'jaw7.npz')
motion=np.load(W/'sampled.npz')
gate=json.loads((a/'gate.json').read_text())
bpy.context.preferences.filepaths.save_version=0
def load(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    ob,=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(ob.parent.data.bones)==58 and set(bpy.data.actions.keys())==set(gate['clips'])
    assert np.array_equal([f.vertices[:] for f in ob.data.polygons],data['tri'])
    return ob
ob=load(W/'original_s6/work/m322_astra.blend')
mesh=ob.data
before=np.array([n.vector[:] for n in mesh.corner_normals])
base_error=abs(before-np.load(W/'corner.npy').reshape(-1,3)).max()
assert np.max(abs(np.array([v.co[:] for v in mesh.vertices])-data['v']))<1e-6
mesh.vertices.foreach_set('co',edit['v'].astype('f').ravel())
mesh.update()
mesh.normals_split_custom_set(edit['n'].reshape(-1,3))
for im in bpy.data.images:
    if im.packed_file:
        path=P/'textures'/Path(im.filepath).name
        im.filepath='//../textures/'+path.name
        buf=path.read_bytes()
        if im.packed_file.data!=buf:im.pack(data=buf,data_len=len(buf))
dest=W/'m322_astra.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False)
ob=load(dest)
assert len([i for i in bpy.data.images if i.packed_file])==8
for im in bpy.data.images:
    if im.packed_file:assert im.packed_file.data==(P/'textures'/Path(im.filepath).name).read_bytes(),im.name
uv=np.array([p.uv[:] for p in ob.data.uv_layers.active.data]).reshape(-1,3,2)
for part in ('head','body'):
    tex=np.load(W/f'{part}_uv.npz')
    assert np.array_equal(uv[tex['which']],tex['uv'])

affected=np.any(edit['v']!=data['v'],axis=1)[data['tri']].any(1)
diff=abs(np.array([n.vector[:] for n in ob.data.corner_normals])-edit['n'].reshape(-1,3))
err=diff.max()
local_error=diff.reshape(-1,3,3)[affected].max()
print('Normal error before, after, local',base_error,err,local_error,flush=True)
assert err<=base_error+.0002 and local_error<.001
arm=ob.parent
delta=edit['v']-data['v']
errors={}
# All S6 clip samples were contact free. Recheck the edited patch against the whole body and staff.
faces=np.load(W/'tris.npz')['tri']
local=faces[:len(affected)][affected].tolist()
full=faces.tolist()
for act in bpy.data.actions:
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    expected=np.load(W/(act.name+'_combined.npy'),mmap_mode='r')
    xyz=np.empty(delta.shape,'f')
    worst=0
    for i,r in enumerate(motion[act.name+'R']):
        bpy.context.scene.frame_set(i//2,subframe=.5*(i%2))
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',xyz.ravel())
        diff=xyz-delta@r[5].T-expected[i,:len(delta)]*.001
        worst=max(worst,float(np.max(abs(diff))*1000))
        v=np.vstack((xyz,expected[i,len(delta):]*.001)).tolist()
        patch=BVHTree.FromPolygons(v,local,all_triangles=True)
        all_faces=BVHTree.FromPolygons(v,full,all_triangles=True)
        for j,k in patch.overlap(all_faces):
            assert not set(local[j]).isdisjoint(full[k]),(act.name,i,j,k)
    assert worst<.05,(act.name,worst)
    errors[act.name]=worst

poses=np.load(W/'turns7.npz')
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb
export=Glb(P/'export/mm7_m322_astra.glb')
contacts={}
for l in range(4):
    q=poses[f'poses{l}']
    tri=poses[f'faces{l}']
    welded=poses[f'weld{l}'][tri]
    affected=(q[0,0]!=q[0,1]).any(1)[tri].any(1)
    def hits(points):
        b=BVHTree.FromPolygons((points*.001).tolist(),tri.tolist(),all_triangles=True)
        return {(i,j) for i,j in b.overlap(b) if i<j and (affected[i] or affected[j])
                and set(welded[i]).isdisjoint(welded[j])}
    for k,(old,new) in enumerate(q):
        extra=hits(new)-hits(old)
        assert not extra,(l,k,extra)
    contacts[l]=len(q)
    if l:
        # The coarse hair spans more of the neck. Check the actual reduced weights on every clip too.
        parts=export.json['meshes'][l]['primitives']
        def attr(key):return np.vstack([export.accessor(p['attributes'][key]) for p in parts])
        j=attr('JOINTS_0').astype(int)
        wt=attr('WEIGHTS_0')[:,:,None]
        base=q[0,1,:,None]-data['h'][j]*1000
        change=q[0,1]-q[0,0]
        for name in gate['clips']:
            for k,(rot,x) in enumerate(zip(motion[name+'R'],motion[name+'X'],strict=True)):
                points=(wt*(np.einsum('nkij,nkj->nki',rot[j],base)+x[j])).sum(1)
                found=hits(points)
                if found:
                    assert not found-hits(points-change@rot[5].T),(l,name,k,found)
    print('No added contacts',l,len(q),flush=True)
(a/'blend.json').write_text(json.dumps(dict(samples=sum(c['samples'] for c in gate['clips'].values()),
    peak_axis_error_mm=errors,max_normal_error=float(err),patch_normal_error=float(local_error),
    new_contacts=0,contact_poses=contacts),indent=2)+'\n')
