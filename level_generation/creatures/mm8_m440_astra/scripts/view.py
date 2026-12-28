"""Software depth buffer for side-by-side GLB inspection, back faces culled."""
import numpy as np
from pathlib import Path
from functools import lru_cache
from fk import G
import io
P=Path(__file__).resolve().parents[1]
import os
OUT=P/'review'/os.environ.get('M440_REVIEW','stopB2')
old=P.parents[2]/'assets_source/worlds/mm8/models'
new=P/'export'
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
@lru_cache(None)
def share(a,b):
    from fk import qm
    x,y=np.radians([-b,a])/2
    q=np.array([np.sin(x)*np.cos(y),np.cos(x)*np.sin(y),-np.sin(x)*np.sin(y),np.cos(x)*np.cos(y)+1])
    return qm(unit(q))
# The renderer uses the union of transformed joint boxes in ModelAnimation.cpp.
def bounds(model,c,i):
    box=[]
    for j,M in enumerate(model.world(c)[2][i][:-1]):
        p=model.v[((model.j==j)&(model.w>0)).any(1)]
        if not len(p):continue
        middle=(p.min(0)+p.max(0))/2@M[:3,:3].T+M[:3,3]
        radius=np.ptp(p,axis=0)/2@abs(M[:3,:3].T)
        box.extend([middle-radius,middle+radius])
    lo,hi=np.min(box,0),np.max(box,0)
    posed=model.pose(c,i)[0][:model.count]
    assert (lo<=posed.min(0)+1e-5).all() and (hi>=posed.max(0)-1e-5).all()
    return (lo+hi)/2,np.linalg.norm(hi-lo)

class Model:
    def __init__(self,src,lod=0,tier=0,textures=True):
        solo=src.suffix=='.glb'
        g=self.g=G('',src if solo else src/'mm8_m440.glb')
        c=None if solo else G('',src/('mm8_m440_club.glb' if src==old else 'mm8_m440_club_astra.glb'))
        sk=g.j['skins'][0]
        self.ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.names=np.array([g.n[j]['name'] for j in sk['joints']])
        data=[];tri=[];off=0
        self.maps=[]
        for model in ([g] if solo else [g,c]):
            if model==c:self.count=off
            for p in model.j['meshes'][lod]['primitives']:
                a=p['attributes']
                v=model.acc(a['POSITION']);n=model.acc(a['NORMAL'])
                tri.append(model.acc(p['indices']).reshape(-1,3).astype(int)+off)
                off+=len(v)
                m=model.j['materials'][p['material']]
                if tier and 'KHR_materials_variants' in p.get('extensions',{}):
                    variant=next(q for q in p['extensions']['KHR_materials_variants']['mappings'] if tier in q['variants'])
                    m=model.j['materials'][variant['material']]
                color=m.get('pbrMetallicRoughness',{})
                if 'baseColorTexture' in color and textures:
                    from PIL import Image
                    tex=model.j['textures'][color['baseColorTexture']['index']]['source']
                    view=model.j['bufferViews'][model.j['images'][tex]['bufferView']]
                    b=view.get('byteOffset',0)
                    pixels=np.asarray(Image.open(io.BytesIO(model.b[b:b+view['byteLength']])).convert('RGB'))
                    if 'openyamm_region_mask' in m.get('extras',{}):
                        from PIL import Image
                        import sys
                        sys.path[:0]=[str(P.parent/x) for x in ('claude_shared','mm7_m274_texpass_claude/scripts')]
                        from viewer_variants import bake,image
                        extra=m['extras']
                        mask=image(model.j,model.b,extra['openyamm_region_mask']['index'])
                        pixels=np.asarray(bake(Image.fromarray(pixels),mask,extra['openyamm_region_ramps']))
                    uv=model.acc(a['TEXCOORD_0'])[:,::-1]
                    self.maps.append((off-len(v),off,uv,pixels))
                    rgb=np.ones((len(v),3))*255
                else:rgb=np.tile(np.array(color.get('baseColorFactor',[.55]*3)[:3])**(1/2.2)*255,(len(v),1))
                if model==g:
                    j=model.acc(a['JOINTS_0']);w=model.acc(a['WEIGHTS_0'])
                else:j=np.full((len(v),4),len(self.names));w=np.tile([1,0,0,0],(len(v),1))
                data.append((v,n,j,w,rgb))
        self.v,self.n,self.j,self.w,self.rgb=map(np.concatenate,zip(*data))
        if solo:self.count=len(self.v)
        self.w=self.w/self.w.sum(axis=1,keepdims=True)
        self.f=np.concatenate(tri)
        self.owner=np.append(self.names,'Club')[self.j[np.arange(len(self.v)),self.w.argmax(1)]]
        self.new=src==new
        if self.new and not lod:self.parts=np.load(P/'work/M440.npz')['parts'][np.load(P/'work/M440_order.npy')]
    @lru_cache(maxsize=24)
    def world(self,clip):
        t,W=self.g.world(clip,getattr(self,"grid",{}).get(clip))
        m=np.stack([W[k] for k in self.names],1)@self.ib
        if len(self.v)>self.count:m=np.concatenate([m,W['Club'][:,None]],axis=1)
        return t,W,m
    @lru_cache(maxsize=24)
    def pose(self,clip,i,turn=None):
        t,W,M=self.world(clip)
        m=M[i].copy()
        if turn is not None:
            half=share(*turn)
            for k,sub in [('B_Neck',['B_Neck','B_Head','Jaw']),('B_Head',['B_Head','Jaw'])]:
                j=list(self.names).index(k)
                pivot=(m[j]@np.linalg.inv(self.ib[j]))[:3,3]
                mat=np.eye(4);mat[:3,:3]=half;mat[:3,3]=pivot-half@pivot
                mask=np.isin(np.append(self.names,'Club'),sub)
                m[mask]=mat@m[mask]
        T=np.einsum('ij,ijkl->ikl',self.w,m[self.j,:3])
        v=(T[:,:,:3]@self.v[:,:,None])[...,0]+T[:,:,3]
        n=unit((T[:,:,:3]@self.n[:,:,None])[...,0])
        return v,n
    def draw(self,clip,i,az,size,width,center=None,elev=0,persp=0,turn=None,clay=False,exclude=False,show=None,paint=False):
        from PIL import Image
        v,n=self.pose(clip,i,turn)
        if isinstance(center,str):center=self.world(clip)[1][center][i,:3,3]
        if center is None:center=[0,.75,.19]
        a,e=np.radians([az,elev])
        h=np.array([np.cos(a),0,np.sin(a)])
        d=np.array([-np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)])
        basis=np.stack([h,np.cross(d,h),d],1)
        pts=(v-center)@basis
        w,y=size
        if persp:pts[:,:2]*=persp/np.maximum(.05,persp-pts[:,2:])
        pts[:,:2]=pts[:,:2]*[w/width,-w/width]+[w/2,y/2]
        f=self.f
        if exclude:f=f[f.max(1)<self.count]
        if show is not None:f=f[show[f].any(1)]
        img=np.empty((y,w,3),np.uint8)
        img[:]=np.linspace([146,160,177],[204,210,212],y)[:,None]
        normals=n@basis
        shade=.50+.55*np.maximum(normals@unit(np.array([-.51,.77,.62])),0)+.16*np.maximum(normals@[.87,.1,.4],0)
        rgb=self.rgb if not clay else np.full_like(self.rgb,182)
        colors=rgb*shade[:,None]+30*np.maximum(normals@unit(np.array([-.4,.44,.88])),0)[:,None]**16
        depth=np.full(y*w,-99.)
        # Vectorise small bounding boxes, dropping backfaces before expansion.
        a,b,c=pts[f].transpose(1,0,2)
        u=b-a;v=c-a
        det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
        lo=np.maximum(0,np.ceil(np.minimum(np.minimum(a,b),c)[:,:2])).astype(int)
        hi=np.minimum([w,y],np.maximum(np.maximum(a,b),c)[:,:2]+1).astype(int)
        dims=(hi-lo).clip(0)
        count=dims.prod(1)*(det<-.00001)
        idx=np.repeat(np.arange(len(f)),count)
        sub=np.arange(len(idx))-np.repeat(np.cumsum(count)-count,count)
        py,px=np.divmod(sub,dims[idx,0]);px+=lo[idx,0];py+=lo[idx,1]
        x=px-a[idx,0];z=py-a[idx,1]
        s=(x*v[idx,1]-z*v[idx,0])/det[idx]
        t=(z*u[idx,0]-x*u[idx,1])/det[idx]
        ok=(s>=-1e-7)&(t>=-1e-7)&(s+t<=1.0000001)
        k=idx[ok];s=s[ok];t=t[ok];pix=py[ok]*w+px[ok]
        val=a[k,2]+s*u[k,2]+t*v[k,2]
        np.maximum.at(depth,pix,val)
        hit=depth[pix]==val
        pix=pix[hit]
        weights=np.stack([1-s[hit]-t[hit],s[hit],t[hit]],1)
        faces=f[k[hit]]
        color=np.einsum('ij,ijk->ik',weights,colors[faces])
        if not clay:
            for start,end,uv,tex in self.maps:
                use=(faces[:,0]>=start)&(faces[:,0]<end)
                coords=np.einsum('ij,ijk->ik',weights[use],uv[faces[use]-start])
                yy,xx=((coords%1)*tex.shape[:2]).astype(int).T
                color[use]*=tex[yy,xx]/255.
        D=depth.reshape(y,w)
        ao=np.zeros_like(D)
        for dx,dy in [(1,0),(0,1),(1,1),(1,-1)]:
            for dist in [max(1,w//140),max(2,w//44)]:
                delta=np.roll(D,(dx*dist,dy*dist),(0,1))-D
                opp=-np.roll(delta,(-dx*dist,-dy*dist),(0,1))
                scale=dist*width/w
                ao+=np.clip((delta.clip(-scale,scale*4)+opp.clip(-scale,scale*4))/scale,0,2)
        img.reshape(-1,3)[pix]=np.clip(color*(1-.024*ao.ravel()[pix,None]),0,255)
        if paint:
            img[D<-90]=[211,215,217]
            return Image.fromarray(img),D.astype('f')
        return Image.fromarray(img)
