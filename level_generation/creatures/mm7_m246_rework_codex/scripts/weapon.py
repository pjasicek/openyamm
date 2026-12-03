"""Measure the attachment against real prop vertices in the held, struck and fallen poses."""
from common import *
def measure(path):
    rig=gg.Glb(path);tip,edge=tip_geometry()
    result={'sha256':sha(path),'tip_local':tip,'edge_vertex_local':edge,'sword_sha256':sha(SWORD)}
    for clip,anim,start,end in rig.clips():
        t=np.unique(np.r_[np.linspace(start,end,481),1.1 if clip=='Attack' else start])
        w=world_at(rig,clip,t);h=w[:,rig.names['B_R_Hand']];s=w[:,rig.names['Sword']];local=np.linalg.solve(h,s)
        row={'hand_relative_matrix_span':np.max(np.ptp(local,axis=0)),'grip_distance_m':np.linalg.norm(local[:,:3,3],axis=1)[[0,-1]],
             'socket_scale_range':[np.linalg.norm(s[:,:3,0],axis=1).min(),np.linalg.norm(s[:,:3,0],axis=1).max()]}
        if clip=='Attack':
            for n,p in [('tip',tip),('edge',edge)]:
                window=np.array([1.05,1.075,1.1,1.125,1.15])
                ss=world_at(rig,clip,(window[:,None]+np.array([-.0005,0,.0005])).flatten())[:,rig.names['Sword']].reshape(-1,3,4,4)
                xyz=ss[:,:,:3,3]+ss[:,:,:3,:3]@p
                vel=(xyz[:,2]-xyz[:,0])/.001
                row[n]=[dict(t=x,xyz=q,velocity_m_s=v,speed_m_s=np.linalg.norm(v),edge_lead=float(unit(v)@unit(axis))) for x,q,v,axis in zip(window,xyz[:,1],vel,ss[:,1,:3,0])]
        result[clip]=row
    return result
if __name__=='__main__':
    side=sys.argv[1];save(ROOT/'review'/side/'weapon.json',measure(BODY if side=='before' else EXPORT))
