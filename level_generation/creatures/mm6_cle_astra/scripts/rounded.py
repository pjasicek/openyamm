"""Preserve the Stage 2b actions and joint weights. Recheck the edited bind and every contact pose."""
from pathlib import Path
from mathutils import Vector
import bpy, hashlib, json,sys
import numpy as np
P=Path(__file__).resolve().parents[1]
w=P/'work'
sys.dont_write_bytecode=True
sys.path.insert(0,str(P/'scripts'))
from check import topology,parts,V,BVHTree
out=P/'review/s4'
source=w/'uv.blend'
bpy.ops.wm.open_mainfile(filepath=str(source))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['Cleric']
me=ob.data
arm=ob.parent
sc=bpy.context.scene
surf=np.load(w/'surface.npz')
t=np.array([i.vertices[:] for i in me.loop_triangles])
tag=surf['tags']
assert np.array_equal(t,np.load(w/'bind_tri.npy')) and np.array_equal(tag,surf['tags'])
loops=np.array([i.loops[:] for i in me.loop_triangles])
n=np.array([i.vector[:] for i in me.corner_normals])[loops]
changes=np.load(w/'palm_delta.npy')
moved=np.flatnonzero(np.linalg.norm(changes,axis=1)>1.e-9)
W=np.zeros((len(me.vertices),len(ob.vertex_groups)))
for i in me.vertices:
    for m in i.groups: W[i.index,m.group]=m.weight
motion=np.load(w/'motion.npz')
assert np.array_equal(W,motion['weights'].astype('f'))
for i in moved:
    me.vertices[i].co+=Vector(changes[i])
me.update()
v=np.array([i.co[:] for i in me.vertices])
hand=np.isin(tag,['Hand','Nail'])
n[hand]=np.array([i.normal[:] for i in me.vertices])[t[hand]]
me.normals_split_custom_set(n.reshape(-1,3).tolist())
me.update()
n=np.array([i.vector[:] for i in me.corner_normals])[loops]
sec=json.loads((w/'sections.json').read_text())
head=np.isin(t,list(range(sec['head']))+sum(sec['neck'][:2],[])).all(1)
assert set(np.intersect1d(t[head],t[~head]))==set(sec['neck'][1])
assert len(v)==6012 and len(t)==12000 and np.allclose(W.sum(1),1) and me.uv_layers
print(len(t),head.sum(),np.unique(tag[head]),np.unique(tag[~head]))
parts[:]=tag.tolist()
V[:]=[i.co*1000 for i in me.vertices]
stats=topology(me)
assert min(stats['component_volumes_m3'])>0
assert not any(stats[k] for k in ('inside_faces','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                   'loose','inconsistent','zero_area','self_intersections'))
if 'clay' not in sys.argv:np.savez(w/'bound4.npz',v=v,tri=t,tag=tag,W=W,normals=n,head=head,loops=loops,sharp=[e.key for e in me.edges if e.use_edge_sharp])
if 'clay' not in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=str(w/'rounded.blend'))
if 'pose' in sys.argv:
    faces=np.vstack([t,len(v)+np.load(w/'staff.npz')['tri']]).tolist()
    sets=list(map(set,faces))
    def contacts(q):
        b=BVHTree.FromPolygons((q*.001).tolist(),faces,all_triangles=True)
        return sum(1 for i,j in b.overlap(b) if i<j and sets[i].isdisjoint(sets[j]))
    stats['contacts']={}
    raw=np.empty(v.size,'f')
    for act in bpy.data.actions:
        arm.animation_data.action=act
        arm.animation_data.action_slot=act.slots[0]
        old=np.load(w/('s3_'+act.name+'.npy'))
        q=np.load(w/(act.name+'_combined.npy'))
        for f,expected in enumerate(old):
            sc.frame_set(f//2,subframe=.5*(f%2))
            mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            mesh.vertices.foreach_get('co',raw)
            q[f,:len(v)]=raw.reshape(-1,3)*1000
            assert np.max(abs(q[f,:len(v)]-expected)[np.linalg.norm(changes,axis=1)==0])<.003
            assert contacts(q[f])==0,(act.name,f)
        np.save(w/('s4_'+act.name+'.npy'),q[:,:len(v)])
        stats['contacts'][act.name]=len(q)
        print(act.name,len(q),flush=True)
    # Recover the exact rigid transform from unaffected head points at each Stage 2b look sample.
    look=np.load(w/'Look_combined.npy')
    # Head look changes only the head and neck. Standing hands use the same local transform.
    for i,q in enumerate(look):
        for side in ['Left','Right']:
            subset=moved[(moved<5250)==(side=='Left')]
            R=motion['StandingR'][i//9*15,list(motion['names']).index(side+'Hand')]
            q[subset]+=changes[subset]@R.T*1000
    changes=(np.load(w/'turn.npy')-surf['v'])*1.578/1750
    moved=np.flatnonzero(np.linalg.norm(changes,axis=1)>1.e-9)
    fixed=np.flatnonzero((W[:,5]==1)&(np.linalg.norm(changes,axis=1)==0))
    rest=motion['v'][fixed]*1000
    for q in look:
        R=np.linalg.lstsq(rest-rest.mean(0),q[fixed]-q[fixed].mean(0),rcond=None)[0]
        assert np.allclose(R.T@R,np.eye(3),atol=.00001)
        q[moved]+=changes[moved]@R*1000
        assert contacts(q)==0
    stats['look']=len(look)
    assert sum(stats['contacts'].values())==727 and stats['look']==144
    (out/'bind.json').write_text(json.dumps(stats,indent=2))
