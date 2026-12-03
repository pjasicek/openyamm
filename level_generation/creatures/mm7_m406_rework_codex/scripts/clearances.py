"""Full sword and garment clearance at 48 Hz. Leg/cloth candidates are selected on the original connected pieces."""
from common import *
import json
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
sys.path.insert(0,str(SHARED))
from detached_parts_audit import closest_on_triangles
def signed(q,tri,k=12):
    a,b,c=tri.transpose(1,0,2); n=unit(np.cross(b-a,c-a)); ids=cKDTree(tri.mean(1)).query(q,k=k)[1]
    near,_=closest_on_triangles(np.repeat(q,k,axis=0),a[ids.ravel()],b[ids.ravel()],c[ids.ravel()])
    vec=q[:,None,:]-near.reshape(len(q),k,3); length=np.linalg.norm(vec,axis=2); ix=length.argmin(1); ix=(np.arange(len(q)),ix)
    return (vec[ix]*n[ids[ix]]).sum(1),length[ix],ids[ix]
def test(path):
    m=Model(Glb(path)); p=m.primitives[0]; tri=p['triangles']; rest=p['positions']; n=names(m.glb)
    _,inv=np.unique(rest.round(5),axis=0,return_inverse=True)
    ed=inv[tri][:,[0,1,1,2,2,0]].reshape(-1,2)
    _,comp=connected_components(coo_matrix((np.ones(len(ed)),ed.T),shape=(inv.max()+1,)*2),directed=False)
    label=comp[inv]; by_face=label[tri[:,0]]
    def pick(func): return next(i for i in np.unique(label) if func(rest[label==i]))
    trousers=pick(lambda P: P[:,1].min()<.005); tabard=pick(lambda P: P[:,1].min()<.72 and P[:,1].max()>1.35)
    right_hand=pick(lambda P: P[:,0].max()<-.32 and P[:,1].min()<.78)
    bodytri=tri[by_face!=right_hand]
    hem=tri[(by_face==tabard)&(rest[tri,1].mean(1)<.985)]; hemdir=unit(np.cross(rest[hem[:,1]]-rest[hem[:,0]],rest[hem[:,2]]-rest[hem[:,0]]))
    hem=hem[(np.abs(hemdir[:,2])>.42)&(hemdir[:,2]*rest[hem,2].mean(1)>0)]
    legs=np.where((label==trousers)&(rest[:,1]<.978)&(rest[:,1]>.58))[0]
    s0,d0,h0=signed(rest[legs],rest[hem]); legs=legs[(s0<-.001)&(d0<.12)]
    weapon=Model(Glb(SWORD)).primitives[0]; sw=weapon['positions']; swtri=weapon['triangles']
    sw=np.unique(np.vstack([sw,sw[swtri].mean(1),np.column_stack([np.zeros(160),np.linspace(-.15,.89,160),np.zeros(160)])]).round(5),axis=0)
    out={}
    for c in m.clips:
        dur=max(m.clip_times(c)); rep={'blade_depth_mm':0.,'hem_poke_mm':0.,'sword_floor_mm':10000.,'arm_p99':0.}
        for t in np.linspace(0,dur,int(np.ceil(dur*48))+1):
            w=m.world(m.sample(c,t)); posed=m.skinned_positions(w)[0][0]; M=w[n['Sword']]; q=sw@M[:3,:3].T+M[:3,3]
            s,d,which=signed(q,posed[bodytri])
            depth=np.max(np.where((s<0)&(-s>.9*d)&(d<.06),d,0))*1000
            if depth>rep['blade_depth_mm']+.02:
                worst=np.argmax(np.where((s<0)&(-s>.9*d)&(d<.06),d,0))
                rep['blade_rest']=sw[worst].round(3).tolist()
                rep['strike_body_rest']=rest[bodytri[which[worst]]].mean(0).round(3).tolist()
            s,d,i=signed(posed[legs],posed[hem]); through=(s>.002)&(s>.98*d)&(d<.14)
            # Ignore a point past the opposite hem panel's edge. Compare to the same rest-facing side.
            through&=(rest[legs,2]*rest[hem[i],2].mean(1)>0)
            for k,val in [('blade_depth_mm',depth),('hem_poke_mm',1000*np.max(np.where(through,s,0)))]:
                if val>rep[k]:
                    rep[k]=round(val,2);rep[k+'_s']=round(float(t),3)
                    if k=='hem_poke_mm':
                        worst=np.argmax(np.where(through,s,0))
                        rep['hem_rest']=rest[hem[i[worst]]].mean(0).round(3).tolist()
                        rep['leg_rest']=rest[legs[worst]].round(3).tolist()
            rep['sword_floor_mm']=min(rep['sword_floor_mm'],round(float(q[:,1].min()*1000),2))
        del rep['arm_p99'];out[c]=rep;print(path.name,c,rep,flush=True)
    return out
path=Path(sys.argv[1]) if len(sys.argv)>1 else EXPORT
result=test(path.resolve())
report = Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'review/gates'/('clearances_before.json' if path.resolve()==BODY else 'clearances.json')
report.write_text(json.dumps(result,indent=2))
