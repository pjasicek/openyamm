"""Lay out only the new side facets. Preserve every surviving UV corner and covered texel."""
from joint import *
from scipy import ndimage as nd
from scipy.signal import fftconvolve
from PIL import Image,ImageDraw
import json,sys
import mail,texels
sys.path.insert(0,str(P.parent/'claude_shared'))
import gutter_fill
archive=work/'s4c/textures'
dst=P/'textures'
before=np.load(work/'bound.npz')
old=np.load(work/'body_uv.npz')
new=np.arange(len(keep),len(T))
# Pack the largest faces first, keeping a two-pixel buffer at 1K on both sides.
def chart():
    used=old['uv'][~remove[old['which']]]
    used=used*[1,-1]+[0,1]
    busy=gutter_fill.coverage(used,1024,1024).reshape(512,2,512,2).any((1,3))
    taken=busy.copy()
    result=np.empty((len(new),3,2))
    loc=V[T[new]]
    sides=mag(loc-np.roll(loc,1,1))
    for j in np.argsort(-sides.max(1)):
        k=sides[j].argmax()
        order=[k-1,k,(k+1)%3]
        a,b,c=loc[j,order]
        x=(b-a)/mag(b-a)
        y=(c-a)-((c-a)@x)*x
        uv=(loc[j]-a)@np.array([x,y/mag(y)]).T
        if np.cross(b-a,c-a)@np.cross(loc[j,1]-loc[j,0],loc[j,2]-loc[j,0])<0:uv[:,1]*=-1
        uv[:,1]*=-1
        for density in [1.50,1.35,1.2,1.05,.9]:
            coords=uv*density/4
            best=None
            for turn in range(4):
                coords=coords[:,::-1]*[1,-1]
                pos=coords-coords.min(0)+3
                box=Image.new('L',tuple(np.ceil(pos.max(0)+4).astype(int)))
                ImageDraw.Draw(box).polygon(list(map(tuple,pos)),fill=1)
                stamp=nd.binary_dilation(np.array(box),np.ones((5,5)))
                free=fftconvolve(taken.astype('f'),stamp[::-1,::-1].astype('f'),mode='valid')<.5
                if free.any():
                    y0,x0=np.argwhere(free)[0]
                    if best is None or y0<best[0]:
                        best=y0,x0,pos,stamp
            if best is not None:break
        assert best is not None,j
        y,x,points,stamp=best
        area=taken[y:y+len(stamp),x:x+stamp.shape[1]]
        assert not area[stamp].any()
        area|=stamp
        result[j]=(points+[x,y])/512
    result[:,:,1]=1-result[:,:,1]
    return result.astype('f')

def layout():
    # Match the actual phase of the old edge. Extend one course at a time around the new return.
    original=mail.panels()
    uv=np.zeros((len(T),3,2))
    period=29*mail.pitch
    for inner,rings,_,_,_,_,root in sides_data:
        a=rings[0]
        ring=np.array([original[(faces==i)&(labels[:,None]=='Sleeve')][0] for i in a])
        ring[:,0]%=period
        ring[:,0]=np.unwrap(ring[:,0],period=period)
        q=np.zeros((len(V),2))
        q[a]=ring
        for h,t in enumerate([0,1.25,2.9,4.15,5.15,6,6.85,7.85,9.1,10.75]):
            i=int(t)
            q[inner[h]]=(1-t+i)*ring[i]+(t-i)*ring[i+1]
            q[inner[h],1]+=mag(V[inner[h]]-((1-t+i)*V[a[i]]+(t-i)*V[a[i+1]]))
        for idx in [root+168,root+192]:
            vs=np.setdiff1d(T[new][(T[new]==idx).any(1)],idx)
            q[idx]=q[vs].mean(0)
        which=new[np.isin(T[new],np.r_[inner,root+168,root+192]).any(1)]
        uv[which]=q[T[which]]
        uv[which,:,0]=np.unwrap(uv[which,:,0],axis=1,period=period)
    assert np.all(np.abs(np.linalg.det(uv[new,1:]-uv[new,:1]))>1.)
    return uv

def surface():
    # Preserve the old hard edges on the plate and smooth the former cap boundary.
    region=np.unique(T[np.any(np.any(V[T]!=source[T],axis=2),axis=1)])
    normal=before['normals'][keep]
    normal=np.concatenate([normal,np.zeros((len(new),3,3),'f')])
    ab=V[T[:,1:]]-V[T[:,:1]]
    face=np.cross(ab[:,0],ab[:,1])
    face/=mag(face)[:,None]
    for group in [tags=='Sleeve',tags=='Collar',tags=='Binding',tags=='Tabard',
                  np.isin(tags,['Steel','Trim']),tags=='Hem',tags=='Lining']:
        sel=group[:,None]&np.isin(T,region)
        acc=np.zeros_like(V)
        for i in range(3):np.add.at(acc,T[group,i],face[group])
        normal[sel]=acc[T[sel]]/mag(acc[T[sel]])[:,None]
    assert np.isfinite(normal).all() and np.min(mag(normal))>.99
    np.savez(out/'bound.npz',v=V/1000,tri=T,W=W,tag=tags,normals=normal)
    for part in ('head','body'):
        atlas=np.load(work/f'{part}_uv.npz')
        j=atlas['which']
        retain=~remove[j]
        uv=atlas['uv'][retain]
        which=np.searchsorted(keep,j[retain])
        if part=='body':
            which=np.r_[which,new]
            uv=np.concatenate([uv,chart()])
        assert np.array_equal(T[which[:retain.sum()]],faces[j[retain]])
        np.savez(out/f'{part}_uv.npz',which=which,uv=uv,positions=V[T[which]]/1000,tags=tags[which])
    return np.load(out/'body_uv.npz')

def paint(a):
    field=layout()
    stats={}
    retain=~remove[old['which']]
    for size,kinds in [(2048,['basecolor']),(1024,['normal','orm','region_mask','material_classes'])]:
        face,pos,inside=texels.sample('body',size,out)
        steel=old['uv'][retain]*[1,-1]+[0,1]
        occupied=gutter_fill.coverage(steel,size,size)
        uv=a['uv'][-len(new):]*[1,-1]+[0,1]
        patch=gutter_fill.coverage(uv,size,size)
        assert not np.any(patch&occupied)
        source=inside&(a['which'][face]>=len(keep))
        ij=tuple(nd.distance_transform_edt(~source,return_distances=False,return_indices=True))
        fill=nd.binary_dilation(patch,iterations=size//256)&~occupied
        values,heights=mail.links(a,field,face[source],pos[source])
        h=np.zeros_like(face,dtype='f')
        h[source]=heights
        h=h[ij]
        for kind in kinds:
            name='figc_'+kind+'.png'
            oldmap=np.asarray(Image.open(archive/name))
            im=oldmap.copy()
            if kind=='basecolor':
                # Match the nearby approved sleeve mean and contrast in display space.
                sample=(a['tags'][face]=='Sleeve')&inside&~source
                rgb=oldmap[sample].astype(float)
                v=(values-values.mean())/values.std()
                im[source]=np.clip(rgb.mean(0)+v[:,None]*rgb.std(0),7,250).round()
                stats['mean_rgb']=[rgb.mean(0).tolist(),im[source].mean(0).tolist()]
                assert np.max(abs(rgb.mean(0)-im[source].mean(0)))<2
            elif kind=='normal':
                dy,dx=np.gradient(h)
                n=np.stack([-dx,dy,np.ones_like(h)*.75],2)
                im[source]=np.rint(127.5+127.5*n[source]/mag(n[source])[:,None])
            elif kind=='orm':
                im[source,0]=np.rint(255*.52*np.clip((heights+.18)*.83,0,1))
                im[source,1]=np.rint(255*np.clip(.43-heights*.058,.30,.45))
                im[source,2]=66
            elif kind=='region_mask':im[source]=0
            else:im[source]=9
            im[fill]=im[ij][fill]
            assert np.array_equal(oldmap[occupied],im[occupied])
            Image.fromarray(im).save(dst/name)
            stats[kind]=dict(preserved=int(occupied.sum()),new=int(patch.sum()))
    (P/'review/s5/charts.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)
if __name__=='__main__':paint(surface())
