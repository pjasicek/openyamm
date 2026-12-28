"""Translate the rows of the mail in the pelvis frame. Millimetres in the sculpt."""
import numpy as np
columns=np.linspace(0,1,12)
rows=np.array([0.,.4,1.])
def name(i,j):return f'Skirt_{i}_{j:02d}'
def mail(t,f,r):
    a=1.44+t*(2*np.pi-2.88)
    s,c=np.sin(a),np.cos(a)
    x=s*(223+44*f+r)
    z=c*(170+8*f+r)-3
    y=872-f*(190-39*c+8*np.sin(7*a)+5*np.cos(11*a))
    return np.array([x,y,z])
def anchors():
    return {name(i,j):['B_Pelvis',(mail(t,f,0)*.001).tolist()] for i,f in enumerate(rows) for j,t in enumerate(columns)}
def weight(p):
    x,y,z=p
    t=np.clip((np.arctan2(-x/250,-(z+3)/175)+np.pi-1.44)/(2*np.pi-2.88),0,1)
    f=np.clip((872-y)/(872-mail(t,1,0)[1]),0,1)
    i=int(f>=.4)
    j=min(10,int(t*11))
    u=t*11-j
    v=(f-rows[i])/(rows[i+1]-rows[i])
    return {name(i+a,j+b):r*s for a,r in enumerate([1-v,v]) for b,s in enumerate([1-u,u]) if r*s>1e-8}
def solve(body,rest,p,r,t,role,gait):
    from scipy.ndimage import gaussian_filter1d
    keys=list(rest)
    at=keys.index(name(0,0))
    indices=np.arange(at,at+36)
    base=np.array(list(rest.values()))
    use=np.isin(body['parts'],['LegR','LegL','Barrel'])&(body['v'][:,1]>.435)&(body['v'][:,1]<.99)
    j,w=body['j'][use],body['w'][use]
    q=body['v'][use,None,:]-base[j]
    origin=base[indices].reshape(3,12,3)*1000
    target=np.tile(origin,(len(t),1,1,1))
    for k in range(len(t)):
        v=np.sum(((r[k,j]@q[...,None])[...,0]+p[k,j])*w[...,None],axis=1)
        x,y,z=(((v-p[k,0])@r[k,0]+base[0])*1000).T
        for sign in (-1,1):
            section=target[k,:,:6] if sign>0 else target[k,:,11:5:-1]
            section[0,:,0]=sign*np.array([215,212,182,142,61,15])
            section[0,:,2]=[21,-45,-87,-132,-168,-158]
            section[1,:,0]=sign*np.array([249,244,198,146,75,4])
            section[1,:,2]=[21,-42,-67,-110,-145,-101]
            section[1,5,1]=787
            for i,h in [(1,781),(2,658)]:
                band=np.maximum(abs(y-h)-[0,18,42][i],0)
                if i==1:
                    width=max(250,np.max(x*sign-band-np.maximum(z-39,0)*.79)+21)
                    section[i,:2,0]=sign*np.array([width,width-3])
                    section[i,2,0]=sign*(198+(width-250)*.8)
                    section[0,0,2]-=max(0,width-270)*.72
                if i==2:
                    width=max(249,np.max(x*sign-band-np.maximum(z-60,0)*.79))+24
                    section[i,:,0]=sign*width*np.array([1,1,.91,.68,.39,.11])
                    section[i,:,2]=[21,-38,-53,-69,-78,-52]
                for a in range(1,6):
                    d=np.maximum(abs(x-section[i,a,0])-([0,20,68][i] if a!=5 else 21),0)
                    bound=np.min(z+band*.97+1.4*d)
                    if i==2:
                        reach=max(0,-bound-78)
                        section[i,a,2]=min(section[i,a,2],bound-23-reach*.35)
                    elif a!=5:section[i,a,2]=min(section[i,a,2],bound-8)
                section[i,1,2]=section[i,2,2]*.69
                if i==2:
                    # Allow for the slant of the thigh under the two middle spans.
                    pull=np.clip((-min(section[i,:,2])-110)/95,0,1)
                    section[i,5,2]=min(section[i,5,2],section[i,4,2]+56)
                    section[1,2:,2]-=pull*np.array([22,21,28,38])
    if gait:
        target[:,2,:,1]+=np.array([9,23,37,42,42,40,40,42,42,37,23,9])
    def smooth(a):
        if not gait:return gaussian_filter1d(a,2.4,axis=0,mode='nearest')
        b=gaussian_filter1d(a[:-1],2.7,axis=0,mode='wrap')
        return np.concatenate([b,b[:1]])
    guard=target[0].copy()
    eased=smooth(target)
    target[:,:,:,0]=np.sign(target[:,:,:,0])*np.maximum(abs(eased[:,:,:,0]),abs(target[:,:,:,0])-7)
    target[:,:,:,2]=np.minimum(eased[:,:,:,2],target[:,:,:,2]+6)
    if gait:
        from scipy.ndimage import minimum_filter1d
        z=target[:-1,:,:,2]
        z[:]=minimum_filter1d(z,5,axis=0,mode='wrap')
        target=gaussian_filter1d(target[:-1],6.1 if role=='Sprint' else 4.65,axis=0,mode='wrap')
        target=np.concatenate([target,target[:1]])
        if role=='Walking':
            # Curl the tail inward below the seat as the trailing knee folds.
            curl=np.maximum(0,-target[:,2,:,2]-95)
            target[:,2,:,2]+=curl*0.26
            target[:,1,:,2]-=curl*0.045
        if role=='Sprint':
            target[:,1:,3:9,2]-=10
            target[:,1:,:2,0]+=7
            target[:,1:,-2:,0]-=7
        if role!='Walking':
            target[:,1,4:8,2]-=18
            target[:,2,4:8,2]-=24
    else:
        fade=np.minimum(t/.12,1)
        if role!='Death':fade=np.minimum(fade,(t[-1]-t)/.12)
        target=guard+(target-guard)*fade[:,None,None,None]
        target[:,2,5:7,2]+=11
        if role=='Attack':
            target[:,1,3:9,2]-=5*np.sin(np.pi*t/t[-1])[:,None]**2
    if role=='Death':
        # The lower rings fan out on impact. Leave the top tucked behind the belt.
        press=np.clip((t-.615)/.20,0,1)
        press=press**2*(3-2*press)
        for i in [1,2]:
            q=target[:,i]
            floor=(1.7-(p[:,None,0,1]*1000+(q[:,:,1]-840)*r[:,None,0,1,1]))/np.maximum(.3,r[:,None,0,1,2])
            a=press[:,None]*np.array([.02,.32,.82,1,1,1,1,1,1,.82,.32,.02])*(1 if i==2 else .935)
            q[:,:,2]+=(floor-q[:,:,2])*a
            q[:,:,0]*=1+.09*press[:,None]
    p[:,indices]=p[:,:1]+(target.reshape(len(t),-1,3)*.001-base[0])@r[:,0].transpose(0,2,1)
    r[:,indices]=r[:,:1]
