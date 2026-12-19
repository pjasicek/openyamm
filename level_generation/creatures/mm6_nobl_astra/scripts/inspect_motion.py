from motion import *
from photos import photo,background,sheet
from review import label
from PIL import Image
def modelpose(x,r,v=None):
    if v is None:v=skin(x,r)
    N=bindNormals
    matrices=np.einsum('nk,nkij->nij',wg,r[idx])
    normals=mv(matrices[T],N)
    b=r[ids['Sword']]@socket
    return dict(v=v,tri=faces,n=np.concatenate((normals,blade['n']@b.T)),tone=np.r_[surface['tone'],blade['tone']])
def path(x,r,t):
    hand=x[:,ids['R Hand']]
    S=r[:,ids['Sword']]@socket
    tip=x[:,ids['Sword']]+785*S[:,:,1]
    edge=S[:,:,0]
    flat=S[:,:,2]
    v=np.gradient(tip,t,axis=0)/1000
    slap=np.rad2deg(np.arctan2(abs(dot(flat,v)),dot(edge,v)))
    twist=x[:,ids['L UpperArm']]-x[:,ids['R UpperArm']]
    yaw=np.rad2deg(np.unwrap(np.arctan2(twist[:,1],twist[:,0])))
    print('twist, dip, hand, tip',np.ptp(yaw),np.ptp(x[:,0,2]),np.max(length(np.diff(hand,axis=0))/np.diff(t))/1000,np.max(length(np.diff(tip,axis=0))/np.diff(t))/1000)
    for i in np.flatnonzero((t>.4)&(t<.77)):
        print(round(t[i],3),round(yaw[i]),hand[i].round().astype(int),tip[i].round().astype(int),round(length(v[i]),1),round(slap[i],1))
def review(role):
    if 'make' in sys.argv:
        t,x,r=solve(role)
        np.savez(W/f'{role}.npz',t=t,x=x,r=r)
    a=np.load(W/f'{role}.npz')
    t,x,r=a['t'],a['x'],a['r']
    if 'half' in sys.argv:
        from between import half
        t,x,r=half(t,x,r)
    if role=='Attack':path(x,r,t)
    contacts={}
    images=[]
    for i,h in enumerate(t):
        v=skin(x[i],r[i])
        hits=pairs(v)
        for key in set(map(tuple,labels[hits])):
            contacts.setdefault(key,[]).append(i)
        if 'pics' in sys.argv and i in ([0,7,12,15,16,17,18,19,20,22,25,27] if role=='Attack' else np.linspace(0,len(t)-1,12).round().astype(int)):
            obj=modelpose(x[i],r[i],v)
            for view in (0,-90):
                im=photo(obj,view,328,258,(0,-330,885),2240,4900,elevation=7.15)[0]
                images.append(label(background(im),'%.3f s'%h))
    for k,j in sorted(contacts.items()):print('/'.join(k),*j[:20])
    if images:sheet(images,4).save(W/f'{role}.png')
if __name__=='__main__':review(sys.argv[1])
