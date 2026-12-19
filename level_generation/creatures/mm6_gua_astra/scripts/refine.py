"""Only the 38 studs and hanging folds change between the accepted rig and paint."""
from pathlib import Path
import sys,json,bpy,bmesh,numpy as np
from mathutils import Vector
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
import mesh,check,fairing
w=P/'work'
out=P/'review/s3'
out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(w/'stage2.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['Guard']
me=ob.data
arm=ob.parent
assert not me.uv_layers and len(arm.data.bones)==110 and not arm.animation_data.action
old=json.loads((w/'tailored/mesh.json').read_text())
marks=old['landmark_vertices']
source=np.load(w/'tailored/surface.npz')
v=source['v']
pins=[i for k,i in marks.items() if k.startswith(('stud','band','nose_pin'))]
assert len(pins)==38
bm=bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
rivet=me.materials.find('Rivet')
verts=list(bm.verts)
for i in pins:
    a=verts[i]
    link={}
    for f in list(a.link_faces):
        assert f.material_index==rivet
        x=list(f.verts)
        j=x.index(a)
        link[x[j-2]]=x[j-1]
        bm.faces.remove(f)
    for e in list(a.link_edges): bm.edges.remove(e)
    rim=[next(iter(link))]
    while len(rim)<7:rim.append(link[rim[-1]])
    assert link[rim[-1]]==rim[0]
    c=sum((h.co for h in rim),Vector())/7
    n=(a.co-c).normalized()
    a.co=c+n*.00262
    # Five shoulders on the cap. The seven-sided flange retains the original band cuts.
    def face(*verts):
        f=bm.faces.new(verts)
        f.material_index=rivet
        f.smooth=True
    crown=[]
    for j in [0,1,3,4,6]:
        crown.append(bm.verts.new(c+(rim[j].co-c)*.67+n*.00197))
    for j,(lo,hi) in enumerate(zip([0,1,3,4,6],[1,3,4,6,7])):
        x,y=crown[j],crown[(j+1)%5]
        face(a,x,y)
        if hi-lo>1:face(x,rim[lo],rim[lo+1])
        face(x,rim[hi-1],rim[hi%7],y)
# Relax the station centres on both sides, preserving the overlap in cross section.
trim=np.unique(source['tri'][source['tags']=='Coif trim'])
changed=set(pins)
for side in [-1,1]:
    indices=trim[(v[trim,0]*side>0)&(v[trim,2]>1549)]
    rows=[indices[abs(v[indices,2]-v[i,2])<.01] for i in [1176,1197,1218,1239,1260,1281,1302]]
    assert list(map(len,rows))==[5]*7
    centres=v[rows].mean(1)
    target=centres.copy()
    for _ in range(5):
        for j in range(1,6):
            t=(centres[j,2]-centres[j-1,2])/(centres[j+1,2]-centres[j-1,2])
            mid=target[j-1]*(1-t)+target[j+1]*t
            target[j]=.07*centres[j]+.93*mid
    for row,delta in zip(rows,target-centres):
        for i in row:
            verts[i].co+=Vector(.83*delta/1000)
            changed.add(i)
bm.to_mesh(me)
bm.free()
me.update()
ob.vertex_groups['Bip01 Head'].add(list(range(len(v),len(me.vertices))),1.,'REPLACE')
assert not me.validate() and len(me.vertices)==len(v)+190
V=np.array([p.co[:] for p in me.vertices])
T=np.array([t.vertices[:] for t in me.loop_triangles])
tags=np.array([me.materials[t.material_index].name for t in me.loop_triangles])
W=np.zeros((len(V),len(ob.vertex_groups)))
for p in me.vertices:
    for m in p.groups:W[p.index,m.group]=m.weight
oldW=np.load(w/'motion.npz')['weights']
assert np.allclose(oldW,W[:len(v)],atol=1.e-7)
assert np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
moved=np.where(np.linalg.norm(V[:len(v)]*1000-v,axis=1)>.0005)[0]
assert set(moved)<=changed
# Fair only the coif faces meeting the two new folds. All other stations stay fixed.
import subprocess
rails=changed.copy()
for step in range(4):
    q=T[tags=='Coif']
    free=sorted(set(q[np.isin(q,list(rails)).any(1)].flat))
    free=[i for i in free if 1552<V[i,2]*1000<1675 and abs(V[i,0])>.043]
    labels=tags[tags=='Coif']
    sharp={e.key for e in me.edges if e.use_edge_sharp}
    groups=fairing.pairs(V,q,labels,sharp)
    if fairing.angles(V*1000,q,groups)['Coif']['over_35']==0:break
    np.savez(w/'fold.npz',v=V*1000,tri=q,tags=labels,sharp=sorted(sharp),free=free)
    subprocess.run(['python3',fairing.__file__,w/'fold.npz',w/'fold.npy'],check=True,timeout=60)
    V[free]=np.load(w/'fold.npy')[free]/1000
    for i in free:me.vertices[i].co=V[i]
    me.update()
    me.calc_loop_triangles()
    T=np.array([t.vertices[:] for t in me.loop_triangles])
    V=np.array([p.co[:] for p in me.vertices])
    changed.update(free)
moved=np.where(np.linalg.norm(V[:len(v)]*1000-v,axis=1)>.0005)[0]
assert set(moved)<=changed
mesh.V.extend([x.co*1000 for x in me.vertices])
mesh.parts.extend(me.materials[f.material_index].name for f in me.polygons)
stats=check.topology(me)
sharp={e.key for e in me.edges if e.use_edge_sharp}
smooth=np.isin(tags,['Dome','Coif','Trousers','Sleeve','Arm','Shoe','Hauberk','Skirt'])
q=T[smooth]
stats['dihedrals']=fairing.angles(V*1000,q,fairing.pairs(V,q,tags[smooth],sharp))
stats['landmarks_mm']={k:(V[i]*1000).tolist() for k,i in marks.items()}
stats['changed_vertices']=len(moved)
stats['new_vertices']=len(V)-len(v)
stats['weights_max']=int((W!=0).sum(1).max())
print(stats['dihedrals'])
assert not any(stats[k] for k in ['nonmanifold_edges','nonmanifold_vertices','reversed_triangles','loose',
                                      'inconsistent','zero_area','self_intersections','inside_faces'])
assert all(not x['over_35'] for x in stats['dihedrals'].values())
assert stats['triangles']<=12000 and stats['connected'] and stats['component_volumes_m3'][0]>0
normals=np.array([n.vector[:] for n in me.corner_normals])[[t.loops[:] for t in me.loop_triangles]]
np.savez(w/'bound.npz',v=V,tri=T,tag=tags,W=W,normals=normals,sharp=sorted(sharp))
(out/'bind.json').write_text(json.dumps(stats,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(w/'rig.blend'))
