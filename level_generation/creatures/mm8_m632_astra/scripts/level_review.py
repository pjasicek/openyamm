"""Evaluate the embedded near, far and shadow levels as bound. Size here is the actor diameter in screen pixels."""
from film import *
from surface import surface
from functools import lru_cache
from rast import vnorm
@lru_cache(maxsize=32)
def buffers(l,prop):
    obj=b if prop else g
    x=[];f=[];parts=[];norm=[];j=[];w=[];start=nv=0
    mesh=obj.j['meshes'][l]
    for p in mesh['primitives']:
        def attr(k):return obj.acc(p['attributes'][k])
        t=obj.acc(p['indices']).astype(int).reshape(-1,3)
        f.append(t+nv)
        if l<4:parts.append((obj,p,start,len(t),attr('TEXCOORD_0')[t]))
        x.append(hom(attr('POSITION')))
        norm.append(attr('NORMAL'))
        nv+=len(x[-1]);start+=len(t)
        if not prop:
            j.append(attr('JOINTS_0'));w.append(attr('WEIGHTS_0'))
    trials=[]
    for gl,p,k,n,uv in parts:
        ix=np.full(start,-1)
        ix[k:k+n]=np.arange(n)
        trials.append((gl,p,ix,uv))
    return np.vstack(x),np.vstack(f),np.vstack(norm),None if prop else (np.vstack(j),np.vstack(w)),trials
@lru_cache(maxsize=12)
def worlds(c):
    return g.world(c)
def geo(l,c,t,prop):
    ts,world=worlds(c);i=abs(ts-t).argmin()
    x,f,n,jw,parts=buffers(l,prop)
    if prop:
        p=world['Crossbow'][i,:3];v=x@p.T;nn=n@p[:,:3].T
    else:
        j,w=jw
        z=np.stack([world[k][i] for k in bones])
        m=np.einsum('vk,vkab->vab',w,(z@ib)[j,:3])
        v=np.einsum('vab,vb->va',m,x)
        nn=np.einsum('vab,vb->va',m[:,:,:3],n)
    return xyz(v)*1000,f,xyz(nn),parts
def render(l,c,t,az,el,prop,tier,size,wide,shadow):
    v,f,n,parts=geo(l,c,t,prop)
    full=geo(0,c,t,prop)[0]
    ctr=(full.min(0)+full.max(0))/2
    extent=np.linalg.norm(np.ptp(full,axis=0))
    if shadow:
        from bake import raster
        a,e=np.radians([az,el])
        d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
        right=np.array([np.cos(a),np.sin(a),0])
        q=(v-ctr)@np.stack([right,-np.cross(d,right),-d]).T
        q[:,:2]=q[:,:2]*2*size/extent+wide
        _,idx,_=raster(q,f,wide*2)
        cover=(idx>=0).reshape(wide,2,wide,2).mean((1,3))
        return (.68-.58*cover[:,:,None]).repeat(3,2)
    surf=surface(np.arange(len(f)),tier,parts)
    pic=view(v,f,(.53,.47,.44),az,el,ctr,extent*wide/size,wide,n=n,ss=2,surface=surf,bg=(.38,.38,.38))
    return pic
def panel(lo,hi,prop,shadow=False):
    size=([384,256,192,64] if shadow else [0,500,200,80])[hi-4 if shadow else hi]
    rows=[]
    for k,(az,el,c,t) in enumerate([(0,2,'Standing',0),(-90,4,'Running',.18),(162,4,'Standing',0),(-58,4,'Attack',1.05),(-30,33,'Death',.81)]):
        if prop:az,el=[(-60,16),(-90,8),(165,8),(-70,68),(28,29)][k]
        play=[render(i,c,t,az,el,prop,k%3,size,size,shadow) for i in [lo,hi]]
        if size>=380:
            big=[render(i,c,t,az,el,prop,k%3,620,620,shadow) for i in [lo,hi]]
            pad=(620-size)//2
            rows.append(np.hstack([*big,np.pad(np.hstack(play),((pad,620-size-pad),(0,0),(0,0)),constant_values=.27)]))
        else:
            big=[render(i,c,t,az,el,prop,k%3,356,356,shadow) for i in [lo,hi]]
            small=np.hstack(play)
            pad=(356-size)//2
            rows.append(np.hstack([*big,np.pad(small,((pad,356-size-pad),(0,0),(0,0)),constant_values=.27)]))
    tit=('Bow' if prop else 'Body')+('Shadow'+str(hi-4) if shadow else 'LOD'+str(hi))
    label=lambda i:('LOD'+str(i) if i<4 else 'S'+str(i-4))+'   '+str(len(buffers(i,prop)[1]))+' triangles'
    cap=tit+'     '+label(lo)+'   /   '+label(hi)+'    '+str(size)+' px'+'     enlarged left, switch size right'
    if size>=380:
        save([[x] for x in rows[3:]],tit+'Extra.jpg',[cap])
        rows=rows[:3]
    save([[x] for x in rows],tit+'.jpg',[cap])
if __name__=='__main__':
    assert final
    import sys
    for prop in ((0,) if 'body' in sys.argv else (0,1)):
        for i in [1,2,3,4,5,6,7]:
            panel(0 if i==4 else i-1,i,prop,i>=4)
            print(prop,i,'done',flush=True)
