"""Stage 5. Retain the fitted actions and skin outside the upper shirt. Units below are mm."""
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
from motion import (work, roles, sides, props, ref, chest, d, mag, trans, mv, I, keys as original,
                    V as source,T as faces,tags as labels,W as weights,heads as pivots)
out=work/'s5'
P=work.parent
m=dict(np.load(work/'motion.npz'))
assert list(m['names'])==original and np.allclose(m['v'],source)
names=list(original)
parents=m['parent'].tolist()
heads=list(pivots)
# The extra sliding root has no role on a continuous shirt.
names[names.index('B_R_Shoulder')]='B_R_Deltoid'
V=source.copy()
W=np.pad(weights,((0,0),(0,16)))
remove=((labels=='Mail')&(faces.min(1)>4370))
for a in d['regions']:
    remove|=np.isin(faces,a[:12]).all(1)
assert remove.sum()==44
keep=np.flatnonzero(~remove)
links=[]
sides_data=[]
def blend(ids,bones,factors):
    ids=np.atleast_1d(ids)
    W[ids]=0
    for bone,t in zip(bones,factors):
        W[ids,names.index(bone)]+=t

def joint(s,b):
    # Sections travel from the side seam up over the deltoid and down to the cuff.
    sign=1-2*s
    mirror=np.array([sign,1,1])
    rings=d['regions'][s][:96].reshape(8,12)
    inner=4923+s*10+np.array([1,2,3,4,5,6,7,8,9,0] if not s else [1,0,9,8,7,6,5,4,3,2])
    root=4371+6+12*s
    seam=root+np.array([144,144+sign,168+sign,192+sign,216+sign,216,216-sign,192-sign,168-sign,144-sign])
    assert np.abs((V[seam]-V[inner])[:,0]-sign*5).max()<.01
    # Broaden the narrow slot in the tabard. Its turned edge still sits outside the shirt.
    outer=np.array([[146,4,1461],[139,58,1437],[141,96,1350],[152,78,1282],[163,43,1238],
                    [166,5,1211],[163,-33,1238],[152,-68,1282],[141,-86,1350],[139,-50,1437]],float)
    for row in [3,4,5,6,7,8,9]:
        for i in range(-3,4):
            j=root+24*row+i*sign
            q=abs(i)
            if row<=5:
                if row==3 and q<=2: V[j,2]+=[10,9,4][q]
                if row==4 and q<=2: V[j,2]+=[27,22,6][q]
                if row==5 and q<=1:
                    V[j]=mirror*(outer[i]+[0,-np.sign(i)*3,3 if i==0 else 6])
                if q==2:
                    V[j]=mirror*np.array([[103,4+62*np.sign(i),1454],[119,4+78*np.sign(i),1440],[126,4+89*np.sign(i),1420]][row-3])
                if q==3 and row==5:V[j]=mirror*[103,4+111*np.sign(i),1390]
            elif row==6 and q==2:V[j]=mirror*[128,4+90*np.sign(i),1414]
            elif row==6 and q==3:V[j]=mirror*[106,4+111*np.sign(i),1383]
            elif q>=2:
                V[j,1]+=np.sign(i)*({6:15,7:28,8:15,9:7}[row])*(1 if q==2 else .85)
                if q==2 and row==7:V[j,2]+=16
    V[seam]=outer*mirror
    V[inner]=(outer+[6,0,0])*mirror
    # Top, sides and underside of each bent loop. The short reverse turn below the arm
    # provides fabric to unfold as the hand rises.
    profiles=[
        [(207,0,1473),(201,54,1458),(191,91,1416),(184,101,1360),(178,84,1296),(177,49,1262),(176,0,1253)],
        [(260,0,1448),(254,52,1436),(242,87,1397),(225,98,1351),(205,83,1320),(194,48,1297),(194,0,1290)],
        [(302,0,1393),(292,46,1387),(270,81,1367),(244,91,1329),(225,74,1292),(209,40,1268),(207,0,1258)]]
    for j,profile in enumerate(profiles):
        for i in range(-5,7):
            x,y,z=profile[abs(i)]
            V[rings[j,i]]=mirror*[x,6+3*j+np.sign(i)*y,z]
    # Match the two loop perimeters monotonically. Split the two broad side facets
    # with the two old internal armhole vertices.
    angles=np.array([0,1.25,2.9,4.15,5.15,6,6.85,7.85,9.1,10.75,12])
    start=len(links)
    i=j=0
    while i<10 or j<12:
        a,c=inner[i%10],rings[0,j%12]
        if i<10 and (j==12 or angles[i+1]<j+1):
            i+=1
            tri=[a,c,inner[i%10]]
        else:
            j+=1
            tri=[a,c,rings[0,j%12]]
        if s:tri.reverse()
        links.append(tri)
    for h,idx in enumerate([root+168,root+192]):
        k=max(range(start,start+22),key=lambda j: np.mean(V[links[j],1])*(1-2*h))
        a,c,e=links[k]
        V[idx]=V[[a,c,e]].mean(0)+[0,3-6*h,0]
        links[k]=[a,c,idx]
        links.extend([[c,e,idx],[e,a,idx]])
    # Weighted bend controls. Clavicle, spine and upper arm contribute directly.
    clav=b+'Clavicle'
    arm=b+'UpperArm'
    plate=b+'Plate'
    def add(name,j):
        if name not in names:
            names.append(name)
            parents.append(names.index(arm))
            heads.append(V[rings[j]].mean(0))
        return name
    controls=[(plate,add(b+'Deltoid',0)),(add(b+'Cap',1),add(b+'Axilla',1)),
              (add(b+'Biceps',2),add(b+'Triceps',2))]
    for j in [3,4,5]:
        for i in range(-2,3):
            idx=root+j*24+i*sign
            t=(j-2)*(.30 if abs(i)<2 else .13)
            blend(idx,[chest,clav],[1-t,t])
    for h,idx in enumerate(inner):
        t=[.94,.88,.69,.52,.45,.4,.45,.52,.69,.88][h]
        for k in (seam[h],idx):
            blend(k,[chest,clav],[1-t,t])
    # Let the chest take a little of the pull before it reaches the side seam.
    for i in [-1,1]:
        for row,t in [(5,.55),(6,.55),(7,.48),(8,.37),(9,.32)]:
            k=root+row*24+2*i
            blend(k,[chest,clav],[1-t,t])
            k+=i
            blend(k,[chest,clav],[1-t*.45,t*.45])
    for j,ring in enumerate(rings[:3]):
        q=.5+.5*np.cos(np.arange(12)*np.pi/6)
        u=[.01,.035,.065][j]
        c=[.15,.06,.02][j]
        blend(ring,[*controls[j],clav,arm],[q*(1-u-c),(1-q)*(1-u-c),c,u])
    for idx in [root+168,root+192]:
        k=next(i for i in links[start:] if idx in i)
        W[idx]=np.mean(W[[i for i in k if i!=idx]],axis=0)
        simplify(idx)
    # The arch follows the same bend as the shirt. Its inner rail follows the collar.
    grid=np.zeros((7,12),int)
    under=np.zeros((5,8),int)
    n=4975+s*124
    for j in range(7):
        for k in range(12):
            grid[j,k]=n
            n+=1
            if j in [0,2,4,5,6] and k in [0,1,2,4,6,8,10,11]:
                under[[0,2,4,5,6].index(j),[0,1,2,4,6,8,10,11].index(k)]=n
                n+=1
    arc=np.array([-3,-2.65,-2.09,-1.5,-.9,-.3,.3,.9,1.5,2.09,2.65,3])
    def section(row,t):
        i=int(np.floor(t))
        if row<0:
            t=t%12
            i=np.searchsorted(angles,t,side='right')-1
            return inner[i],inner[(i+1)%10],(t-angles[i])/(angles[i+1]-angles[i])
        return rings[row,i],rings[row,i+1],t-i
    def point(v,r,t,offset):
        x=int(np.floor(r))
        a,c,u=section(x,t)
        e,f,w=section(x+1,t)
        fac=np.array([(1-u)*(1-r+x),u*(1-r+x),(1-w)*(r-x),w*(r-x)])
        ids=[a,c,e,f]
        profile=np.sin(t*np.pi/6)
        crown=np.cos(t*np.pi/6)
        slope=np.interp(r,[-1,0,1,2,3],[-.18,.1,.56,.88,.94])
        norm=mirror*[slope*crown,profile,np.sqrt(1-slope*slope)*crown]
        # Fit a smooth metal arch to the bent shirt instead of copying its facets.
        def curve(values):
            return np.interp(r,[-1,0,1,2],values)
        x=curve([142,199,258,308])-curve([0,13,31,53])*(1-crown)
        y=curve([4,6,9,12])+curve([100,109,108,102])*profile
        z=curve([1353,1355,1352,1342])+curve([117,129,106,58])*crown
        offset-=np.interp(r,[-1,-.81,-.22,1.14,1.98],[10,4,0,1.5,4])
        if r<-.9:
            offset+=7.8*crown**6
            # The rim turns inward to sit on the bib at each corner.
            x-=6*abs(profile)**4
            if abs(t)>2 and abs(t)<2.9:
                z-=5
        V[v]=mirror*[x,y,z]+offset*norm
        W[v]=fac@W[ids]
        simplify(v)
    for j,r in enumerate([-.998,-.81,-.22,.47,1.14,1.71,1.98]):
        for i,t in enumerate(arc):
            v=grid[j,i]
            point(v,r,t,10+8*(r+1)/3-1.0*(j==0)*np.cos(t*np.pi/6)**4)
            if v+1 in under:
                h=np.argwhere(under==v+1)[0,1]
                point(v+1,r,6*h/7-3,4+7*(r+1)/3+1.5*(j==0))
                V[v+1,0]+=sign*(2 if j==0 else -2 if j==6 else 0)
    # Turn down the crown towards the nape and clear the moving fold above the biceps.
    V[grid[0,5:7],2]-=[1.25,2.95]
    V[under[0,3:5],2]-=[.25,1.3]
    V[under[1,:2],1]-=3.0
    V[grid[2,:3],1]-=2.5
    sides_data.append((inner,rings,grid,under,seam,controls,root))

def simplify(i):
    W[i,np.argsort(-W[i])[4:]]=0
    W[i]/=W[i].sum()

for s,b in enumerate(sides):joint(s,b)
T=np.vstack([faces[keep],links]).astype('i')
tags=np.r_[labels[keep],np.repeat('Sleeve',len(links))]
W=W[:,:len(names)]
heads=np.array(heads)
assert len(T)<=12000 and np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
edges=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]])
assert len(np.unique(edges,axis=0))==len(edges)
assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
assert len(np.unique(T))==len(V)

# The spring fit uses the steel arch. Shape the soft lining against the fitted
# mail separately so pulling in the hem cannot pull the sleeve back out.
arch=V.copy(),W.copy()
def lining(s,side):
    inner,rings,g,u,seam,*_=side
    def line(i,a,b,t,offset):
        V[i]=(1-t)*V[a]+t*V[b]+offset
        W[i]=(1-t)*W[a]+t*W[b]
        simplify(i)
    for j,t in enumerate([-3,-2,-1,-.38,0,1,2,3]):
        h=int(np.floor(t))
        rad=t*np.pi/6
        normal=np.array([0,np.sin(rad),np.cos(rad)])
        for k,r in [(1,0),(2,1),(4,2)]:
            if k in (1,2) and j not in (0,7):continue
            offset=-1.25*normal
            if k==4:offset+=np.array([-1.0*(1-2*s)*np.cos(rad),0,0])
            line(u[k,j],rings[r,h],rings[r,h+1],t-h,offset)
        if j in (0,7):
            line(u[3,j],rings[1,h],rings[2,h],.67,-1.7*normal)
    for j,t in enumerate([-2,-1.86,-1,-.40,0,1,1.91,2]):
        h=int(np.floor(t))
        a=t*np.pi/4
        line(u[0,j],seam[h],seam[h+1],t-h,np.array([1.5*(1-2*s),-.8*np.sin(a),-1.6*np.cos(a)]))
for s,side in enumerate(sides_data):lining(s,side)
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
def scaled(mat,t):
    return Rotation.from_rotvec(Rotation.from_matrix(mat).as_rotvec()*t).as_matrix()

def pose(k,targets=None):
    X,R=(m[k+'X']*1000,m[k+'R']) if targets is None else targets
    n=len(X)
    X=np.concatenate([X,np.zeros((n,len(names)-len(original),3))],1)
    R=np.concatenate([R,np.tile(I,(n,len(names)-len(original),1,1))],1)
    cx=names.index(chest)
    A=R[:,cx]
    base=X[:,cx]
    for s,b in enumerate(sides):
        inner,rings,grid,under,seam,controls,root=sides_data[s]
        side=np.array([1-2*s,1,1])
        def local(v):
            return mv(trans(A),v-base)+heads[cx]
        def put(name,mat,pivot,goal):
            j=names.index(name)
            R[:,j]=A@mat
            X[:,j]=base+mv(A,goal-heads[cx]+mv(mat,heads[j]-pivot))
        arm=names.index(b+'UpperArm')
        # Spread the arm roll over the mail rather than twisting it at the armhole.
        sleeve=names.index(b+'Sleeve3')
        current=trans(A)@R[:,sleeve]
        end=local(X[:,sleeve])
        delta=end-heads[sleeve]
        tilt=Rotation.from_matrix(current).as_rotvec()
        roll=np.array([.416*side[0],.035,-.909])
        twist=(tilt@roll)[:,None]*roll
        bend=tilt-twist
        for j,fraction in [(3,.44),(4,.20)]:
            jj=names.index(b+'Sleeve'+str(j))
            R[:,jj]=R[:,jj]@Rotation.from_rotvec(-fraction*twist).as_matrix()
        # As the upper arm rises the collar lifts and the side seam draws out.
        lift=np.clip((delta[:,2]+2)/155,0,1.1)
        draw=np.clip(-delta[:,1]/150,0,1)
        clav=b+'Clavicle'
        turn=Rotation.from_rotvec(np.column_stack([-.04*draw,-.105*lift*side[0],-.08*draw*side[0]])).as_matrix()
        pivot=heads[names.index(clav)]
        shift=np.column_stack([12*lift,-9*draw,24*lift])*side
        put(clav,turn,pivot,pivot+shift)
        for j,pair in enumerate(controls):
            center=V[rings[j]].mean(0)
            q=Rotation.from_rotvec(bend*[.14,.36,.71][j]+twist*[.04,.16,.34][j]).as_matrix()
            for h,name in enumerate(pair):
                point=V[rings[j,6*h]]
                goal=point+delta*np.array(([[.14,.16,.28],[.29,.34,.50],[.59,.66,.82]],
                                          [[.27,.20,.31],[.46,.39,.39],[.66,.61,.52]])[h][j])
                put(name,q,point,goal)
        from ease_mail import fit
        for start in range(0,n,12):
            fit(arch[0],T,arch[1],names,heads,X[start:start+12],R[start:start+12],s,b,sides_data[s])
    return X,R

def deform(X,R,ids):
    result=np.zeros((len(X),len(ids),3))
    for j,f in zip(idx[ids].T,weights[ids].T):
        ok=f>0
        h=j[ok]
        result[:,ok]+=(X[:,h]+mv(R[:,h],V[ids[ok]]-heads[h]))*f[ok,None]
    return result

zone=(tags=='Sleeve')|(tags=='Collar')|((T.min(1)>=4975)&(T.max(1)<5223))
zone|=(T.min(1)>=4371)&(T.max(1)<4943)&(V[T,2].min(1)>1180)
def save():
    data=dict(v=V,tri=T,weights=W,names=names,parent=parents,h=heads/1000,basis=np.concatenate([m['basis'],np.tile(I,(len(names)-len(original),1,1))]))
    changed=np.where((V!=source).any(1)|(W[:,:len(original)]!=m['weights']).any(1))[0]
    from multiprocessing import get_context
    with get_context('fork').Pool(5) as pool:
        fitted=pool.map(pose,roles)
    for k,(X,R) in zip(roles,fitted):
        data[k+'X']=X/1000
        data[k+'R']=R
        q=np.load(work/(k+'_skin.npy'))
        new=deform(X,R,np.arange(len(V)))
        fixed=np.max(abs(q[:,:len(V)]-new),axis=(0,2))<.001
        unexpected=np.setdiff1d(np.flatnonzero(~fixed),np.r_[changed,d['regions'][:,:72].ravel()])
        assert not len(unexpected),unexpected
        q[:,:len(V)]=new
        np.save(out/(k+'_skin.npy'),q)
    np.savez(out/'motion.npz',**data)
if __name__=='__main__':save()
