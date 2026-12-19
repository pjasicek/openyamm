from pathlib import Path
import sys
import json
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from portrait import *

args=sys.argv[sys.argv.index('--')+1:]
work=P/'work'
work.mkdir(exist_ok=True,parents=True)
import fairing,subprocess
from fit import surface
from arms import paths,digits,lengths
base=work/'base'
bpy.ops.wm.open_mainfile(filepath=str(base/'dru1_astra.blend'))
ob=bpy.data.objects['Druidess']
me=ob.data
s=np.load(base/'surface.npz')
V.extend([Vector(x*1000) for x in s['v']])
sections.update(json.loads((base/'sections.json').read_text()))
paths.extend(json.loads((base/'rings.json').read_text()))
digits.extend((p[1],p[-1]) for p in paths)
old=json.loads((base/'mesh.json').read_text())
marks.update(old['landmark_vertices'])
lengths.extend(old['finger_mm'])
creases.update(map(tuple,s['sharp']))
t,g=s['tri'],s['tag']
v=np.array(V)
skin=surface(V,t[np.isin(g,['Arm','Bodice','Skin','Leather edge','Neck','Gold'])])
wave=sections['waves']
coat=np.array(sections['Cloak'])
hood=np.array(sections['Hood'])
def direction(x):
    p,n,k,d=skin.find_nearest(x)
    return np.array(p)-x,d

# Shape the shoulder seat on the finished body, preserving the lining as a pair.
for j,lo in [(1,6),(2,6),(3,7),(4,9)]:
    for m in (-1,1):
        for k in range(lo,11):
            a,b=coat[:,j,10+k*m]
            vec,d=direction(v[b])
            if j==3 and k==10:
                v[[a,b]]-=[0,0,1.1]
            elif j==4:
                v[[a,b]]+=vec*(1-11/d) if k==10 else np.array([0,2,2])
            else:v[[a,b]]+=vec*(1-9/d)
v[coat[:,2, [1,-2]],2]+=5
v[coat[:,3,[1,-2]],2]+=3.2
v[coat[1,3,[0,-1]],2]-=8
v[coat[0,2,[0,-1]],2]+=7
v[coat[0,2,[0,-1]],0]*=1.04
for group in wave:
    for j,row in enumerate(group):
        x,y,z=v[row].T
        if j<3:
            v[row,2]+=np.array([2,1,0])[j]*np.clip((-y-66)/32,0,1)
            v[row,1]-=np.clip((-y-96)/8,0,1)*np.clip(1-abs(x)/23,0,1)*5
        if j>=9 and j<15 and np.mean(x)<0:
            v[row,1]-=np.clip((-y-39)/22,0,1)*[7,13,16,16,12,5][j-9]
        if j in range(11,16):
            bias=np.clip(1-abs(np.arange(len(row))-8)/2.6,0,1)
            v[row,0]+=np.sign(x)*bias*[3,7,10,12,8][j-11]
            v[row,1]+=bias*[0,2,5,6,0][j-11]
        if j in (11,12,13,14) and np.mean(x)>0:
            f=np.clip(1-abs(np.arange(len(row))-8.7)/1.8,0,1)
            v[row,0]+=f*[0,4,9,8][j-11]
            v[row,1]+=f*[0,8,13,9][j-11]
        if j>=14:
            distances=np.array([direction(v[k])[1] for k in row])
            vec,d=direction(v[row[distances.argmin()]])
            v[row,1]+=[0,0,4,5,8,7,10][j-14]
            v[row,0]*=.993
# Round the central binding down towards the part.
rolls=np.unique(t[g=='Roll'])
for k in rolls:
    x,y,z=v[k]
    if z>1610 and y<-65:
        v[k]+=[0,12*np.exp(-(x/13)**2),-7.5*np.exp(-(x/8)**2)]
# Tuck the rear hem under the large diagonal drape.
for j in range(3,5):
    ids=np.unique(hood[:,j])
    v[ids,1]+=5*np.clip((v[ids,1]-60)/35,0,1)*np.clip((-v[ids,0]+15)/50,0,1)
for j in range(8,12):
    ids=np.unique(hood[:,j])
    v[ids,1]-=np.clip((v[ids,1]-89)/32,0,1)*[0,4,6,6][j-8]
    v[ids,1]+=np.clip((v[ids,1]-95)/36,0,1)*np.clip(v[ids,0]/40,0,1)*[14,10,0,0][j-8]
    v[ids,2]-=np.clip((abs(v[ids,0])-84)/40,0,1)*np.clip((v[ids,1]-35)/39,0,1)*[0,10,26,29][j-8]
    v[ids,2]+=np.clip((v[ids,1]-70)/50,0,1)*[0,6,15,20][j-8]
# Drop the bow of the hood over the front of the shoulder gather.
for side in (0,-1):
    m=-1 if side==0 else 1
    for j in [8,9,10,11]:
        ids=hood[:,j,side]
        v[ids] += np.array([m*[2,8,18,26][j-8],-[8,21,34,11][j-8],-[0,4,8,3][j-8]])
# Work on the actual triangulation of the clay, retaining the hand, arm and face surfaces.
active=np.isin(g,['Hood','Hood lining','Cloak','Lining'])|((g=='Hair')&(t.min(1)>sections['head']))
np.savez(work/'form.npz',v=v,tri=t[active],tags=g[active],sharp=sorted(creases),free=np.unique(t[active]))
subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=100)
v=np.load(work/'form.npy')
# Restore the binding gauge where fairing compressed the turn of the hood.
def thickness(a,b):
    return float(np.linalg.norm(v[a]-v[b]))
lips=set(zip(hood[0,:,[0,-1]].ravel(),hood[1,:,[0,-1]].ravel()))
for a,b in sorted(lips):
    if thickness(a,b)<8.05:v[a]=v[b]+(v[a]-v[b])*8.05/thickness(a,b)
cuffs=np.unique(t[g=='Cuff']).reshape(2,4,12)
for leg,top,_,_ in cuffs:
    d=v[top,:2]-v[leg,:2]
    v[top,:2]=v[leg,:2]+d*np.minimum(1,9.85/np.linalg.norm(d,axis=1))[:,None]
apex=np.setdiff1d(rolls,hood)
for side,offset in [(0,0),(-1,11)]:
    m=-1 if side==0 else 1
    for j in range(7,12):
        v[apex[offset+j]]=v[hood[:,j,side]].mean(0)+[m*1.8,-4,0]
# Edge binding turns down over each deltoid. Split the old outer/lining bridge.
sections['returns']=[]
for m,side in [(-1,0),(1,-1)]:
    rail=np.array([(61,-5,1391),(87,-14,1374),(142,-24,1367),
                   (166,-7,1373),(183,30,1367),(191,45,1352)],float)
    rail[:,0]*=m
    a,b=coat[:,1:5,side]
    sel=(g=='Rim')&np.isin(t,np.r_[a,b]).all(1)
    assert sel.sum()==6
    edges=set()
    for tri in t[sel]:
        for u,k in zip(tri,np.roll(tri,-1)):
            if (k,u) in edges: edges.remove((k,u))
            else:edges.add((u,k))
    ids=list(range(len(v),len(v)+len(rail)))
    v=np.vstack((v,rail))
    sections['returns'].append(ids)
    faces=[]
    for r in [a,b]:
        A,B,C,D=r
        p,q,h,i,j,k=ids
        tris=[(A,B,q),(A,q,p),(B,C,h),(B,h,q),(C,i,h),(C,D,j),(C,j,i),(D,k,j)]
        if (A,B) not in edges:tris=[f[::-1] for f in tris]
        faces+=tris
    for u,k,l in [(a[0],b[0],ids[0]),(b[-1],a[-1],ids[-1])]:
        faces.append((u,k,l) if (u,k) in edges else (k,u,l))
    t=np.vstack((t[~sel],faces))
    g=np.r_[g[~sel],np.full(len(faces),'Rim')]
    sharp(ids)
from mathutils.bvhtree import BVHTree
seat=BVHTree.FromPolygons(v,t[np.isin(g,['Arm','Bodice','Skin','Leather edge','Neck'])],all_triangles=True)
for i in [coat[1,2,0],coat[1,4,20]]:
    point,_,_,gap=seat.find_nearest(v[i])
    ids=np.unique(coat)
    falloff=np.clip(1-np.linalg.norm(v[ids]-v[i],axis=1)/62,0,1)
    v[ids]+=falloff[:,None]*(np.array(point)-v[i])*(1-11.93/gap)
V[:]=[Vector(x) for x in v]
parts.extend(g.tolist())
me.clear_geometry()
me.from_pydata(v/1000,[],t)
me.update()
for f,tag in zip(me.polygons,parts):
    f.use_smooth=True
    f.material_index=me.materials.find(tag)
    assert f.material_index>=0
for e in me.edges:e.use_edge_sharp=e.key in creases
me.update()
similar=g.copy()
similar[np.isin(g,['Skin','Neck','Face','Brow','Arm','Hand','Nail','Leg'])]='Skin'
smooth=np.isin(similar,['Skin','Hair','Cloak','Hood','Hood lining','Lining','Bodice','Panel','Panel back'])
ob.data['angles']=json.dumps(fairing.angles(v,t[smooth],fairing.pairs(v,t[smooth],similar[smooth],creases)))
polish(ob.data)
(work/'sections.json').write_text(json.dumps(sections))
from check import topology,check_digits
stats=topology(ob.data)
stats['hood_roll_mm']=sorted(round(thickness(a,b),3) for a,b in lips)
stats['cuff_max_mm']=float(max(np.linalg.norm(v[top,:2]-v[leg,:2],axis=1).max() for leg,top,_,_ in cuffs))
for key,low in [('bodice',False),('hip',True)]:
    heights=[thickness(a,b) for a,b in sections['edging'] if (v[a,2]<1050)==low]
    stats[key+'_rise_mm']=[min(heights),max(heights)]
from mathutils.bvhtree import BVHTree
def distance(tris):
    tree=BVHTree.FromPolygons(v,tris,all_triangles=True)
    return lambda ids:round(min(tree.find_nearest(v[k])[3] for k in ids),3)
skin_distance=distance(t[np.isin(g,['Arm','Bodice','Skin','Leather edge','Neck'])])
hood_distance=distance(t[np.isin(g,['Roll'])])
stats['shoulder_contact_mm']=[]
for side,rail in zip((-1,1),sections['returns']):
    strip=[]
    for j,start in [(1,6),(2,6),(3,7),(4,8)]:
        row=sections['Cloak'][1][j]
        strip.extend([skin_distance([row[10+side*k]]) for k in range(start,10 if j==3 else 11)])
    strip.extend(skin_distance([i]) for i in rail)
    stats['shoulder_contact_mm'].append(strip)
hair_ids=np.unique(t[g=='Hair'])
stats['rim_mm']=hood_distance(hair_ids[v[hair_ids,2]>1640])
stats['hair_seat_mm']=[[skin_distance(row) for row in group[14:17]] for group in sections['waves']]
def diameter(row):
    x=v[row]
    return round(float(np.linalg.svd(x-x.mean(0),compute_uv=False)[1]*np.sqrt(8/len(row))),3)
stats['digit_diameters_mm']=[[diameter(path[k]) for k in [1,3,5]] for path in paths]

triangles=[tuple(sorted(t.vertices)) for t in ob.data.loop_triangles]
assert len(set(triangles))==len(triangles)
stats['material_triangles']=dict(Counter(parts[t.polygon_index] for t in ob.data.loop_triangles))
stats['digit_branch_sizes']=check_digits(ob.data,digits)
stats['landmarks_mm']={k:list(V[i]) for k,i in marks.items()}
stats['landmark_vertices']=marks
stats['finger_mm']=lengths
stats['finger_ratios']=[round(x/lengths[2],4) for x in lengths]
print('Fingers',lengths,stats['finger_ratios'])
(work/'mesh.json').write_text(json.dumps(stats,indent=2))
sc=bpy.context.scene
if 'draft' not in args:
    bpy.context.preferences.filepaths.save_version=0
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True
            space.region_3d.view_distance=2.5
            space.region_3d.view_location=(0,0,.83)
            space.region_3d.view_rotation=Vector((.4,-1,.04)).to_track_quat('Z','Y')
            space.region_3d.view_perspective='ORTHO'
    assert not ob.data.uv_layers and not bpy.data.armatures
    from arms import paths
    (work/'rings.json').write_text(json.dumps(paths))
    me=ob.data
    np.savez(work/'surface.npz',sharp=sorted(creases),normals=np.array([c.vector[:] for c in me.corner_normals])[[list(t.loops) for t in me.loop_triangles]],v=np.array(V)/1000,e=[e.key for e in me.edges],
             tri=[list(t.vertices) for t in me.loop_triangles],
             tag=[parts[t.polygon_index] for t in me.loop_triangles],
             tone=[me.materials[t.material_index].diffuse_color[0] for t in me.loop_triangles])
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/dru1_astra.blend'))
