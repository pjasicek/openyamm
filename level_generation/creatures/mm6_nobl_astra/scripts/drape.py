"""Lay the apron down over the leading thigh, in its sagittal plane."""
from skeleton import *
from scipy.ndimage import gaussian_filter1d
legTri=T[(T[:,0]<s['panels'][0])&(T[:,0]>=s['chest'][-2][0])&(V[T[:,0],2]>370)]
def support(v,row):
    # Project onto the triangles in x,z and find the foremost supporting point.
    a,b,c=v[legTri].transpose(1,0,2)
    u,w=b-a,c-a
    det=u[:,0]*w[:,2]-u[:,2]*w[:,0]
    det=np.where(abs(det)<1e-5,1e-6,det)
    delta=row[:,None]-a
    f=(delta[:,:,0]*w[:,2]-delta[:,:,2]*w[:,0])/det
    g=(u[:,0]*delta[:,:,2]-u[:,2]*delta[:,:,0])/det
    return np.where((f>=0)&(g>=0)&(f+g<=1),-delta[:,:,1]+u[:,1]*f+w[:,1]*g,1000).min(1)
def drape(x,r,loop):
    knee=np.stack([x[:,ids[p+'Calf']] for p,_,_ in sides],1)
    local=(knee-x[:,0,None])@r[:,0]
    angles=np.arctan2(-local[:,:,1],-local[:,:,2])
    gain=ease((abs(local[:,:,0])-158)/80)
    pitch=np.clip((angles*(1-.19*gain)).max(1),0,1.20)
    Q=turn(0,-np.degrees(pitch)*.9)
    roll=r[:,0]@Q
    k=ids['Hook']
    x[:,k]=x[:,0]+mv(r[:,0],heads[k]-heads[0]+pitch[:,None]*[0,-31,0])
    r[:,k]=r[:,0]
    z=np.sin(pitch*.9)*89
    for j in range(3):
        v=np.arange(s['panels'][0]+77+j*11,s['panels'][0]+88+j*11)
        row=V[v]-heads[0]
        width=[0,37,77][j]
        row[:,0]*=1+2*width/np.ptp(row[:,0])
        coords=np.tile(row,(len(x),1,1))
        coords[:,:,2]-=z[:,None]
        if j==0:
            posed=[(skin(h,m)[:len(V)]-h[0])@q for h,m,q in zip(x,r,roll)]
        clearance=np.array([support(mesh,line).min() for mesh,line in zip(posed,coords)])
        delta=np.clip(clearance,-130,[77,91,151][j])-[21,39,26][j]
        smoothed=gaussian_filter1d(delta[:-1] if loop else delta,.72,mode='wrap' if loop else 'nearest')
        if loop:smoothed=np.r_[smoothed,smoothed[0]]
        delta=np.clip(smoothed,delta-16,delta+3)
        if not loop:
            delta[[0,-1]]=np.clip(clearance[[0,-1]],-130,[77,91,151][j])-[21,39,26][j]
        if j:delta=np.minimum(delta,prev+39)
        if j==2:delta+=ease((abs(local[:,:,0]).max(1)-243)/47)*10
        prev=delta
        for part,sign,_ in sides:
            n=ids[part+'Panel'+str(j)]
            r[:,n]=roll
            d=np.column_stack((sign*np.full(len(x),width),delta,-z))
            x[:,n]=x[:,0]+mv(roll,heads[n]-heads[0]+d)
