"""Final portrait corrections on the fitted bind pose. Keep every deform index."""
from pathlib import Path
import sys,json,subprocess
work=Path(__file__).resolve().parents[1]/'work'
sys.dont_write_bytecode=True
sys.path.insert(0,str(work.parent/'scripts'))
from mesh import *
from check import topology
import fairing
bpy.ops.wm.open_mainfile(filepath=str(work/'base.blend'))
bpy.context.preferences.filepaths.save_version=0
me=bpy.context.object.data
stats=json.loads((work/'base.json').read_text())
m=stats['landmark_vertices']
end=json.loads((work/'sections.json').read_text())['head']
parts.extend(me.materials[p.material_index].name for p in me.polygons)
creases.update(e.key for e in me.edges if e.use_edge_sharp)
orig=np.array([p.co*1000 for p in me.vertices])
np.save(work/'base_v.npy',orig)
v=orig.copy()
ns=np.array([p.vector[:] for p in me.corner_normals])
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-10)
def sat(x):return np.clip(x,0,1)
def bell(x):return np.exp(-x*x)
def indices(*names):
    return np.unique([k for f,name in zip(me.polygons,parts) if name in names for k in f.vertices])

def eyes():
    for side,key in ((1,'eye'),(-1,'eye_R')):
        centre=m[key]
        top=np.arange(centre-24,centre-11)
        low=np.r_[top[0],np.arange(centre-11,centre),top[-1]]
        # Retain the canthi and lower both arcs slightly at the pupil. The outer
        # limbus reaches the lid on both sides, with the upper quarter hidden.
        v[top,2]-=.24*bell((np.arange(13)-6)/3)
        v[low,2]-=.08*bell((np.arange(13)-6)/3)
        for rim,r in [(centre+1,1.98),(centre+25,5.32),(centre+49,5.84)]:
            k=np.arange(24)
            alpha=np.pi*k/12
            if r>3:
                alpha[:4]=np.linspace(0,.39,4)
                alpha[4:9]=np.linspace(.63,np.pi-.63,5)
                alpha[9:13]=np.linspace(np.pi-.39,np.pi,4)
            x=-r*np.cos(alpha)
            h=r*np.sin(alpha)
            if r>3:x[3:10]=np.linspace(x[3],x[9],7)
            p=np.arange(rim,rim+24)
            x0,y0,z0=v[centre]
            v[p,0]=x0+side*x
            pad=.035+(5.84-r)*.59
            upper=np.interp(x,side*(v[top,0]-x0),v[top,2])-pad
            lower=np.interp(x,side*(v[low,0]-x0),v[low,2])+pad
            if r>3:
                # Spread the chord samples evenly where the arc is clipped.
                v[p,2]=np.minimum(upper,np.maximum(lower,z0+h))
            else:v[p,2]=z0+h
            v[p,1]=y0+.115*x+.058*(x*x+(v[p,2]-z0)**2)
        print('Iris/width',11.68/abs(v[top[-1],0]-v[top[0],0]),'aperture',v[top[6],2]-v[low[6],2])

hair=indices('Hair')
inner=np.setdiff1d(hair,indices('Face','Ear','Neck'))
# Control stations on the two mirrored halves of the twenty crown rails.
def locks():
    for s,start,n in [(1,845,20),(-1,2052,19)]:
        rail=np.arange(start,start+20*n).reshape(20,n)
        for j,row in enumerate(rail[:13]):
            x,y,z=orig[row].T
            width=s*x
            front=bell((y+126)/38)
            u=sat((z-1594)/60)
            crest=3.9*front*bell(width/21)
            v[row,2]+=crest*sat((1699-z)/16)
            # Three broad offset locks drift away from the brow and flatten at the crown.
            phase=(width-.102*(y+118)-3.4*s-2.6*np.sin((y+96)/33))*.189
            v[row]+=unit(np.c_[x,y+42,z-1600])*((1.36*np.cos(phase)*u*sat((95-width)/32))[:,None])
        # Taper the top layer into three shorter tips on the back of the mane.
        for j,row in enumerate(rail[14:],14):
            k=np.arange(n)+(s<0)
            a=k*s
            rise=np.interp(a,[-19,-14,-10,-6,-2,2,6,10,14,19],[0,2,11,0,8,2,14,0,8,1])
            t=bell((j-18)/1.6)
            v[row,2]+=t*(rise-3.5)*sat((19-k)/7)
            f=bell((j-17.7)/1.5)*sat((18-k)/4)
            v[row,1]+=f*(.3-3.1*np.cos((a+2)*.80))
            v[row,0]+=s*f*2.7*np.sin((a+1)*.86)
        # Keep the underside welded to the nape, but vary the reach of the four lower ends.
        for start,count in ([(806,7),(814,7),(822,7)] if s==1 else [(2018,6),(2025,6),(2032,6)]):
            for i in range(count):
                p=v[start+i]
                p[2]+=np.interp(i,range(7),[-2,1,-1,4,-3.6,4,-2] if s>0 else [-1,3,-2,4,-1,5,0])
                p[1]+=np.interp(i,range(7),[0,1,1,-1.8,2,-2,1])
    # The tips end alternately on the two rails. Draw the vertices on either side back
    # into the valleys. Continue to the return under the three longest ends.
    for k,z in [(2398,1513),(2395,1519),(1207,1511),(1211,1517),
                (2022,1494),(2023,1491),(820,1485),(810,1494)]:
        v[k,2]=z
        v[k,1]+=3.4
    for k in [2415,2397,1205,1209,1212,2028,2030,811,817]:
        v[k,1]-=2.2
        v[k,2]+=1.7
    v[inner,2]=np.minimum(v[inner,2],1700)
    # Ease the hair down over the top of the helix.
    x,y,z=v[hair].T
    v[hair,2]-=4.8*sat((abs(x)-75)/7)*bell((y+29)/19)*bell((z-1582)/23)
    v[hair,1]-=sat((y-10)/20)*(2.85*bell((z-1664)/24)+3.6*bell((z-1522)/16))
    v[hair,1]-=1.1*sat((-y-106)/26)*bell((z-1640)/24)
    v[hair,1]+=3.4*sat((-y-100)/25)*bell((z-1685)/9)
    v[hair,0]+=np.sign(x)*.73*bell((abs(x)-79)/8)*bell((y+29)/21)*bell((z-1585)/17)

def settle():
    global v
    for _ in range(9):
        for i in np.flatnonzero((v!=orig).any(1)):me.vertices[int(i)].co=v[i]*.001
        me.update()
        me.calc_loop_triangles()
        ts=[t for t in me.loop_triangles if t.polygon_index in smooth]
        tri=np.array([list(t.vertices) for t in ts])
        tags=np.array([parts[t.polygon_index] for t in ts])
        angles=fairing.angles(v,tri,fairing.pairs(v,tri,tags,creases))
        print('Head',[(k,d['maximum_deg']) for k,d in angles.items()],flush=True)
        if max(x['maximum_deg'] for x in angles.values())<=35:break
        np.savez(work/'form.npz',v=v,tri=tri,tags=tags,sharp=sorted(creases),free=inner)
        subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=60)
        v[hair]=np.load(work/'form.npy')[hair]
    stats['dihedrals'].update(angles)
    assert np.array_equal(v[end:],orig[end:])

def shade():
    # Smooth a single normal field over the broad planes. Keep the small features intact.
    edges=np.array([e.key for e in me.edges if not e.use_edge_sharp])
    i,j=np.vstack([edges,edges[:,::-1]]).T
    base=np.array([p.normal[:] for p in me.vertices])
    soft=base.copy()
    for _ in range(6):
        acc=np.zeros_like(base)
        np.add.at(acc,i,soft[j])
        soft=unit(.53*soft+.47*unit(acc))
    x,y,z=v.T
    w=np.maximum(sat((abs(x)-17)/14),sat((z-1592)/15))
    w=np.maximum(w,sat((1525-z)/16))
    w*=1-bell((abs(x)-30)/19)*bell((z-1589)/10)*sat((-y-83)/20)
    w*=1-sat((32-abs(x))/10)*bell((z-1528)/13)
    w*=1-sat((26-abs(x))/9)*bell((z-1560)/23)
    w[indices('Ear','Brow','Lash','Eye','Lip')]=0
    w[inner]=.48
    w[indices('Neck')]=.88
    n=unit(base*(1-w[:,None])+soft*w[:,None])
    # Comb the normals across the crown, then turn the hems down in two staggered layers.
    # Blend cheeks and forehead over the varying density around mouth and orbit.
    cheek=sat((abs(x)-15)/19)*sat((63-abs(x))/9)*sat((-y-45)/36)*sat((1580-z)/16)*sat((z-1494)/14)
    oval=unit(np.c_[x/64,(y+34)/90,np.clip((z-1549)/74,-.8,.34)])
    n=unit(n+(oval-n)*(.68*cheek[:,None]))
    for k in inner:
        a,b,c=v[k]
        phase=(abs(a)-.102*(b+118)-3.4*np.sign(a)-2.6*sin((b+96)/33))*.189
        u=sat((c-1594)/58)*sat((95-abs(a))/30)
        dome=unit(np.array([(a-2)/85,(b+37)/110,(c-1588)/103]))
        n[k]=unit(n[k]+(dome-n[k])*.83*u)
        t=np.array([np.sign(a)*.2*sin(phase)*u*sat(abs(a)/13),0.,0.])
        t[2]+=.28*sin((c+1.6*b)*.174+sin(a*.12))*sat((abs(a)-58)/20)*sat((1670-c)/52)
        rear=sat((b-5)/19)*sat((1600-c)/55)
        phase=.207*a+.026*(c-1510)+.53*sin(a*.086)
        t[0]+=rear*.48*sin(phase)
        for cx,end in [(-45,1513),(-19,1519),(17,1511),(51,1517),
                       (-46,1494),(-27,1491),(0,1485),(48,1494)]:
            dx=(a-cx+.17*(c-end))/(9+.22*max(0,c-end))
            g=bell(dx)*bell((c-end-7)/17)*rear
            t[0]+=1.35*g*dx
            t[2]+=.75*g*np.tanh((end-c)/5) if c>end-5 else .65*g
        n[k]=unit(n[k]+t-n[k]*np.dot(t,n[k]))
    keep=set(indices('Eye','Lash','Iris','Pupil','Limbus','Lip'))
    for f,tag in zip(me.polygons,parts):
        if tag not in ('Face','Ear','Neck','Hair','Brow','Eye','Lash','Iris','Pupil','Limbus','Lip'):continue
        for j,k in zip(f.loop_indices,f.vertices):
            if k not in keep:ns[j]=n[k]
    me.normals_split_custom_set(ns.tolist())
    me.update()

roots=set(hair)
smooth=set()
for f,t in zip(me.polygons,parts):
    x,y,z=f.center*1000
    if t in ('Hair','Neck') or t=='Face' and (z>=1608 or z<=1507 or (abs(x)>26 and z<1564)) or (t in ('Face','Ear') and len(roots.intersection(f.vertices))>=2):
        smooth.add(f.index)
eyes()
locks()
settle()
shade()
V.extend(p.co*1000 for p in me.vertices)
stats.update(topology(me))
stats['landmarks_mm']={k:list(V[i]) for k,i in m.items()}
ts=me.loop_triangles
stats['min_triangle_mm2']=min(t.area*1e6 for t in ts)
stats['shortest_edge_mm']=min((V[a]-V[b]).length for a,b in (e.vertices for e in me.edges))
(work/'mesh.json').write_text(json.dumps(stats,indent=2))
np.savez(work/'surface.npz',v=np.array(V),normals=np.array([[tuple(me.corner_normals[l].vector) for l in t.loops] for t in ts]),
         tri=[tuple(t.vertices) for t in ts],tags=[parts[t.polygon_index] for t in ts],sharp=sorted(creases))
bpy.ops.wm.save_as_mainfile(filepath=str(work/'mm7_m362_astra.blend'))
