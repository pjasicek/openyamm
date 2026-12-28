"""Check the actual triangulated section of the lock at the worst resting frame."""
from contacts import *
from boards import cap
surface=group(head+' Throat Wrap')[1]
idx=np.flatnonzero(sel('Hair')).reshape(11,12,6)
lo,hi=idx[8,6:8]
mask=np.isin(faces,np.r_[lo,hi]).all(1)
tri=faces[mask]
assert len(tri)==12
a=np.stack((tri,np.roll(tri,1,1)),axis=2)
edges=a[np.isin(a[:,:,0],lo)!=np.isin(a[:,:,1],lo)].reshape(12,2,2)
t,skin,q,w=motion('Standing')
for i in [0,57]:
    x=skin(i)
    p=x[edges].mean(2)
    u=np.linspace(0,1,41)
    cut=(p[:,0,None,:]*(1-u[:,None])+p[:,1,None,:]*u[:,None]).reshape(-1,3)
    d,face=fast.nearest(cut,x,surface,.2)
    # A distance is 1-Lipschitz. Half the sampling step bounds the error.
    step=np.linalg.norm(p[:,1]-p[:,0],axis=1).max()/40
    print(i,len(cut),'samples, min clearance %.3f mm, lower bound %.3f mm'%(1000*d.min(),1000*(d.min()-step/2)))
rows=[]
for az,el in [(90,0),(130,21),(180,6),(0,52)]:
    row=[]
    for c,i in [('Standing',57),('Sprint',7),('Running',10),('Attack',21),('Fidget',56)]:
        t,skin,q,w=motion(c)
        x=skin(i)
        at=(x[sel('Hair')].mean(0)+q['B_Head'][i])*.5
        row.append(cap(pic(x,az,el,at,.56,480),f'{c} {i}     {az}° / {el}°'))
    rows.append(row)
tile(rows,'nape')
