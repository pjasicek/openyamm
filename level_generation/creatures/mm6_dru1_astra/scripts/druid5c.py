"""Broad proportion and expression changes in the peasant's neutral frame."""
from build5c import *
from form5c import cuirass,hair

def sculpt(points):
    x,y,z=points.T
    r=abs(x)
    chin=smooth((1504-z)/56)
    # Keep the eyelid and vermilion loops together. Taper only below the cheekbone.
    narrow=.043*chin*(.29+.71*smooth((r-20)/17))
    cheek=np.exp(-((r-45)/17)**2-((z-1510)/16)**2)*smooth((-y-34)/34)
    brow=smooth((z-1536)/9)*smooth((1572-z)/17)*smooth((46-r)/28)
    brow*=smooth((r-2)/11)*smooth((-y-32)/34)
    corner=smooth((r-3)/22)*np.exp(-((z-1466)/24)**2)
    fall=.048*np.minimum(z-1527,0)-2.55*brow-.92*corner
    return np.c_[x*(1-narrow)+np.sign(x)*.85*cheek,y-1.6*cheek,z+fall]

def normals(ids,n):
    # Inverse transpose of the local deformation keeps the original smooth normals.
    jac=np.stack([(sculpt(pv+u)-sculpt(pv-u))/.02 for u in .01*np.eye(3)],axis=1)
    return gltf(unit(np.linalg.solve(jac[ids],blender(n)[:,:,None])[:,:,0]))

def colour(l,which,item,src):
    if not which:return src
    _,a,ids,t,_=item
    side=len(src)
    q=np.dstack([a['TEXCOORD_0'][t]*side,np.ones(t.shape)])
    xyz=pv[ids[t]-offset]
    coords=np.stack([buffer(q,u,side,side) for u in xyz.transpose(2,0,1)],2)
    # Carry the correction into the same padding the donor uses at chart boundaries.
    ij=nd.distance_transform_edt(coords[:,:,2]==0,return_distances=False,return_indices=True)
    x,y,z=coords[tuple(ij)].transpose(2,0,1)
    r=abs(x)
    pix=src.astype(float)
    rr,gg,bb=pix.transpose(2,0,1)
    # Match the neck under the torc. Lift the midtones without flattening the pore texture.
    amount=smooth((z-1433)/50)
    near=smooth((rr-55)/105)*smooth((rr-bb-9)/43)
    tone=near[...,None]*((1-amount[...,None])*[5.,0,-6]+amount[...,None]*[12.,6,2])
    iris=smooth((6.3-np.hypot(r-30.4,z-1530.45))/1.2)*smooth((-y-78)/6)
    iris*=smooth((rr-17)/34)*smooth((160-rr)/45)
    brows=smooth((z-1538)/5)*smooth((1557-z)/7)*smooth((r-10)/6)*smooth((55-r)/9)
    brows*=smooth((176-rr)/69)
    lips=smooth((rr-gg-43)/30)*smooth((z-1452)/5)*smooth((1479-z)/6)*smooth((30-r)/7)
    lips*=smooth((gg-bb+18)/18)*smooth((123-gg)/31)
    out=pix+tone
    out*=1-.29*brows[...,None]
    out+=iris[...,None]*[-14,18,24]+lips[...,None]*[3,-4,4]
    # The covered forehead abutted white linen. Remove band spill from the very last texels.
    cover=smooth((z-1567.5)/2.8)*smooth((39-r)/10)
    if l:
        cover=np.maximum(cover,smooth((z-1560)/6)*smooth((59-r)/15))
        # On coarse charts the filtering footprint reaches beyond the last skin triangle.
        white=smooth((gg-180)/30) if l==1 else smooth((gg-158)/22)*smooth((bb-123)/22)
        cover=np.maximum(cover,white)
    out+=cover[...,None]*([226,158,116]-out)
    return np.clip(np.rint(out),0,255).astype('B')

def change(l,v,wt):
    v[offset:]=(sculpt(pv)-[0,0,1530.45])*.94+[0,-5,1547.4]
    rim=np.intersect1d(part('Face'),part('Neck'))
    v[rim,2]-=3.0
    v[1470:1486,2]-=3.0
    v[1470:1486,1]-=1.3
    cuirass(v)
    if l==1:
        # The large triangle above the belt spans the inward waist at this level.
        v[[1822,1852],1]+=[2.5,4.]
    hair(l,v,wt)
    return normals
