"""Check the real matching sword and body levels in every sampled pose."""
from runtime4 import *
from contacts import fn
result={}
for level,count in enumerate(levels,1):
    f=np.load(D/f'faces{count}.npy')
    ii=np.flatnonzero(f[:,0]>=0)
    body=f[ii]
    pr=blade.json['meshes'][level]['primitives'][0]
    B=blade.accessor(pr['indices']).astype(int).reshape(-1,3)
    verts=blade.accessor(pr['attributes']['POSITION'])*1000
    tri=np.ascontiguousarray(np.vstack((body,B+len(v))),'i')
    h=np.empty((10000,2),'i')
    status=dict(sword={},hem={},floor_delta_mm=0,keys=0)
    panel=np.isin(tags[ii],['Blue','Panel','Lining'])|((tags[ii]=='Binding')&(v[body,2].mean(1)<1000))
    delta=grip(level,f)-v
    kept=np.where((delta!=0).any(1))[0]
    status['glove_mm']=float(np.linalg.norm(delta,axis=1).max())
    for role in roles:
        pts=np.load(D/f'{role}_actual.npy')
        if len(kept):
            rot=np.einsum('ij,tijkl->tikl',weights[kept],data[role+'R'][:,idx[kept]])
            pts[:,kept]+=np.einsum('tijk,ik->tij',rot,delta[kept])
        prop=verts@trans(data[role+'R'][:,-1]@axes[-1])+data[role+'X'][:,-1,None]*1000
        floor=np.minimum(pts[:,np.unique(body),2].min(1),prop[:,:,2].min(1))
        ref=np.minimum(pts[:,:,2].min(1),np.load(W/f'{role}_prop.npy')[:,:,2].min(1))
        status['floor_delta_mm']=max(status['floor_delta_mm'],float(abs(floor-ref).max()))
        for k,(b,p) in enumerate(zip(pts,prop)):
            q=np.ascontiguousarray(np.vstack((b,p)),'d')
            n=fn(len(tri),q.ctypes.data,tri.ctypes.data,len(body),len(tri),h.ctypes.data,len(h))
            assert n>=0
            status['keys']+=1
            for i,j in h[:n]:
                if j>=len(body):name,detail='sword',tags[ii[i]]
                elif panel[i] or panel[j]:name,detail='hem',tags[ii[i]]+'/'+tags[ii[j]]
                else:continue
                entry=status[name].setdefault(role+' '+str(detail),[])
                if k not in entry:entry.append(k)
    print(level,status['keys'],status['floor_delta_mm'],[(k,len(vv)) for key in ('hem','sword') for k,vv in status[key].items()],flush=True)
    result[level]=status
(out/'sweep.json').write_text(json.dumps(result,indent=2))
assert all(d['keys']==690 and d['floor_delta_mm']<20 and not d['sword'] and not d['hem'] for d in result.values())
