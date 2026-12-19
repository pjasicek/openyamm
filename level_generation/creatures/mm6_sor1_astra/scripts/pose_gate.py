"""Sample the GLB against each baked action and the staff head socket."""
from review4 import *

def validate():
    vertices=cKDTree(V)
    ids=[vertices.query(p['positions']@C.T*1000)[1] for p in m.primitives]
    assert len(np.unique(np.concatenate(ids)))==len(V)
    report={}
    for role,(_,frames) in clips.items():
        samples=load_clip(role)
        times=m.clip_times(role)
        assert len(samples)==len(times)==frames*2+1
        assert np.allclose(times,np.arange(len(samples))/60)
        errors=[]
        collar_error=[]
        for g,t in zip(samples,times):
            world=m.world(m.sample(role,t))
            palette=world[m.joints]@m.inverse_binds
            points=V[np.array(s['collar'])[[0,7]][:,[0,-1]].flatten()]@C*.001
            collar_error.append(np.linalg.norm(apply(palette[index['Collar']],points)-
                                               apply(palette[index['Spine3']],points),axis=1).max()*1000)
            pts=skinning(g)
            err=max(np.max(np.linalg.norm(pos@C.T*1000-pts[ix],axis=1)) for (pos,_),ix in zip(m.skinned_positions(world),ids))
            gem=apply(world[pole],np.array([0,.675,0]))
            assert np.linalg.norm(gem-world[index['Socket_Staff_Head'],:3,3])<1e-5
            errors.append([err,np.linalg.norm(gem@C.T*1000-anchor(g,'Socket_Staff_Head'))])
        print(role,'max mm',np.max(errors,0),flush=True)
        assert np.max(errors)<.04 and max(collar_error)<.001
        report[role]=dict(seconds=frames/30,keys=len(samples),max_error_mm=np.max(errors,0).tolist(),collar_relative_mm=max(collar_error))
    return report
