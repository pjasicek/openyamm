"""Fit the fresh sculpt onto the existing PeasantFemale bind, replacing the sculpt's six-digit hands at the sleeve cuffs."""
from surface import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from scipy.sparse.csgraph import connected_components

g,v,t = sculpt()
old = Glb(P/'work/mm6_pfem_before.glb')
donor = old.prim(0,0)
dc = components(donor['POSITION'],donor['idx'])
newc = components(v,t)
layout=np.load(P/'work/layout.npz')
skin = old.j['skins'][0]
bone_names=[old.j['nodes'][n]['name'] for n in skin['joints']]
ibm=old.acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
bone=dict(zip(bone_names,np.linalg.inv(ibm)[:,:3,3]))
raw_cuff=np.array([.110,.218,-.014])
bind_cuff=np.array([.264,.334,.003])
raw_axis=np.array([.49,-.865,.09]); raw_axis/=np.linalg.norm(raw_axis)
bind_axis=bone['FHP L Forearm']-bone['FHP L UpperArm'];bind_axis/=np.linalg.norm(bind_axis)
axis=np.cross(raw_axis,bind_axis);angle=np.arccos(np.dot(raw_axis,bind_axis))
rot=Rotation.from_rotvec(axis/np.linalg.norm(axis)*angle).as_matrix()
scale=1.69

def arm_frame(points, side, inverse=False):
    mirror=np.array([side,1,1])
    q=points*mirror
    if inverse:
        return ((q-bind_cuff)@rot/scale + raw_cuff)*mirror
    return ((q-raw_cuff)@rot.T*scale + bind_cuff)*mirror

verts=list(v); tris=[]; raw_face=[]; rim_edges={-1:[],1:[]}
cut_verts={}; cut={}
for side in [-1,1]:
    oriented=v*[side,1,1]
    d=(oriented-raw_cuff)@raw_axis-.003
    subset=(d>0)&(newc==0)
    # The arm and the lower torso are separate below this oblique plane.
    f=t[subset[t].all(axis=1)]
    avail, it=np.unique(f,return_inverse=True)
    labels=components(v[avail],it.reshape(-1,3))
    seed=np.argmax(oriented[avail,0]); selected=avail[labels==labels[seed]]
    drop=np.zeros(len(v),bool);drop[selected]=True
    assert ord('A') < drop.sum() < .18*len(v) and np.min(oriented[selected,0])>.075
    cut[side]=(drop,d)
for fi,face in enumerate(t):
    if any(mask[face].all() for mask,d in cut.values()):
        continue
    part=[int(x) for x in face]
    for side,(mask,d) in cut.items():
        if not mask[face].any():
            continue
        part=[];edge=[]
        for a,b in zip(face,np.roll(face,-1)):
            if not mask[a]:part.append(int(a))
            if mask[a] == mask[b]:continue
            k=tuple(sorted((int(a),int(b))))
            if k not in cut_verts:
                frac=d[a]/(d[a]-d[b]);assert -.001 <= frac <= 1.001
                cut_verts[k]=len(verts);verts.append(v[a]+frac*(v[b]-v[a]))
            part.append(cut_verts[k]);edge.append(cut_verts[k])
        if len(edge)==2:
            boundary=next((a,b) for a,b in zip(part,part[1:]+part[:1]) if {a,b}==set(edge))
            rim_edges[side].append(boundary[::-1])
    for k in range(1,len(part)-1):
        tris.append([part[0],part[k],part[k+1]]);raw_face.append(fi)
co=np.array(verts); cc=np.r_[newc, np.zeros(len(co)-len(v),int)]
# Roll the edge into the puffy sleeve behind the fitted arm. Match the ring to its own planar center.
for side,edges in rim_edges.items():
    ix=np.unique(edges); center=co[ix].mean(0)
    inset=center+.65*(co[ix]-center)-.004*raw_axis*[side,1,1]
    imap=dict(zip(ix,range(len(co),len(co)+len(ix))))
    co=np.vstack((co,inset));cc=np.r_[cc,np.zeros(len(ix),int)]
    for a,b in edges:
        tris.extend([[a,b,imap[a]],[b,imap[b],imap[a]]]);raw_face.extend([-1,-1])
base_y=[-.50,-.455,-.37,.15,.22,.295,.355,.39,.43,.50]
target_y=[-.92984,-.853,-.706,.187,.295,.405,.498,.565,.645,.7633]
bx=co[:,0]*1.69
by=np.interp(co[:,1],base_y,target_y)
bz=co[:,2]*1.69+.006
bind=np.column_stack((bx,by,bz))
# As the sleeve turns from the chest onto the arm, follow the donor upper arm.
for side in [-1,1]:
    x=side*co[:,0]
    blend=np.clip((x-.058)/.042,0,1)
    blend*=np.clip((.349-co[:,1])/.05,0,1)
    blend*=np.clip((x-.065-(co[:,1]-.23)*.26)/.032,0,1)
    blend*=cc==0
    blend=blend**2*(3-2*blend)
    bind+=blend[:,None]*(arm_frame(co,side)-bind)
# Borrow the previously fitted MM9 arms. Their vertices, digit weights and bind positions remain exact.
joints=np.zeros((len(co),4),'u1');weights=np.zeros((len(co),4),'f4')
for part,side in [(2,-1),(3,1)]:
    sel=np.all(dc[donor['idx']]==part,axis=1)
    arm,ft=np.unique(donor['idx'][sel],return_inverse=True)
    tris.extend((ft.reshape(-1,3)+len(co)).tolist());raw_face.extend([-1]*int(sel.sum()))
    pos=donor['POSITION'][arm]
    bind=np.vstack((bind,pos));co=np.vstack((co,arm_frame(pos,side,True)))
    cc=np.r_[cc,np.full(len(arm),8)]
    joints=np.vstack((joints,donor['JOINTS_0'][arm]))
    weights=np.vstack((weights,donor['WEIGHTS_0'][arm]))
tri=np.array(tris); raw_face=np.array(raw_face)
keep,inv=np.unique(tri,return_inverse=True);tri=inv.reshape(-1,3)
co,bind,cc,joints,weights=co[keep],bind[keep],cc[keep],joints[keep],weights[keep]
head=(raw_face>=0)&layout['head'][np.maximum(raw_face,0)]
headuv=np.zeros((len(tri),3,2));headuv[head]=layout['uv'][raw_face[head]]
# Use only corresponding anatomy for weight transfer. This separates leg and skirt vertices at the hem.
dense=np.zeros((len(co),len(bone_names)))
torso,hd=donor,old.prim(0,1)
def transfer(sel, ref, refsel):
    refpos=ref['POSITION'][refsel]
    dist,ix=cKDTree(refpos).query(bind[sel],k=5)
    w=1/np.maximum(dist,.002)**2.5;w/=w.sum(axis=1,keepdims=True)
    sol=np.zeros((np.count_nonzero(sel),len(bone_names)))
    for k in range(ix.shape[1]):
        np.add.at(sol,(np.arange(len(sol))[:,None],ref['JOINTS_0'][refsel][ix[:,k]]),w[:,k,None]*ref['WEIGHTS_0'][refsel][ix[:,k]])
    dense[sel]=sol
headvert=np.zeros(len(co),bool);headvert[tri[head].ravel()]=True
for src, dst in [(1,[0]),(2,[5]),(3,[6]),(6,[4,7])]:
    transfer(cc==src,torso,np.isin(dc,dst))
transfer((cc==0)&~headvert,torso,np.isin(dc,[1,4]))
# Head, teeth and eyeballs follow the head. Low nape hair follows the original hair and neck blend.
face=(headvert|(cc==4)|(cc==5)|(cc==7))
transfer(face,hd,np.ones(len(hd['POSITION']),bool))
facial=face&(co[:,1]>.37)&(co[:,2]>-.015)
dense[facial]=0;dense[facial,bone_names.index('FHP Head')]=1
fresh=cc!=8
best=np.argsort(-dense[fresh],axis=1)[:,:4]; jw=np.take_along_axis(dense[fresh],best,axis=1)
assert (jw.sum(1)>.45).all()
joints[fresh]=best;weights[fresh]=jw/jw.sum(1,keepdims=True)
np.savez(P/'work/assembled.npz',v=co,bind=bind,t=tri,cc=cc,head=head,headuv=headuv,
         joints=joints,weights=weights)
print('triangles',len(tri),'donor arm triangles',sum(cc[tri[:,0]]==8),'cuff loop edges',[len(e) for e in rim_edges.values()])
