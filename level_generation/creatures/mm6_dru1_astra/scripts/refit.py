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
base=work/'s1b'
bpy.ops.wm.open_mainfile(filepath=str(base/'dru1_astra.blend'))
ob=bpy.data.objects['Druidess']
me=ob.data
s=np.load(base/'surface.npz')
original=np.load(work/'base/surface.npz')
sections.update(json.loads((base/'sections.json').read_text()))
paths.extend(json.loads((base/'rings.json').read_text()))
digits.extend((p[1],p[-1]) for p in paths)
old=json.loads((base/'mesh.json').read_text())
marks.update(old['landmark_vertices'])
lengths.extend(old['finger_mm'])
creases.update(map(tuple,original['sharp']))
t,g=original['tri'],original['tag']
v=s['v'].astype(float)*1000
hood=np.array(sections['Hood'])
coat=np.array(sections['Cloak'])
wave=sections['waves']
cuffs=np.unique(t[g=='Cuff']).reshape(2,4,12)
def thickness(a,b):return float(np.linalg.norm(v[a]-v[b]))
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-8)
def part(*labels):return np.unique(t[np.isin(g,labels)])
# Preserve the toe contact patch and turn the last through the instep.
for index,(leg,top,_,bottom) in enumerate(cuffs):
    side=1-2*index
    offset=int(bottom[-1]+1)
    for count,z,r,yy,front,back,fold in [
        (10,329,46,22,51,58,0),(10,203,36,23,42,45,6),
        (10,173,29,25,36,38,-4),(10,155,37,22,46,45,4),
        (10,125,32,19,44,41,-2),(12,87,38,1,86,60,0),
        (12,42,48,-37,132,98,0),(16,11,51,-45,127,111,0),
        (16,0,51,-45,127,111,0)]:
        a=np.arange(count)*2*np.pi/count
        c=np.cos(a)
        y=yy-c*np.where(c>0,front,back)
        x=115+r*np.sin(a)*(1+(.145*c if z<98 else 0))-.109*(y-24)
        h=z+fold*np.sin(2*a+.13*z)
        if z==87:h+=12*c
        if z==42:h+=np.interp(y,[-159,-115,-68,-14,62],[-4,12,16,14,9])
        if z<=11:h+=27*np.clip((y+83)/62,0,1)
        v[offset:offset+count]=np.c_[side*x,y,h]
        offset+=count
    v[offset-11:offset-4,2]=27
    v[offset:offset+7,:2]=v[offset-11:offset-4,:2]
    for j,row in enumerate(sections['legs'][index][5:]):
        p=v[row].copy()
        p[:,:2]=p[:,:2].mean(0)+(p[:,:2]-p[:,:2].mean(0))*[1,1,.99,1.02,.92,.89,1.02,1.015][j]
        p[:,1]-=[0,0,3.8,5,2,-1,-1,0][j]*np.exp(-((p[:,0]*side-93)/23)**2)*np.clip(-p[:,1]/30,0,1)
        v[row]=p
    h=unit(np.array([.394,-.22,-.9]))
    axis=unit(np.cross(np.cross(h,[.33,.92,.06]),h))*[side,1,1]
    ids=part('Hand','Nail')
    ids=ids[v[ids,0]*side>0]
    v[ids]-=.07*np.clip((959-v[ids,2])/30,0,1)[:,None]*np.outer((v[ids]-[side*346,7,947])@axis,axis)
    for p in paths[5*index:5*index+5]:
        delta=unit(v[p[-1]].mean(0)-v[p[-3]].mean(0))
        v[p[-2]]=(v[p[-2]]-v[p[-2]].mean(0))*.96+v[p[-2]].mean(0)+delta*.8
        v[p[-1]]=(v[p[-1]]-v[p[-1]].mean(0))*.72+v[p[-1]].mean(0)+delta*.45
# The upper row that once formed the heavy sole is now the toe box.
g[(g=='Sole')&((v[t,2].max(1)>38.1)|((v[t,2].max(1)>37.5)&(v[t,1].min(1)<-90)))]='Boot'
# Flush scalp seam on the actual forehead ring.
ids=np.intersect1d(part('Hair'),part('Face'))
for i in ids:
    x,y,z=v[i]
    if z>1594 and y<-75:
        v[i,2]=z+.35*(1596+9*np.sin(min(abs(x)/52,1)*np.pi)**1.4-z)
for group in wave:
    for j,row in enumerate(group[:12]):
        x,y,z=v[row].T
        shift=[0,0,2,9,20,24,24,24,26,26,13,3][j]
        v[row,1]+=shift*np.clip((-y-8)/55,0,1)
        v[row,0]+=np.sign(x)*np.clip((76-abs(x))/20,0,1)*shift*.42
# Transfer each lining column to its simulated material coordinates, then offset along the form.
skin=surface(v,t[np.isin(g,['Arm','Skin','Neck','Bodice','Leather edge'])])
fine=np.load(work/'drape.npy')*1000
q=fine[[0,5,10,14,16,17],::4]
q=(q+q[:,::-1]*[-1,1,1])/2
for j in range(1,6):
    for k in range(21):
        a,b=coat[:,j,k]
        target=q[j,k] if j==5 else .88*q[j,k]+.12*v[b]
        point,n,_,gap=skin.find_nearest(target)
        hit,up,_,_=skin.ray_cast((target[0],target[1],1430),(0,0,-1),140)
        if j<5 and hit and abs(k-10)>4 and hit.z>target[2]-18 and up.z>.12:
            point,n=hit,up
        alpha=np.clip((abs(k-10)-3)/3,0,1)
        normal=unit(v[a]-v[b])
        if n.z<-.15:alpha=0
        v[b]=target+alpha*(np.array(point)+np.array(n)*4.3-target)
        v[a]=v[b]+unit((1-alpha)*normal+alpha*np.array(n))*6
for i in range(2):
    v[coat[i,6:9]]+=np.array([.50,.39,.17])[:,None,None]*(v[coat[i,5:8]]-v[coat[i,6:9]])
# Redistribute the side rails round the tangent of the draped sheet.
for _ in range(1):
    for k in (0,20):
        for j in range(3,5):
            a,b=coat[:,j,k]
            target=np.mean(v[coat[1,[j-1,j+1],k]],axis=0)
            target=v[b]*.75+.25*target
            hit,n,_,gap=skin.find_nearest(target)
            if np.dot(target-hit,n)<3.0 or j<5:target=np.array(hit+n*3.0)
            v[b]=target
            v[a]=target+np.array(n)*5.8
for j in range(10,15):
    for group in wave:
        row=group[j]
        v[row,1]-=np.clip((v[row,1]+87)/62,0,1)*[2,8,12,8,1.9][j-10]
# Trade the rigid cap binding for two extra transverse loops on each side of the hood.
extra=np.array(sections.pop('returns')).reshape(2,2,3)
sections['returns']=[[],[]]
rolls=np.setdiff1d(part('Roll'),hood)
arcs=[]
for idx,col in enumerate((0,-1)):
    m=2*idx-1
    ridge=np.r_[rolls[0],rolls[1+11*idx:12+11*idx]]
    curve=np.c_[hood[0,:,col],ridge,hood[1,:,col]]
    for j,add in zip([2,0],extra[idx]):
        for a,b,i in zip(curve[j],curve[j+1],add):
            l=np.where((t==a).any(1)&(t==b).any(1))[0]
            assert len(l)==2
            old=t[l].copy()
            t[l]=np.where(old==a,i,old)
            t=np.vstack([t,np.where(old==b,i,old)])
            g=np.r_[g,g[l]]
            if tuple(sorted((a,b))) in creases:sharp([a,i,b])
        curve=np.insert(curve,j+1,add,axis=0)
    arcs.append(curve)
    angles=np.deg2rad([7,21,35,49,60,65,68,72,80,93,106,119,132])
    length=[22,25,25,23,44,47,44,39,30,18,17,15,12]
    coords=np.cumsum(np.c_[np.cos(angles),np.sin(angles)]*np.array(length)[:,None],0)
    for j,(a,b,c) in enumerate(curve):
        x,d=(0,0) if not j else coords[j-1]
        angle=0 if not j else np.mean(angles[j-1:j+1])
        radial=np.array([m*np.sin(angle),0,np.cos(angle)])
        y=-101+.358*d+max(0,j-9)**2*.56
        v[a]=[m*x,y,1670-d]
        v[c]=v[a]-radial*8.15
        v[b]=(v[a]+v[c])/2-[0,4.2,0]
# Bias the folds toward the nape, and gather the edge above the collar.
for j in range(2,12):
    for k in range(1,14):
        ids=hood[:,j,k]
        r=abs(k-7)/7
        vec=unit(v[ids[0]]-v[ids[1]])
        v[ids]+=vec*np.sin(1.7*j-6*r)*min(8,max(0,(j-3)*1.5))*(1-r*.6)
        if j>=9:v[ids,2]+=np.clip((1390-v[ids,2])*.63,0,16)
# Follow the projected jaw and temple in the 80 degree master camera.
for group in wave:
    for row in group[2:13]:
        x,y,z=v[row].T
        delta=np.interp(z,[1400,1430,1460,1485,1505,1540,1565,1590,1610],[0,17,36,44,37,23,14,4,0])
        v[row,1]+=delta*np.clip((35-y)/55,0,1)
ids=np.union1d(hood,part('Roll'))
y,z=v[ids,1:].T
v[ids,1]+=np.clip((1670-z)*.159,0,37)*np.clip((151-y)/153,0,1)
# Keep all hood indices together for the armature and profile cameras.
order=np.r_[np.arange(4702),extra.ravel(),np.arange(4702,extra.min())]
assert len(order)==len(v)
inverse=order.argsort()
v=v[order]
t=inverse[t]
for name in ['Cloak','Panel','edging']:sections[name]=inverse[sections[name]].tolist()
sections['waves']=[[inverse[row].tolist() for row in side] for side in wave]
coat=np.array(sections['Cloak'])
arcs=inverse[np.array(arcs)]
sections['arch']=arcs.tolist()
lips=[(a,b) for a,_,b in arcs.reshape(-1,3)]
creases=set(tuple(sorted(inverse[list(e)])) for e in creases)
# Fair after projection to account for the longer diagonals of the low sheet.
active=np.isin(g,['Hood','Hood lining','Cloak','Lining','Hand','Nail','Leg'])|((g=='Hair')&(t.min(1)>sections['head']))
free=np.setdiff1d(t[active],np.r_[arcs.ravel(),cuffs.ravel(),part('Bodice','Leather edge','Arm')])
tags=g[active].copy()
tags[tags=='Nail']='Hand'
np.savez(work/'form.npz',v=v,tri=t[active],tags=tags,sharp=sorted(creases),free=free)
subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=100)
v=np.load(work/'form.npy')
from fit import seat,pairs
p=[Vector(x) for x in v]
for _ in range(2):
    skin=surface(p,t[np.isin(g,['Arm','Skin','Neck','Bodice','Leather edge'])])
    seat(p,t[(g=='Lining')&(v[t,2].min(1)>1200)],skin,3.0,pairs(coat),8)

v=np.array(p)
for j in range(1,5):
    for k in range(21):
        a,b=coat[:,j,k]
        x=unit(np.cross(v[coat[1,j,min(20,k+1)]]-v[coat[1,j,max(0,k-1)]],v[coat[1,j+1,k]]-v[coat[1,j-1,k]]))
        v[a]=v[b]+x*5.8
form=surface(v,t[(t.max(1)<hood.min())&~np.isin(g,['Hand','Nail','Bracer'])])
p=[Vector(x) for x in v]
seat(p,t[(g=='Hair')&(t.min(1)>4700)],form,1.4,None,8)
v=np.array(p)
np.savez(work/'form.npz',v=v,tri=t[active],tags=tags,sharp=sorted(creases),free=free)
subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=100)
v=np.load(work/'form.npy')
# Finish bent panels and the cuff-to-wrist transition on their fitted seam.
labels=np.isin(g,['Arm','Hand','Nail'])
tags=g[labels].copy()
tags[np.isin(tags,['Nail','Arm'])]='Hand'
np.savez(work/'form.npz',v=v,tri=t[labels],tags=tags,sharp=sorted(creases),free=np.setdiff1d(t[labels],part('Skin','Bodice')))
subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=100)
v=np.load(work/'form.npy')
from binding import refine
t,g,rail=refine(v,t,g,coat,creases)
sections['rails']=rail.tolist()
p=[Vector(x) for x in v]
skin=surface(p,t[np.isin(g,['Arm','Skin','Neck','Bodice','Leather edge'])])
mapping=pairs(coat)
for outer,inner in rail:
    for a,b in zip(outer,inner):mapping[b]=[a]
seat(p,t[(g=='Lining')&(v[t,2].min(1)>1200)],skin,1.3,mapping,8)
v=np.array(p)
labels=np.isin(g,['Cloak','Lining'])
np.savez(work/'form.npz',v=v,tri=t[labels],tags=g[labels],sharp=sorted(creases),free=np.unique(t[labels]))
subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=100)
v=np.load(work/'form.npy')
for _ in range(2):
    for edge in rail[:,0]:
        p=v[edge]
        d=np.diff(p,axis=0)
        length=np.linalg.norm(d,axis=1,keepdims=True)
        d/=length
        a=np.arccos(np.clip((d[:-1]*d[1:]).sum(1),-1,1))
        v[edge[1:-1]]+=np.clip(1-np.radians(21)/a,0,.33)[:,None]*(d[1:]-d[:-1])/(1/length[1:]+1/length[:-1])
    np.savez(work/'form.npz',v=v,tri=t[labels],tags=g[labels],sharp=sorted(creases),free=np.setdiff1d(t[labels],rail[:,0]))
    subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=100)
    v=np.load(work/'form.npy')
for edge in rail[:,0]:
    d=np.diff(v[edge],axis=0)
    d/=np.linalg.norm(d,axis=1,keepdims=True)
    print('rail',np.round(np.degrees(np.arccos((d[:-1]*d[1:]).sum(1))),1))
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
print('dihedral',stats['dihedral'])
print('contact',stats.get('intersection_pairs'))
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
for side in (-1,1):
    strip=[]
    for j,start in [(1,6),(2,6),(3,7),(4,8)]:
        row=sections['Cloak'][1][j]
        strip.extend([skin_distance([row[10+side*k]]) for k in range(start,11)])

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
