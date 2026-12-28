"""Short swept locks rooted in the existing crown. Keep surviving UV corners."""
import numpy as np
from scipy.spatial import ConvexHull
from PIL import Image,ImageDraw

def unit(v):
    return v/np.linalg.norm(v)

def sweep(g,geo):
    # Exchange the bevel of each of the eight quiver rivets for a lock.
    # Join their two side strips, keeping the base and head rings intact.
    body,head=geo['Body'],geo['Head']
    t=g['f']
    tags=g['parts'][g['part']]
    mats=g['mats'][g['mat']]
    v=g['v']*1000
    pin=np.flatnonzero((tags[t[:,0]]=='Quiver')&(mats=='Pin')).reshape(8,26)
    drop=pin[:,10:20].ravel()
    j=pin[:,:10].ravel()
    hi=t[j]>=(t[pin].min((1,2)).repeat(10)[:,None]+5)
    assert np.array_equal(t[j]+5,t[drop])
    t[j]=np.where(hi,t[drop],t[j])
    # Each new side wall takes the previous first strip. Crossing the old
    # bevel seams would bridge two UV islands on the second and eighth pins.
    retain=np.ones(len(t),bool)
    retain[drop]=False
    ids,faces=np.unique(t[retain],return_inverse=True)
    for k in ('v','part','w'):g[k]=g[k][ids]
    g['f']=faces.reshape(-1,3)
    g['mat']=g['mat'][retain]
    for data in geo.values():
        k=retain[data['tri']]
        data['tri']=retain.cumsum()[data['tri'][k]]-1
        data['uv']=data['uv'][k]
    hair=np.unique(t[mats=='Hair'])
    center=[0,0,1658]
    hull=ConvexHull(v[hair[hair<4099]]-center)
    def scalp(r):
        r=unit(r)
        d=hull.equations[:,:3]@r
        return center+r*np.min(-hull.equations[d>0,3]/d[d>0])
    # Directions in the head frame, length, half-width and lift in mm.
    clumps=[
        ((-.24,-.26,1),(-1,.35,0),62,20,10),
        ((.15,-.34,1),(1,-.38,0),76,23,11),
        ((.14,.21,1),(.48,1,0),75,25,9),
        ((-.84,.04,.62),(-.45,1,-.68),71,20,11),
        ((.85,-.22,.61),(.18,.72,-.8),80,23,12),
        ((.9,.55,.3),(-.21,.7,-1),71,23,11),
        ((-.82,.63,.1),(.17,.8,-1),63,22,10),
        ((-.46,1,-.51),(.49,.21,-1),64,24,7),
        ((.38,1,-.31),(-.43,.2,-1),81,23,10)]
    atlas=Image.new('L',(1024,1024))
    draw=ImageDraw.Draw(atlas)
    draw.rectangle((0,0,1023,1023),outline=1,width=4)
    for uv in head['uv']:draw.polygon(tuple((uv*1024).ravel()),fill=1)
    w=np.eye(len(g['names']))[list(g['names']).index('B_Head')]
    start=len(g['f'])
    for normal,direction,length,width,lift in clumps:
        n=unit(normal)
        u=unit(np.cross(direction,n))
        d=np.cross(n,u)
        base=scalp(n)
        width*=1.32
        length*=1.26
        xy=np.array([[-.4,-.60],[.95,-.31],[.59,.18],[-.31,.72],[-1,.03],[0,.075],[0,0]])*[width,length]
        offsets=[-6,0,5,lift*.72,3,lift*.87,-9]
        points=[scalp(base-center+u*x+d*y)+n*h for (x,y),h in zip(xy,offsets)]
        ring=np.arange(5)
        front=np.c_[ring,(ring+1)%5,ring*0+5]
        reverse=np.c_[(ring+1)%5,ring,ring*0+6]
        idx=len(g['v'])
        g['v']=np.vstack([g['v'],np.array(points)*.001])
        g['part']=np.r_[g['part'],np.full(7,g['part'][4099])]
        g['w']=np.vstack([g['w'],np.tile(w,(7,1))])
        for face in (front,reverse):
            g['f']=np.vstack([g['f'],face+idx])
            g['mat']=np.r_[g['mat'],np.full(5,list(g['mats']).index('Hair'))]
            # Fit in an unused rectangle with a six texel gutter.
            total=np.pad(np.asarray(atlas),((1,0),(1,0))).cumsum(0).cumsum(1)
            for density in np.arange(1.05,.48,-.05):
                size=np.ceil(np.ptp(xy,axis=0)*density).astype(int)+13
                for a,b in (size,size[::-1]):
                    valid=total[b:,a:]+total[:-b,:-a]==total[:-b,a:]+total[b:,:-a]
                    if valid.any():
                        r,c=np.unravel_index(valid.argmax(),valid.shape)
                        plane=xy if a==size[0] else xy[:,::-1]
                        uv=(plane-plane.min(0))*density+[c+6,r+6]
                        break
                else:continue
                break
            else:raise ValueError('no room for lock')
            print('lock density',round(density,2))
            draw.polygon(tuple(uv[:5].ravel()),fill=1)
            head['uv']=np.vstack([head['uv'],uv[face]/1024]).astype(head['uv'].dtype)
    head['tri']=np.r_[head['tri'],np.arange(start,len(g['f']))]
    for data in geo.values():
        data['f']=g['f'][data['tri']]
        data['part']=g['parts'][g['part'][data['f'][:,0]]]
        assert len(data['f'])==len(data['uv'])
    assert len(g['f'])==12000 and len(ids)==len(v)-40
    print('Quiver bevels -80, locks +90, triangles',len(g['f']))
