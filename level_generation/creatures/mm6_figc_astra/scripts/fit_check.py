"""Half-frame continuity, strain and oriented area on both shoulders."""
from steel import *
from bind import lib
from collections import Counter
import json
ts=np.ascontiguousarray(np.vstack([T,ref['Shield_f']+len(V),ref['Axe_f']+len(V)+len(ref['Shield'])]),np.int32)
lab=np.r_[tags.astype('<U16'),np.repeat(props,[len(ref[k+'_f']) for k in props])]
plate=(T.min(1)>=4975)&(T.max(1)<5223)
lab[np.flatnonzero(plate)]='Plate'
from contact_zone import surfaces
p,c=surfaces(T)
# Mail may meet the padding but cannot emerge through the steel or gold.
p&=~np.isin(T,np.array([side[2] for side in sides_data])).all(1)
pad=np.zeros(len(ts)-len(T),bool)
a,b=np.r_[p,pad],np.r_[c,pad]
def hits(q):
    q=np.ascontiguousarray(q,np.float64)
    buf=np.empty((4000,2),np.int32)
    n=lib(len(ts),q.ctypes.data,ts.ctypes.data,len(T),len(T)+len(ref['Shield_f']),buf.ctypes.data,len(buf))
    assert n>=0
    i,j=buf[:n].T
    return buf[:n][~((a[i]&b[j])|(a[j]&b[i]))]
def check(k):
    z=np.load(out/'motion.npz')
    q=np.load(out/f'{k}_skin.npy',mmap_mode='r')
    v=q[:,:len(V)]
    r=z[k+'R']
    record={}
    for s,side in enumerate(sides_data):
        sign=1-2*s
        # Include the cap, armhole and torso rails, the whole plate and first four sleeve bands.
        region=zone&(V[T,0].mean(1)*sign>0)
        region&=(tags!='Sleeve')|np.isin(T,side[1][:4]).any(1)|np.isin(T,side[0]).any(1)
        tri=T[region]
        def normals(x):
            a,b,c=x[:,tri].transpose(2,0,1,3)
            return np.cross(b-a,c-a)
        n=normals(V[None])[0]
        rot=W[tri].mean(1)@r.reshape(len(r),len(names),9)
        predicted=mv(rot.reshape(len(r),len(tri),3,3),n)
        actual=normals(v)
        orientation=np.sum(actual*predicted,axis=2)/mag(n)**2
        e=np.unique(np.sort(np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1),axis=0)
        i,j=e.T
        stretch=mag(v[:,i]-v[:,j])/mag(V[i]-V[j])
        record['LR'[s]]=dict(edges=len(i),p99_max=float(np.quantile(stretch,.99,axis=1).max()),
            peak=float(stretch.max()),min_area_ratio=float((mag(actual)/mag(n)).min()),
            min_oriented=float(orientation.min()),flipped=int((orientation<=0).sum()))
    at={}
    for i,points in enumerate(q):
        pairs=hits(points)
        if len(pairs):at[i]=list(map(list,lab[pairs]))
    results=Counter(tuple(sorted(pair)) for pairs in at.values() for pair in pairs)
    print(k,[(round(g['p99_max'],3),round(g['min_oriented'],3)) for g in record.values()],
          len(at),results,flush=True)
    return dict(frames=len(q),sides=record,contacts=at)
if __name__=='__main__':
    from multiprocessing import get_context
    with get_context('fork').Pool(5) as pool:
        report=dict(zip(roles,pool.map(check,roles)))
    (P/'review/s8/fit.json').write_text(json.dumps(report,indent=2))
    assert all(g['p99_max']<=1.7 and g['min_oriented']>0 and g['min_area_ratio']>.05
               for data in report.values() for g in data['sides'].values())
    assert not any(d['contacts'] for d in report.values())
