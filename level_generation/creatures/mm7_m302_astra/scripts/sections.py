"""Minimum diameter from the two in-plane principal axes, also halfway between sections."""
from draw import *
_,bind,*_=asset(model)
def width(p):
    rows=p.reshape(-1,11,3)[:12]
    mid=(rows[:-1]+rows[1:])*.5
    a=np.vstack([rows,mid])
    return np.linalg.svd(a-a.mean(1,keepdims=True),compute_uv=False)[:,1]
for a in g.j['animations']:
    c=a['name']
    t,m=g.world(c)
    vs=np.array([frame(c,x/t[-1])[0] for x in t])
    for s in 'RL':
        mask=np.flatnonzero(parts==s+'sleeve')
        if g.j.get('images'):
            _,first=np.unique(np.load(W/'indices.npy')[mask],return_index=True)
            mask=mask[first]
        rest=width(bind[mask])
        ratios=np.array([width(v[mask]) for v in vs])/rest
        key,i=np.unravel_index(ratios.argmin(),ratios.shape)
        print(c,s,len(t),round(ratios.min(),5),'key',key,'section',i,'rings',round(ratios[:,:12].min(),5))
        if c=='Attack' and s=='R':
            print('k18-22',ratios[18:23].min(1).round(5))
            q=m['B_R_ForearmTwist'][20,:3,:3].T@m['B_R_Hand'][20,:3,:3]
            print('impact wrist',np.degrees(Rot.from_matrix(q).magnitude()))
        assert ratios.min()>=.8
    if c=='Hit':
        print('left ankle heights mm',(1000*m['B_L_Foot'][:,1,3]).round(1))
        print('chest pitch',np.degrees(np.arcsin(m['B_Spine2'][:,2,1])).round(1))
