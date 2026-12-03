"""Reproject the installed palette and material regions. Retain the new 4K paint's fabric, hands and face detail."""
import io,json,sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from transfer_textures import rasterize
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb
from scipy.ndimage import map_coordinates
D=np.load(P/'work/04_mesh.npz');g=Glb(P/'work/before_rework/mm7_m352.glb')
def original(i):
    img=g.json['images'][i];v=g.json['bufferViews'][img['bufferView']];o=v.get('byteOffset',0)
    return np.asarray(Image.open(io.BytesIO(g.bin[o:o+v['byteLength']])).convert('RGB'))
base,orm,mask=original(0),original(1),original(3)
def reproject(src,xy):
    coords=[xy[:,1]*src.shape[0]-.5,xy[:,0]*src.shape[1]-.5]
    return np.stack([map_coordinates(c,coords,order=1,mode='nearest') for c in src.transpose(2,0,1)],axis=-1)
for name,flag,n in [('body',False,2048),('head',True,1024)]:
    sel=D['head']==flag; tri=D['tri'][sel];uv=D['uv'][sel]
    inp=P/f'meshy/{name}_4k'
    def painted(role,size):
        return np.asarray(Image.open(inp/f'texture_urls_0_{role}.png').convert('RGB').resize((size,size),Image.Resampling.LANCZOS))
    def write(role,arr):
        Image.fromarray(arr.astype('uint8')).save(P/f'textures/{name}_{role}.png')
    for size in sorted({n,1024}):
        f,x,y,b=rasterize(uv,size); xy=np.einsum('nk,nkd->nd',b,D['old_uv'][sel][f]); graft=D['hand'][sel][f]
        cov=np.zeros((size,size),bool);cov[y,x]=True
        iy,ix=ndimage.distance_transform_edt(~cov,return_distances=False,return_indices=True)
        def fill(v):
            img=np.zeros((size,size,3),np.uint8);img[y,x]=np.clip(v,0,255).astype('uint8');return img[iy,ix]
        m=reproject(mask,xy);m[graft]=0
        old=reproject(base,xy).astype(np.float32)
        fresh=painted('base_color',size).astype(np.float32)
        co=np.einsum('nk,nkd->nd',b,D['p'][tri[f]])
        if name=='body':
            neck_skin=(co[:,1]>1.35)&(abs(co[:,0])<.15)&(old[:,0]>old[:,1]*1.17)&(old[:,0]>115)&(m[:,0]<32)
        if name=='head':
            # New face paint places individual whiskers differently. Locate dark hair on its own surface.
            # Restore exposed neck from the MM7 master. The head-only repaint invented a garment at its cut edge.
            neck=np.clip((1.477-co[:,1])/.035,0,1)*(co[:,2]>.0)
            color=fresh[y,x];l=color@np.array([.213,.715,.072])
            hair=np.clip((105-l)/54,0,1)
            beard=(co[:,2]>.025)&(co[:,1]<1.54)&(co[:,1]>1.39)
            scalp=(m[:,1]>40)|((co[:,1]>1.595)&(l<75))|((co[:,2]<.015)&(l<80))
            # The repaint extends the sideburn down from the original scalp region on both temples.
            scalp|=(abs(co[:,0])>.048)&(co[:,2]<.067)&(co[:,1]>1.533)&(l<97)
            m[:,2]=np.where(beard,np.maximum(m[:,2]*(l<100),255*hair),0)
            m[:,1]=np.where(scalp&(m[:,2]<48),255*hair,0)
            m[:,0]=0
            m[:,1:]=(m[:,1:]*(1-neck[:,None])).astype(np.uint8)
        if size==n:
            blur=ndimage.gaussian_filter(fresh,sigma=(3,3,0))
            fine=np.clip((fresh[y,x]+10)/(blur[y,x]+10),.73,1.35)
            if name=='body':
                rgb=old*(1+.65*(fine-1))
                arm=(D['skin'][sel][f]&~graft)
                rgb[neck_skin]=old[neck_skin]
                skin_ref=.90*np.median(old[neck_skin],axis=0)+.10*np.median(old[arm],axis=0)
                pal=.68*blur[y[graft],x[graft]]+.32*fresh[y[graft],x[graft]]
                gain=skin_ref/np.maximum(np.median(pal,axis=0),1)
                rgb[graft]=pal*(.35+.65*gain)
            else:
                rgb=fresh[y,x].copy()
                skin_mask=(m.max(1)<16)&(rgb[:,0]>100)&(rgb[:,0]>1.1*rgb[:,2])&(old[:,0]>100)
                gain=np.median(old[skin_mask],axis=0)/np.maximum(np.median(rgb[skin_mask],axis=0),1)
                rgb*=np.clip(gain,.75,1.2)
                # Retain the original ramps' luminance range on newly painted hair and beard.
                for k in (1,2):
                    area=m[:,k]>128
                    if area.any():
                        ratio=np.median(old[area],axis=0)/np.maximum(np.median(rgb[area],axis=0),1)
                        rgb*=1+(np.clip(ratio,.45,1.55)-1)*m[:,k:k+1]/255
                rgb=rgb*(1-neck[:,None])+old*neck[:,None]
            write('color',fill(rgb))
        if size==1024:
            packed=reproject(orm,xy).copy();packed[graft]=[105,150,0]
            r=painted('roughness',size)[y,x,0]
            packed[:,1]=np.clip(.75*packed[:,1]+.25*r,35,250)
            write('mr',fill(packed));write('mask',fill(m))
            normal=painted('normal',size)[y,x].astype(float)
            normal[:,:2]=128+(normal[:,:2]-128)*(.60 if name=='head' else .80)
            if name=='head':normal=normal*(1-neck[:,None])+np.array([128,128,255])*neck[:,None]
            else:
                normal[neck_skin]=[128,128,255]
                normal[graft]=np.array([128,128,255])*.90+normal[graft]*.10
            write('normal',fill(normal))
    print(name,'complete',flush=True)
