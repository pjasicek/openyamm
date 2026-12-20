"""Smooth the stitched yoke, cap and upper arm over the fixed palette. Solve all sides together."""
from shoulder6 import *
import ctypes as ct
from scipy.optimize import minimize
from scipy.sparse import coo_matrix
strain=ct.CDLL(str(D/'strain.so')).strain
strain.argtypes=[ct.c_int]*4+[ct.c_void_p]*6+[ct.c_double,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_void_p,ct.c_double,ct.c_void_p]
strain.restype=ct.c_double

def edges(f):
    return np.unique(np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1),axis=0)

def supports():
    target=original.copy()
    variable=np.zeros_like(target,bool)
    def setrow(i,parts):
        ids=[ix(k) for k in parts]
        target[i]=0
        target[i,ids]=np.array(list(parts.values()))/sum(parts.values())
        variable[i]=False
        variable[i,ids]=True
    # The coif joins the upper tabard at a narrow rolled edge. Keep its opening on the head.
    coif=np.unique(T[tags=='Coif'])
    rim=np.unique(T[np.isin(tags,['Binding','Rivet'])&(T.max(1)<s['head'])&(v[T[:,0],2]<1410)])
    for i in np.setdiff1d(np.union1d(coif,rim),T[np.isin(tags,['Gusset','Band','Face','Beard','Dome'])]):
        if v[i,2]>1490:continue
        h=np.clip((v[i,2]-1360)/95,0,1)
        setrow(i,{'Head':h,'Neck':.69*(1-h),'Spine3':.31*(1-h)})
    for i in s['bound']:setrow(i,{'Head':.06,'Neck':.56,'Spine3':.38})
    shirt=np.array([i for row in s['chest'][:8] for i in row if i is not None])
    root=np.unique(T[(tags=='Binding')&(T.min(1)>=s['head'])&(v[T,2].mean(1)>1120)])
    for j,side in enumerate(('L','R')):
        sh,arm,along,rad=data(side)
        u=side+' UpperArm'
        cl=side+' Clavicle'
        for i in np.union1d(shirt,root):
            x,y,z=v[i]
            if (x<0)!=bool(j):continue
            if z<1130:
                setrow(i,{'Spine1':.41,'Spine2':.48,'Spine3':.11,u+'_2':0})
                continue
            outer=np.clip((abs(x)-60)/115,0,1)
            t=np.clip((z-1170)/149,0,1)
            anchor='Neck' if z>1259 else 'Spine2'
            a=.21*(t if z>1260 else 1-t)
            c=.35*outer*np.clip((.35-along[i])/.3,0,1)
            parts={'Spine3':1-c-a-.28*outer,anchor:a,u+'_2':.28*outer}
            if abs(x)>136 and z<1220 and z>1130:
                parts={'Spine1':.15,'Spine3':.4,u+'_2':.35,u+'_3':.1}
            elif z>1300 and abs(x)<123:parts['Head']=.06
            elif z<1259:parts['Spine1']=.10
            elif along[i]<.35:parts[cl]=c
            else:parts[u+'_3']=0
            setrow(i,parts)
        for k,row in enumerate([s['holes'][j]]+s['arms'][j][:11],-1):
            for i in row:
                if k<=1:
                    a=[.30,.15,.05][k+1]
                    b=[.30,.22,.07][k+1]
                    parts={'Spine3':a,u+'_2':b,u+'_3':1-a-b}
                    if along[i]<.35 and k<1:parts[cl]=.15
                    else:parts[u]=.12
                elif k==10:parts={side+' Forearm':1.}
                elif k<=3:
                    parts={u+'_2':.04,u+'_3':.6,u:.36,'Spine3':0}
                elif k<=6:
                    parts={u+'_3':.25,u:.72,u+'_7':.02,side+' Forearm':.01}
                else:
                    a=(k-5)/5
                    parts={u+'_3':0,u:1-a,u+'_7':.22,side+' Forearm':a}
                setrow(i,parts)
    return target,variable

def fit():
    target,allow=supports()
    changed=allow.any(1)
    # Include the uncut template so that vertices unique to a lower level get the same fit.
    faces=np.unique(np.vstack([f[changed[f].any(1)] for f in [T,*levels]]),axis=0)
    ids=np.unique(faces)
    local=np.full(len(v),-1)
    local[ids]=np.arange(len(ids))
    param=allow[ids]|(original[ids]>0)&~changed[ids,None]
    assert np.max(param.sum(1))<=4
    slots=np.argsort(-(target[ids]+param))[:,:4]
    def gather(a):return np.take_along_axis(a[ids],slots,axis=1)
    goal=gather(target)
    live=gather(allow)
    assert np.allclose(goal.sum(1),1)
    # First slot is the residual. Each row sums to one throughout the fit.
    opt=np.flatnonzero(live[:,1:].ravel())
    start=goal[:,1:].ravel()[opt]
    least=np.zeros_like(goal)
    for i,k in enumerate(ids):
        if not changed[k]:continue
        if any('UpperArm' in names[n] for n in slots[i] if allow[k,n]) and v[k,2]>1150:
            least[i,:2]=.022
    e=edges(faces)
    # Use original adjacency where elbow simplification skips a whole ring of skin.
    elbow=np.hstack([np.ravel(arm[6:11]) for arm in s['arms']])
    baseedges=edges(np.vstack([T,tri[~np.isin(tri,elbow).any(1)]]))
    baseedges=baseedges[changed[baseedges].any(1)]
    # Retain the same limit on new edges inside either shoulder blend in the reduced meshes.
    lower=edges(np.vstack(levels[1:]))
    blend=np.zeros(len(v),bool)
    for side in ('L','R'):
        along,rad=data(side)[2:]
        blend|=(abs(along)<=.3)&(rad<.7)
    baseedges=np.unique(np.vstack([baseedges,lower[blend[lower].all(1)]]),axis=0)
    pairs=local[baseedges]
    assert np.min(pairs)>=0
    rows=np.arange(len(pairs))[:,None,None]*len(names)+slots[pairs]
    cols=pairs[:,:,None]*4+np.arange(4)
    val=np.broadcast_to([1.,-1.],pairs.shape)[:,:,None]*np.take_along_axis(param,slots,1)[pairs]
    adj=coo_matrix((val.ravel(),(np.unique(rows,return_inverse=True)[1].ravel(),cols.ravel())),shape=(np.unique(rows).size,goal.size)).tocsr()
    limit_step=.242
    # Chords resist a flat or pinched cross section even when triangle areas are small.
    chords=[]
    for arm in s['arms']:
        for k in (1,2,3,4,5,6):
            row=arm[k]
            chords.extend((row[i],row[i+7]) for i in range(7))
    ed=np.ascontiguousarray(local[np.vstack([e,chords])],'i')
    f=np.ascontiguousarray(local[faces],'i')
    inv=1/area(v[faces])
    length=norm(v[ids[ed[:,0]]]-v[ids[ed[:,1]]])
    lengths=np.column_stack([1/length,np.full(len(ed),.22),np.full(len(ed),.5)])
    lengths[len(e):,1:]=[6,.12]
    M=palette()
    bands=[]
    axes=[]
    for j,side in enumerate(('L','R')):
        for k in (2,3,4,5):
            row=np.intersect1d(s['arms'][j][k],src)
            bands.append([len(row)]+list(local[row])+[0]*(14-len(row)))
            axes.append(directions(side,row,36)@trans(M[:,ix(side+' UpperArm'),:,:3]))
    bands=np.array(bands,'i')
    axes=np.stack(axes,1)
    keys=[('Attack',k) for k in (0,15,24,34,41,46,51,53,55,60,74)]+[('Death',k) for k in (19,24,28,38,61)]+[('Fidget',k) for k in (24,49,82)]+[('Hit',k) for k in (13,17,20,22,31)]+[('Sprint',13),('Walking',21)]
    x=np.column_stack([v[ids],np.ones(len(ids))])
    use=[frames.index(z) for z in keys]
    def pack(w):
        a=original.copy()
        q=np.maximum(w,0)
        q/=q.sum(1)[:,None]
        a[ids]=0
        np.add.at(a,(ids[:,None],slots),q)
        a[~changed]=original[~changed]
        return a
    def unpack(x):
        w=goal.copy()
        w[:,1:].flat[opt]=x
        w[:,0]=1-w[:,1:].sum(1)
        return w
    # Keep the skin inside the bottom and front of the rolled opening from body.py.
    seam=[]
    inward=[]
    for arm,hem in zip(s['arms'],s['holes']):
        for i in range(7,19):
            lip=hem[i]-len(hem)
            shirt=np.unique(T[(tags=='Binding')&(T==lip).any(1)])
            root=shirt[norm(v[shirt]-(v[lip]-[np.sign(v[lip,0])*11,0,0])).argmin()]
            assert norm(v[root]-v[lip])<14
            for point in (hem[i],arm[0][np.argmin(norm(v[arm[0]]-v[hem[i]]))]):
                seam.extend([(point,root),(point,lip)])
                slope=np.clip((i-14)*.45,-1,1) if i>=14 else min(0,(i-9)*.45)
                inward.extend([[0,slope,1-abs(slope)]]*2)
    seam=local[seam]
    def guard(poses):
        directions=M[use,ix('Spine3'),:,:3]@np.array(inward).T
        coeff=np.einsum('fejbc,fce->fejb',poses[:,seam],directions)
        coeff[:,:,1]*=-1
        col=seam[:,:,None]*4+np.arange(4)
        return coo_matrix((coeff.ravel(),(np.arange(len(use)*len(seam)).repeat(8),np.tile(col.ravel(),len(use)))),shape=(len(use)*len(seam),goal.size)).tocsr()
    def objective(x):
        w=unpack(x)
        delta=w-goal
        diff=adj@w.ravel()
        step=diff-np.clip(diff,-limit_step,limit_step)
        grad=1.6*delta+(adj.T@(.7*diff+penalty*step)).reshape(w.shape)
        neg=np.minimum(w-least,0)
        grad+=penalty*5*neg
        loss=(1.6*np.sum(delta*delta)+.7*diff@diff+penalty*(step@step+5*np.sum(neg*neg)))*.5
        loss+=strain(len(w),len(use),len(f),len(ed),w.ctypes.data,poses.ctypes.data,f.ctypes.data,inv.ctypes.data,
                     ed.ctypes.data,lengths.ctypes.data,high,grad.ctypes.data,len(bands),bands.ctypes.data,dirs.ctypes.data,normals.ctypes.data,fold,vectors.ctypes.data)
        under=np.minimum(constraint@w.ravel()-5.5,0)
        loss+=0.62*.5*(under@under)
        grad+=0.62*(constraint.T@under).reshape(w.shape)
        return loss,(grad[:,1:]-grad[:,:1]).ravel()[opt]
    for phase,(penalty,high,fold,limit) in enumerate([(500,6,.45,440),(7000,65,.65,600),(140000,250,.75,780),(1200000,670,.85,910),(6000000,800,.85,650)]):
        poses=np.ascontiguousarray(np.einsum('fvbij,vj->fvbi',M[use][:,slots],x))
        dirs=np.ascontiguousarray(axes[use])
        rest=v[faces]
        n=np.cross(rest[:,1]-rest[:,0],rest[:,2]-rest[:,0])*inv[:,None]
        rot=np.einsum('ib,fibjk->fijk',goal,M[use][:,slots,:,:3])
        delta=v[ids[ed[:,1]]]-v[ids[ed[:,0]]]
        vectors=np.ascontiguousarray(np.einsum('ftij,tj->fti',rot[:,ed].mean(2),delta))
        normals=np.einsum('ftij,tj->fti',rot[:,f].mean(2),n)
        normals=np.ascontiguousarray(normals/norm(normals)[:,:,None])
        constraint=guard(poses)
        res=minimize(objective,start,jac=True,method='L-BFGS-B',options=dict(maxiter=limit,ftol=1.e-10,maxcor=14))
        start=res.x
        w=unpack(start)
        dense=pack(w)
        print(phase,res.nit,res.fun,w.min(),abs(adj@w.ravel()).max(),len(use),flush=True)
        skin=posed(dense,M,ids)
        for side in ('R','L'):
            face=faces[near(faces,side)]
            growth=area(skin[:,local[face]])/area(v[face])
            score=np.maximum(0,growth-1.95).sum(1)
            print(side,growth.max(),(growth>2).sum(1).max(),frames[score.argmax()],flush=True)
            for k in np.argsort(-score):
                if score[k]<.06:break
                if all(abs(a-k)>max(0,3-2*phase) for a in use):use.append(int(k))
                if len(use)>=36+phase*12:break
    # The centre of the first arm row grazes the return of the mail in the wind-up.
    inner=s['arms'][1][0][7]
    dense[inner,ix('Spine3')]-=.003
    dense[inner,ix('R UpperArm_3')]+=.003
    # Ease the last two Spine1 steps down the front of the right armhole.
    line=[s['chest'][5][-5],s['chest'][7][-4]]
    assert line==[2356,2421],line
    dense[line,ix('Spine1')]+=.002
    dense[line,ix('Spine3')]-=.002
    return dense
if __name__=='__main__':np.save(D/'weights.npy',fit())
