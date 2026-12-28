"""Project the five calibrated paintovers onto the locked corner maps. Cache the samples before grading."""
from bake import *
from scipy.ndimage import map_coordinates
from bvh import ss

def project(name):
    size,y,x,p,N,col,label,uv,f,idx=pixels(name)
    total=np.zeros(len(p))
    paint=np.zeros_like(col)
    for sheet,tiles in sets.items():
        im=np.asarray(Image.open(W/'s4'/(sheet+'_paint.png')).convert('RGB')).astype('f')
        h,w=im.shape[:2]
        assert h==w
        for k,(mask,c,span,az,el) in enumerate(tiles):
            if (name=='Arm') != (sheet=='hand' and k<2 or sheet=='oblique' and k>=2):continue
            basis=Rotation.from_euler('ZX',[az,el],degrees=True).as_matrix()[:,[0,2,1]]
            cosine=-N@basis[:,2]
            ix=np.flatnonzero((cosine>.07)&mask[f[:,0]][idx])
            if not len(ix):continue
            v=(p[ix]-c)@basis
            box=.5+v[:,:2]*[1,-1]/span
            edge=ss(.002,.055,.5-np.max(abs(box-.5),axis=1))
            keep=edge>0
            ix=ix[keep];box=box[keep];edge=edge[keep]
            if not len(ix):continue
            S=1280
            proj=np.ascontiguousarray((bind-c)@basis)
            proj[:,:2]=(.5+proj[:,:2]*[1,-1]/span)*S
            proj[:,2]+=32
            faces=tri[mask[tri].all(1)]
            ids=np.full((S,S),-1,'i4')
            bc=np.empty((S,S,2),'f4')
            z=np.zeros((S,S),'f4')
            raster(S,len(faces),*[arr.ctypes.data for arr in (faces,proj,ids,bc,z)],True)
            u,t=(box*S).astype(int).T
            dz=np.abs(1/np.maximum(z[t,u],1e-8)-32-v[keep,2])
            weight=(1-ss(.001,.006,dz))*edge*cosine[ix]**4
            coords=((box+[k%2,k//2])*h/2-.5).T[::-1]
            color=np.stack([map_coordinates(im[:,:,j],coords,order=1) for j in range(3)],axis=1)
            weight*=ss(-19,-5,color[:,0]-color[:,2])
            if sheet=='portrait':weight*=5*ss(1.46,1.53,p[ix,2])
            if sheet=='hand' and k>1:weight*=5
            if sheet=='oblique':
                weight*=1-ss(.03,.46,total[ix])
            paint[ix]+=weight[:,None]*color
            total[ix]+=weight
    paint/=np.maximum(1e-8,total[:,None])
    print(name,'projected',round((total>.003).mean(),5),flush=True)
    np.savez(W/'s4'/(name+'_samples.npz'),color=paint.astype('f'),confidence=total.astype('f'))
if __name__=='__main__':
    for name in ['Head','Body','Arm']:project(name)
