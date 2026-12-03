"""Keep the cowl, lining and skull on their own native atlas islands at the two far distances."""
from far_geometry import read,write
from hands import components
from review1_paint import reproject
from common import np

def surfaces(a,f):
    v=a['POSITION'];labels=components(v,f);result={}
    for k in np.unique(labels):
        points=v[labels==k];size=np.ptp(points,axis=0)
        if points[:,1].max()<1.73:continue
        if size[0]>.4 and points[:,1].min()<1.25:key='cowl'
        elif .10<size[0]<.20 and size[1]>.12 and points[:,1].mean()>1.62:key='skull'
        elif .20<size[0]<.33 and size[1]>.24 and points[:,1].mean()>1.58:key='lining'
        else:continue
        assert key not in result
        result[key]=labels[f[:,0]]==k
    assert set(result)=={'cowl','lining','skull'},result.keys()
    return result

def restore(g,rollback,mi):
    pr,a,f=read(g,g.json['meshes'][mi]);_,old,of=read(rollback,rollback.json['meshes'][mi])
    here,prior=surfaces(a,f),surfaces(old,of)
    uv=a['TEXCOORD_0'][f].copy()
    for part in ('cowl','lining','skull'):
        sel=here[part]&(a['POSITION'][f,1].mean(1)>1.5)
        uv[sel]=reproject(a,f[sel],old,of[prior[part]]).reshape(-1,3,2)
    retain=~here['skull'] if mi%4==3 else np.ones(len(f),bool)
    native=of[prior['skull']] if mi%4==3 else of[:0]
    values={}
    for name in a:
        first=uv[retain].reshape(-1,2) if name=='TEXCOORD_0' else a[name][f[retain].ravel()]
        values[name]=np.concatenate([first,old[name][native.ravel()]])
    _,keep,idx=np.unique(np.concatenate(list(values.values()),axis=1),axis=0,return_index=True,return_inverse=True)
    for name,raw in values.items():pr['attributes'][name]=write(g,pr['attributes'][name],raw[keep])
    pr['indices']=write(g,pr['indices'],idx.reshape(-1,1))
    return len(native)-int((~retain).sum())
