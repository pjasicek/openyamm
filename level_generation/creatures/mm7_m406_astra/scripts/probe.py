"""Reopen the body, try section bones and a socket, sample deformed geometry, then discard the scene."""
from pathlib import Path
import sys,json
import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from check import check_digits
W=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(W/'m406_astra.blend'))
ob=bpy.context.active_object
rest=np.load(W/'surface.npz')
s=json.loads((W/'sections.json').read_text())
blade=np.load(W/'sword.npz')
gates={}
gates['separated_tips']=check_digits(ob.data,[(path[0],path[-1]) for path in s['paths']])

mirror=dict(zip(*s['hands']))
plates=s['plates']+[[mirror[k] for k in row] for row in s['plates']]

armor=[]
for side in range(2):
    rows=s['legs'][side]
    for lo,hi in [(570,661),(676,722),(729,945)]:
        armor.append([i for d,row in rows.items() if lo<=int(d)<=hi for i in row])
    armor.append(s['feet'][side])
    armor.append(sum(s['arms'][side][11:-2],[]))

def transform(m):
    m=m.copy()
    m[:3,3]*=.001
    return Matrix(m)

def trial(name):
    plan=np.load(W/f'fit_{name}.npz')
    mats=plan['mat']
    group=plan['group']
    q=plan['v']
    # Pull the glove compressions and joint correctives back to the temporary rest pose.
    corrected=np.einsum('nji,nj->ni',mats[group,:3,:3],q-mats[group,:3,3])
    ob.data.vertices.foreach_set('co',np.float32(corrected*.001).ravel())
    rig=bpy.data.objects.new('Trial',bpy.data.armatures.new('Sections'))
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(name):
        b=rig.data.edit_bones.new(name)
        b.head=(0,0,0)
        b.tail=(0,.01,0)
        return b
    for i,m in enumerate(mats):
        b=bone(str(i))
        members=np.flatnonzero(group==i)
        if len(members):ob.vertex_groups.new(name=b.name).add(members.tolist(),1.,'REPLACE')
    armed=plan['hand'].size>0
    if armed:
        parent=bone('Bip01 R Hand')
        b=bone('Sword')
        b.parent=parent
        b.matrix=transform(blade['frame'])
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.modifiers.new('Fitting','ARMATURE').object=rig
    for i,m in enumerate(mats):rig.pose.bones[str(i)].matrix=transform(m)
    if armed:rig.pose.bones['Bip01 R Hand'].matrix=transform(plan['hand'])
    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=1000*np.array([p.co[:] for p in mesh.vertices])
    assert np.abs(v-q).max()<.01
    t=np.array([p.vertices[:] for p in mesh.loop_triangles])
    n=np.array([c.vector[:] for c in mesh.corner_normals])[[a.loops[:] for a in mesh.loop_triangles]]
    # Use the same diagonals for the contact gate that will go through the skin.
    ids=rest['tri']
    N=len(v)
    def bend(groups):
        return max(np.ptp(np.stack([np.linalg.norm(a[ix][:,None]-a[ix],axis=2)
                                     for a in [rest['v'],v]]),axis=0).max() for ix in groups)
    rigid=bend(plates)
    large=bend(armor)
    if armed:
        socket=np.array(rig.pose.bones['Sword'].matrix)
        socket[:3,3]*=1000
        assert np.allclose(socket,plan['hand']@blade['frame'],atol=.002)
        v=np.vstack((v,blade['v']@socket[:3,:3].T+socket[:3,3]))
        ids=np.vstack((ids,blade['tri']+N))
    tree=BVHTree.FromPolygons(v.tolist(),ids.tolist(),all_triangles=True)
    bad=[(a,b) for a,b in tree.overlap(tree) if a<b and a<len(t) and set(ids[a]).isdisjoint(ids[b])]
    current=np.vstack((t,blade['tri']+N)) if armed else t
    tree=BVHTree.FromPolygons(v.tolist(),current.tolist(),all_triangles=True)
    curved=[(a,b) for a,b in tree.overlap(tree) if a<b and a<len(t) and set(current[a]).isdisjoint(current[b])]
    gates[name]=dict(intersections=len(bad),evaluated_intersections=len(curved),plate_bend_mm=float(rigid),limb_plate_bend_mm=float(large),corrective_mm_max=float(
        np.linalg.norm(corrected-rest['v'],axis=1).max()))
    print(name,gates[name],bad[:4],curved[:4])
    np.savez(W/f'{name}.npz',v=v,tri=t,n=n)
    ob.modifiers.clear()
    ob.vertex_groups.clear()
    bpy.data.objects.remove(rig,do_unlink=True)
    bpy.context.view_layer.objects.active=ob
for name in ['closed','high','out','cut','stride','lookLup','lookRdown']:trial(name)
(W/'probes.json').write_text(json.dumps(gates,indent=2))
assert all(entry['intersections']==0 and not entry['evaluated_intersections'] and max(entry['plate_bend_mm'],entry['limb_plate_bend_mm'])<1 for k,entry in gates.items() if isinstance(entry,dict))
