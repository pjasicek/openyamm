"""Decode the shipped BC7 levels; compare actual eye-ID triangle samples and the visible screen pixels they cover."""
from revision_common import *
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
import struct,subprocess
def levels(g,root,idx):
    file=root/g.json['images'][g.json['textures'][idx]['source']]['uri'];raw=file.read_bytes();hdr=struct.unpack('<15Q',raw[:120])
    assert raw[:8]==b'OYTEX001' and hdr[1:3]==(3,1)
    w,h,n=hdr[5:8];data=subprocess.run(['zstd','-qd','-c'],input=raw[120:],capture_output=True,check=True).stdout
    assert len(data)==hdr[9];out=[];off=0
    for _ in range(n):
        size=((w+3)//4)*((h+3)//4)*16
        im=Image.frombytes('RGBA',(w,h),data[off:off+size],'bcn',(7,'BC7'))
        out.append(np.asarray(im));off+=size;w=max(1,w//2);h=max(1,h//2)
    assert off==len(data);return out
def fetch(im,uv):
    h,w=im.shape[:2];xy=uv*[w,h]-.5;ij=np.floor(xy).astype(int);f=xy-ij;ans=np.zeros((len(uv),im.shape[2]))
    for i in (0,1):
        for j in (0,1):ans+=im[(ij[:,1]+j)%h,(ij[:,0]+i)%w]*((f[:,0] if i else 1-f[:,0])*(f[:,1] if j else 1-f[:,1]))[:,None]
    return ans/255
def trilinear(mips,uv,mip):
    v=np.clip(np.broadcast_to(mip,len(uv)),0,len(mips)-1);base=np.floor(v).astype(int);ans=np.zeros((len(v),4))
    for ix in np.unique(base):
        k=base==ix;f=(v[k]-ix)[:,None];ans[k]=(1-f)*fetch(mips[ix],uv[k])+f*fetch(mips[min(ix+1,len(mips)-1)],uv[k])
    return ans
def shade(col,mask,mat):
    rgb=col[:,:3];rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4);lum=rgb@[.2126,.7152,.0722]
    for k,ramp in enumerate(mat['extras']['openyamm_region_ramps']):
        lo,hi=ramp['range'];x=np.clip((lum-lo)/(hi-lo),0,1)*15
        rgb=rgb*(1-mask[:,k,None])+np.stack([np.interp(x,np.arange(16),c) for c in np.array(ramp['colors']).T],axis=1)*mask[:,k,None]
    return np.clip(255*np.where(rgb<=.00313,rgb*12.92,1.055*rgb**(1/2.4)-.055),0,255)
def mesh(g,l):
    m=Model(g);p=g.json['meshes'][l]['primitives'][0];at=p['attributes'];w=m.world(m.sample('Standing',0))[m.joints]@m.inverse_binds
    js=g.accessor(at['JOINTS_0']).astype(int);wt=g.accessor(at['WEIGHTS_0']);wt/=wt.sum(1,keepdims=True)
    skin=np.einsum('nk,nkij->nij',wt,w[js]);pos=g.accessor(at['POSITION']);v=np.einsum('nij,nj->ni',skin,np.column_stack([pos,np.ones(len(pos))]))[:,:3]
    f=g.accessor(p['indices']).astype(int).reshape(-1,3)
    return v[f],g.accessor(at['TEXCOORD_0'])[f],p
def cooked_ids(source,cooked,l,ident):
    # The desktop cooker reorders indices for the vertex cache. Match all three bind positions and UVs.
    def corners(glb):
        pr=glb.json['meshes'][l]['primitives'][0];a=pr['attributes'];ii=glb.accessor(pr['indices']).astype(int).reshape(-1,3)
        return np.concatenate([glb.accessor(a['POSITION']),glb.accessor(a['TEXCOORD_0'])],axis=1)[ii]
    ct=corners(cooked);st=corners(source);lookup={}
    for i,face in enumerate(ct):
        k=tuple(sorted(v.tobytes() for v in face));lookup[k]=i
    sf=ident['tri'];f=np.empty(len(sf),int);b=np.empty_like(ident['weights'])
    for j in np.unique(sf):
        keys=[v.tobytes() for v in st[j]];i=lookup[tuple(sorted(keys))];permutation=[keys.index(v.tobytes()) for v in ct[i]]
        take=sf==j;f[take]=i;b[take]=ident['weights'][take][:,permutation]
    target=np.einsum('nk,nkd->nd',b,ct[f,:,3:])
    assert np.max(abs(target-ident['uv']))<1e-6
    return f,b
def raster(tri,scale,nx,ny):
    xy=(tri-target)@basis[:2].T*scale+[nx/2,ny/2];zz=(tri-target)@direction
    face=np.full((ny,nx),-1);bary=np.zeros((ny,nx,3));depth=np.full((ny,nx),-100.)
    for i in np.flatnonzero((xy.max(1)>[0,0]).all(1)&(xy.min(1)<[nx,ny]).all(1)):
        lo=np.floor(xy[i].min(0)).astype(int).clip(0,[nx,ny]);hi=np.ceil(xy[i].max(0)).astype(int).clip(0,[nx,ny])
        y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]];mat=xy[i,1:]-xy[i,:1]
        if abs(np.linalg.det(mat))<1e-8:continue
        v=(np.stack([x+.5,y+.5],axis=-1)-xy[i,0])@np.linalg.inv(mat)
        b=np.concatenate([1-v.sum(2,keepdims=True),v],axis=2);z=b@zz[i]
        take=(b.min(2)>=0)&(z>depth[y,x]);Y=y[take];X=x[take];face[Y,X]=i;depth[Y,X]=z[take];bary[Y,X]=b[take]
    return face,bary,depth,xy
def stats(v):
    assert len(v)
    return dict(n=len(v),over_tenth_pct=100*np.mean(v>.1),p95=float(np.percentile(v,95)),maximum=float(np.max(v)))
if __name__=='__main__':
    direction=unit(np.array([.78,.10,.9]));right=unit(np.cross([0,1,0],direction));basis=np.array([right,-np.cross(direction,right),direction])
    tri0,_,_=mesh(Glb(PARENT),0);ids=np.load(W/'eye-0.npz');pt=np.einsum('nk,nkd->nd',ids['weights'],tri0[ids['tri']])
    target=pt[pt[:,0]>np.median(pt[:,0])].mean(0)
    options=[]
    for dx in (.25,.7,1):
        for dy in (-.12,.10,.35):
            for dz in (-1,-.4,.15,.65,1):
                direction=unit(np.array([dx,dy,dz]));right=unit(np.cross([0,1,0],direction));basis=np.array([right,-np.cross(direction,right),direction])
                fa,_,_,_=raster(tri0,600,150,100)
                xy=((pt-target)@basis[:2].T*600+[75,50]).astype(int);xx,yy=xy.T;keep=(xx>=0)&(xx<150)&(yy>=0)&(yy<100)
                options.append((int((fa[yy[keep],xx[keep]]==ids['tri'][keep]).sum()),dx,dy,dz))
    score,*angle=max(options);direction=unit(np.array(angle));right=unit(np.cross([0,1,0],direction));basis=np.array([right,-np.cross(direction,right),direction])
    print("Eye centre",target,"outward camera",direction,"visible source hits",score,flush=True)
    canvas=Image.new('RGB',(6*215,4*175),(28,33,38));draw=ImageDraw.Draw(canvas);out={}
    for col,(label,folder) in enumerate([('parent',ARCH/'desktop'),('revision',ROOT/'export/desktop/worlds/mm7/models')]):
        g=Glb(folder/BODY.name);out[label]={}
        for l,size in enumerate([450,180,72,48]):
            tri,uv,pr=mesh(g,l);mat=g.json['materials'][pr['material']]
            cm=levels(g,folder,mat['pbrMetallicRoughness']['baseColorTexture']['index']);mask=levels(g,folder,mat['extras']['openyamm_region_mask']['index'])
            ident=np.load(W/f'eye-{l}.npz');fi,weights=cooked_ids(Glb(PARENT if col==0 else EXPORT),g,l,ident);sp=np.einsum('nk,nkd->nd',weights,tri[fi])
            face,b,dep,xy=raster(tri,950,215,145);active=face>=0;f=face[active];bu=b[active];q=np.einsum('nk,nkd->nd',bu,uv[f])
            t=ident['uv'];source_xy=((sp-target)@basis[:2].T*950+[215/2,145/2]).astype(int);X,Y=source_xy.T
            ok=(X>=0)&(X<215)&(Y>=0)&(Y<145);visible=ok.copy();visible[ok]=face[Y[ok],X[ok]]==fi[ok]
            vrow=dict(cook=sha(folder/BODY.name),visible_labelled_samples=int(visible.sum()),levels={},camera=direction.tolist(),target=target.tolist());out[label][l]=vrow;print(label,l,'visible',visible.sum(),flush=True);assert visible.sum()>20
            for k,im in enumerate(mask):vrow['levels'][k]=stats(fetch(im,t[visible])[:,:2].max(1))
            # Measure the actual projected UV derivatives for each triangle at a whole-actor screen height.
            # Eye labels must also land on the rendered triangle at that pixel, across mip transitions.
            tf,bb,_,screen=raster(tri,size/np.ptp(tri0[:,:,1]),64,48)
            eligible=tf>=0;idx=tf[eligible];bw=bb[eligible];matching=np.zeros(len(idx),bool)
            for i in np.intersect1d(idx,fi):
                train=weights[fi==i];take=idx==i
                matching[take]=cKDTree(train).query(bw[take])[0]<.055
            tmap=uv*[mask[0].shape[1],mask[0].shape[0]];delta=np.linalg.pinv(screen[:,1:]-screen[:,:1])@(tmap[:,1:]-tmap[:,:1])
            mip=np.log2(np.maximum(1,np.linalg.norm(delta,axis=2).max(1)))
            vv=np.einsum('nk,nkd->nd',bw,uv[idx]);pv=trilinear(mask,vv[matching],mip[idx[matching]]) if matching.any() else []
            vrow['whole_actor_px']=size;vrow['actual_eye_pixels']=int(matching.sum());vrow['actual_eye_filter']=stats(pv[:,:2].max(1)) if len(pv) else None
            vrow['visible_points_footprint']=stats(trilinear(mask,t[visible],mip[fi[visible]])[:,:2].max(1))
            # Separate dye in a base-level eye sample from a footprint that includes adjacent coloured hide.
            selected=np.flatnonzero(visible);base_eye=fetch(mask[0],t[selected])[:,:2].max(1)
            filtered=trilinear(mask,t[selected],mip[fi[selected]])[:,:2].max(1)
            convincing=(abs(ident['signed_m'][selected])<.006)&(ident['normal_dot'][selected]>.65)
            pix=mask[0];wh=np.array([pix.shape[1],pix.shape[0]])
            vrow['base_visible']=stats(base_eye)
            vrow['signed_concordant']=stats(base_eye[convincing]) if convincing.any() else None
            vrow['halo']=dict(base_over_tenth=int((base_eye>.1).sum()),filter_only=int(((base_eye<=.1)&(filtered>.1)).sum()),signed_concordant=int(convincing.sum()))
            high=np.flatnonzero((base_eye<=.1)&(filtered>.1))
            mixed=0
            for batch in np.array_split(high,max(1,len(high)//1000)):
                if not len(batch):continue
                foot=np.maximum(1,2**np.ceil(mip[fi[selected[batch]]]))
                near=np.zeros(len(batch))
                for dx,dy in ((-1,0),(1,0),(0,1),(0,-1),(-1,1),(1,1),(-1,-1),(1,-1)):
                    for radius in (.25,.5,1.):
                        loc=t[selected[batch]]+foot[:,None]*radius*np.array([dx,dy])/wh
                        near=np.maximum(near,fetch(pix,loc)[:,:2].max(1))
                mixed+=int((near>.1).sum())
            vrow['halo']['filter_only_with_adjacent_tinted_texel']=mixed
            colors=fetch(cm[0],q);masks=fetch(mask[0],q);nrm=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
            light=np.clip(.76+.24*(nrm[f]@direction),.50,1.)
            vrow['pixel_centres']=[]
            if matching.any():
                screen_xy=np.column_stack(np.where(eligible))[:,::-1][matching]
                base=trilinear(cm,vv[matching],mip[idx[matching]])
                for i,(xy,fi0,uv0) in enumerate(zip(screen_xy,idx[matching],vv[matching])):
                    vrow['pixel_centres'].append(dict(xy=xy.tolist(),cook_triangle=int(fi0),uv=uv0.tolist(),mip=float(mip[fi0]),
                        mask=pv[i,:2].tolist(),base_rgb=(255*base[i,:3]).round(2).tolist(),tier_rgb={}))
            for tier,mapping in enumerate(pr['extensions']['KHR_materials_variants']['mappings']):
                if matching.any():
                    rgb=shade(base,pv,g.json['materials'][mapping['material']])
                    for record,color in zip(vrow['pixel_centres'],rgb):record['tier_rgb']['ABC'[tier]]=color.round(2).tolist()
                image=np.full((145,215,3),34,'u1');image[active]=(shade(colors,masks,g.json['materials'][mapping['material']])*light[:,None]).astype('u1')
                x=(col*3+tier)*215;y=l*175;canvas.paste(Image.fromarray(image),(x,y+24));draw.text((x+4,y+3),f'{label}  {"ABC"[tier]}   LOD {l}',fill='white')
    canvas.save(V/'eyes.jpg',quality=96);save(V/'cooked-eye-sampling.json',out)
