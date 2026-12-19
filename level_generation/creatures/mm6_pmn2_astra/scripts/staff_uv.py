"""Two shaft strips, a club strip, and two end-grain caps on the 256 by 1024 map."""
from inputs import *
d=np.load(work/'pole.npz')
v,t=d['v'],d['tri']
start=np.r_[np.arange(0,256,16),256,270,284,298]
row=np.repeat(np.arange(19),np.diff(start))
centre=np.array([v[row==r].mean(0) for r in range(19)])
width=[88,96,99,102,107,111,109,113,119,119,130,134,182,239,247,233,200]
uv=[]
for face in t:
    a,b=row[face].min(),row[face].max()
    if b==0 or a>=16:
        if b==0:q=(v[face,:2]-centre[0,:2])*[-1,1]+[23,709]
        else:q=(v[face,:2]-centre[16,:2])*[1.13,1.13]+[74,721]
    else:
        r=row[face]
        u=(face-start[r])/np.diff(start)[r]
        if np.ptp(u)>.5:u[u<.5]+=1
        if b<=6:x,y=58,4+(centre[r,2]-centre[0,2])
        elif b<=11:x,y=185,4+(centre[r,2]-centre[6,2])
        else:x,y=128,766+(v[face,2]-centre[11,2])*.98
        q=np.column_stack([x+(u-.5)*np.array(width)[r],y])
    uv.append(q)
uv=np.array(uv)/[256,1024]
assert uv.min()>0 and uv.max()<1 and np.linalg.det(uv[:,1:]-uv[:,:1]).min()>0
print('staff',np.linalg.det(uv[:,1:]-uv[:,:1]).sum()/2)
np.savez(work/'staff_uv.npz',uv=uv,which=np.arange(len(t)),positions=v[t]/1000)
