"""Measure contacts on the exported skin, the two open hems and the separate rigid axe."""
from common import *
from scipy.spatial import cKDTree
from transfer_textures import closest_on_triangles
from scipy.spatial.transform import Rotation as R
import os

def signed(q,tri,k=8,inside=False):
    # Nearest point on local triangles. Test outward-normal direction, excluding tangent hits at open hems.
    _,near=cKDTree(tri.mean(1)).query(q,k=min(k,len(tri)))
    a,b,c=tri[near].transpose(2,0,1,3)
    d,bar=closest_on_triangles(q,a,b,c);ix=d.argmin(1);idx=near[np.arange(len(q)),ix]
    cp=np.einsum('nk,nkd->nd',bar[np.arange(len(q)),ix],tri[idx]);delta=q-cp
    n=normalize(np.cross(tri[idx,1]-tri[idx,0],tri[idx,2]-tri[idx,0]))
    length=np.linalg.norm(delta,axis=1);normal=(delta*n).sum(1)
    if inside:return normal,length,idx,bar[np.arange(len(q)),ix].min(1)>1.e-6
    return normal,length,idx

def exposed(point,normal,triangles):
    # Rays from an offending thigh vertex must escape all overlapping clothes to produce a visible poke.
    angles=np.arange(24)*np.pi/12
    rays=np.array([[np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)] for a in angles for e in (-.35,0,.35)])
    rays=rays[rays@normal>.05]
    a,b,c=triangles.transpose(1,0,2);e1=b-a;e2=c-a
    for ray in rays:
        h=np.cross(ray,e2);det=np.einsum('ij,ij->i',e1,h)
        valid=abs(det)>1.e-9;inv=np.divide(1,det,out=np.zeros_like(det),where=valid)
        s=point-a;u=np.einsum('ij,ij->i',s,h)*inv;q=np.cross(s,e1);v=(q@ray)*inv
        t=np.einsum('ij,ij->i',e2,q)*inv
        if not (valid&(u>=0)&(v>=0)&(u+v<=1)&(t>.00002)).any():return True
    return False

def check():
    m=Model(Glb(OUT));ix=index(m);p=m.primitives[0];pos=p['positions'];tri=p['triangles']
    old,pos0,f0=primitive(Glb(OLD));fc0,vc0=components(pos0,f0)
    # The atlas split duplicates UV corners. Recover the pre-edit anatomical labels by face/corner identity.
    data=np.load(P/'work/mesh0.npz');source=data['pos'][data['tri']];refpos=np.zeros_like(pos)
    refpos[tri]=source
    _,near=cKDTree(pos0).query(refpos);label=vc0[near]
    hand=data['hand'];lab=label[tri[:,0]]
    lab[hand]=np.where(source[hand,0,0]<0,0,24)
    label[tri]=np.broadcast_to(lab[:,None],tri.shape)
    names=np.array([m.glb.json['nodes'][i]['name'] for i in m.joints]);dom=names[p['joints'][np.arange(len(pos)),p['weights'].argmax(1)]]
    ax=Model(Glb(AXE));ap,at=ax.skinned_positions(ax.world({}))[0]
    # Include face interiors and the haft. The contact grip itself is intentional.
    av=np.vstack([ap,ap[at].mean(1),.5*(ap[at[:,0]]+ap[at[:,2]])]);av=np.unique(av.round(6),axis=0)
    av=np.c_[av,np.ones(len(av))]
    cover={}
    for shell in [6,10]:
        faces=tri[lab==shell];pt=refpos[faces];n=normalize(np.cross(pt[:,1]-pt[:,0],pt[:,2]-pt[:,0]))
        radial=pt.mean(1)-[0,0,.03];radial[:,1]=0
        faces=faces[(n*radial).sum(1)>.006]
        leg=np.where(label==9)[0]
        depth,gap,_=signed(refpos[leg],refpos[faces])
        cover[shell]=(leg[(depth<-.002)&(gap<.045)&(-depth>gap*.85)],faces)
    # A closed hand around a rigid haft should maintain the same wrap on every sampled frame.
    right={d:np.array([n.startswith(f'B_R_Finger{d}') for n in dom]) for d in range(5)}
    body_faces=tri[~np.isin(lab,[0,1])]  # exclude the gripping hand and the open bracer rim
    # Retain handle points outside the gripping hand as well as both cutting edges.
    probe=av[(np.abs(av[:,1])>.07)|(np.linalg.norm(av[:,[0,2]],axis=1)>.03)]
    garment=tri[np.isin(lab,[6,10])]
    src_faces=tri[lab==9]
    res={}
    fps=float(os.environ.get('GATE_FPS',30))
    for clip in m.clips:
        dur=max(m.clip_times(clip));ts=np.linspace(0,dur,max(2,round(fps*dur)+1))
        stat={};wrap={d:[] for d in right};path=[]
        def record(key,value):
            if key not in stat or value>stat[key][0]:stat[key]=[round(float(value),5),round(float(t),4)]
        for t in ts:
            w=m.world(m.sample(clip,t));pts=m.skinned_positions(w)[0][0];socket=w[ix['Sword']]
            axe=(av@socket.T)[:,:3];path.append(axe[np.argmax(av[:,1])])
            record('axe_below_floor_cm',max(0,-axe[:,1].min())*100)
            test=(probe@socket.T)[:,:3];ft=pts[body_faces]
            # Broad phase reduces the blade-vs-surface query to just overlapping bounds.
            close=((ft.max(1)>=test.min(0)-.065)&(ft.min(1)<=test.max(0)+.065)).all(1)
            depth=np.zeros(1)
            if close.sum()>=8:
                v,gap,idx=signed(test,ft[close],12)
                depth=np.where((v<-.85*gap)&(gap<.055),-v,0)
            record('axe_body_inward_cm',depth.max()*100)
            visible=0.;normals=None
            for shell,(under,faces) in cover.items():
                sd,gap,_,inside=signed(pts[under],pts[faces],24,inside=True)
                pokes=np.where(inside&(sd>.98*gap)&(gap<.06),sd,0)
                record(f'skirt_{shell}_poke_cm',pokes.max()*100)
                for k in np.flatnonzero(pokes>max(visible,.0005)):
                    if normals is None:
                        normals=np.zeros_like(pts);a,b,c=pts[src_faces].transpose(1,0,2)
                        fn=np.cross(b-a,c-a)
                        for j in range(3):np.add.at(normals,src_faces[:,j],fn)
                        normals=normalize(normals)
                    vertex=under[k]
                    if exposed(pts[vertex],normals[vertex],pts[garment]):visible=max(visible,pokes[k])
            record('single_layer_open_ray_cm',visible*100)
            for k,mask in right.items():
                q=(np.c_[pts[mask],np.ones(mask.sum())]@np.linalg.inv(socket).T)[:,:3]
                q=q[np.abs(q[:,1])<.058];rad=np.linalg.norm(q[:,[0,2]],axis=1)
                record('finger_haft_inward_cm',max(0,.016-rad.min())*100)
                r=q[rad<.038];az=np.degrees(np.arctan2(r[:,2],r[:,0]));wrap[k].append(len(np.unique(np.floor(az/15)))*15)
            for side in 'RL':
                h=ix[f'B_{side}_Hand'];f=ix[f'B_{side}_Forearm']
                rel=R.from_matrix(w[f,:3,:3]).inv()*R.from_matrix(w[h,:3,:3])
                record(f'wrist_{side}_degrees',np.rad2deg((R.from_quat(m.rest[h][1]).inv()*rel).magnitude()))
            for side,lb in [('R',3),('L',17)]:
                record(f'boot_{side}_max_low_cm',pts[label==lb,1].min()*100)
            record('floor_abs_cm',abs(pts[:,1].min())*100)
        stat['minimum_finger_wrap_deg']={d:min(v) for d,v in wrap.items()}
        stat['axe_tip_xyz_m']=np.round(path,4).tolist()
        print(clip,{k:v for k,v in stat.items() if not k.startswith('axe_tip')},flush=True);res[clip]=stat
    save(MET/'contacts.json',res)
if __name__=='__main__':check()
