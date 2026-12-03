"""Rest the collapsed, face-up shroud on its broad side using the complete posed surface."""
from common import *
from scipy.spatial.transform import Rotation as R
from scipy.optimize import differential_evolution
def settle(g):
    m=Model(g);n={q['name']:i for i,q in enumerate(g.json['nodes'])}
    node=n['B_Pelvis']; pp=m.parent[node]
    w=m.world(m.sample('Dead',0));x=m.skinned_positions(w)[0][0]
    def normal(a):
        return R.from_euler('xz',a,degrees=True).as_matrix()[1]
    result=differential_evolution(lambda a:np.ptp(x@normal(a)),[(-23,23),(-52,52)],seed=18,tol=1e-8)
    tilt=R.from_euler('xz',result.x,degrees=True).as_rotvec()
    print('rest plane',result.x,'original',np.ptp(x[:,1]),'new',result.fun,flush=True)
    evidence=dict(rotation_degrees_xz=result.x.tolist(),before_m=float(np.ptp(x[:,1])),after_m=float(result.fun))
    for clip in ['Death','Dead']:
        a=g.json['animations'][m.clips[clip]]
        for k,kind in [('translation','VEC3'),('rotation','VEC4')]:
            channel=next(c for c in a['channels'] if c['target']==dict(node=node,path=k))
            sam=a['samplers'][channel['sampler']]
            ts=g.accessor(sam['input']).ravel();out=[]
            for t in ts:
                phase=float(t)/ts[-1];blend=1 if clip=='Dead' else np.clip((phase-.32)/.62,0,1)
                blend=blend**2*(3-2*blend);world=m.world(m.sample(clip,t))
                turn=R.from_rotvec(tilt*blend).as_matrix()
                if k=='rotation':
                    mat=world[pp,:3,:3].T@turn@world[node,:3,:3]
                    q=R.from_matrix(mat).as_quat()
                    if out and np.dot(q,out[-1])<0:q=-q
                    out.append(q)
                else:
                    origin=world[node,:3,3];pos=m.skinned_positions(world)[0][0]
                    height=((pos-origin)@turn[1]+origin[1]).min()
                    tr=np.linalg.solve(world[pp],world[node])[:3,3]
                    out.append(tr-np.linalg.solve(world[pp,:3,:3],[0,blend*height,0]))
            idx=sam['output'];acc=g.json['accessors'][idx];view=g.json['bufferViews'][acc['bufferView']]
            raw=np.asarray(out,dtype='<f4');off=view.get('byteOffset',0)+acc.get('byteOffset',0)
            assert raw.nbytes==view['byteLength']
            g.bin[off:off+raw.nbytes]=raw.tobytes();acc.update(min=raw.min(0).tolist(),max=raw.max(0).tolist())
    save('corpse-settle.json',evidence)
if __name__=='__main__':
    g=Glb(OUT);settle(g);g.write(Path(sys.argv[1]) if len(sys.argv)>1 else OUT)
