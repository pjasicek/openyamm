"""Filter the 4x4 house bakes within each material, measuring actual surface area per texel."""
import json,shutil,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from texels import sample
from texels import P
sys.path[:0]=[str(P.parent/p) for p in ('claude_shared','lod_repair_claude/scripts')]
from tier_textures import apply,LUMA,srgb_to_linear,linear_to_srgb
from transfer_textures import read_glb,unwrapped_uvs,floats,rasterize,SUPERSAMPLE
from gutter_fill import pad
frozen=sys.argv[1:2]==['--s5']
base=P/('work/s5' if frozen else 'work/s4')
src=base/'bake'
dest=base/'balanced'
dest.mkdir(exist_ok=True)
cfg=json.loads((P/'textures/graded/ramps.json').read_text())
doc,buf=read_glb(base/'reduced.glb')
record={}
def density(tris,uv):
    edges=tris[:,1:]-tris[:,:1]
    area=np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)
    return area/np.maximum(abs(np.linalg.det(uv[:,1:]-uv[:,:1])),1e-14)

def mean(pixels,weight):
    return np.average(pixels,axis=0,weights=weight)

def measures(rgb,weight,mask):
    if not mask.any():return np.tile(mean(rgb,weight),(9,1))
    # Sum surface weights for identical RGBA dye samples before applying all nine looks.
    packed=np.zeros((len(rgb),8),'u1')
    packed[:,:3]=rgb
    packed[:,3:7]=mask
    _,idx,which=np.unique(packed.view('u8').ravel(),return_index=True,return_inverse=True)
    weight=np.bincount(which.ravel(),weights=weight)
    rgb,mask=rgb[idx],mask[idx]
    x=rgb/255.
    w=mask/255.
    return np.array([mean(255*apply(x,w,stops),weight) for stops in ramps.values()])

def group(rgb,mask,xyz,index):
    # Split by the actual dye footprint, including its partially covered edges.
    x,y,z=xyz.T
    result=np.where(mask[:,0]>=128,1,0) if not index else np.select(
            [mask[:,1]>=128,mask[:,2]>=128],[2,3],0)
    if not index:
        other=result==0
        r,g,b=rgb.astype(float).T
        gold=(r-b>102)&(g>107)&(b<108)
        skin=(r-b>38)&(z>640)&(r>126)
        result[other]=np.select([gold,skin,g>128],[7,4,5],6)[other]
    return result

names=['Face and ears','Dress','Hair','Brows','Body skin','Linen','Leather and cord','Brass']
def balance(i,part,levels=(1,2,3)):
    global ramps
    ramps=cfg['materials'][i]['ramps']
    atlas=np.load(P/f'work/{part}_uv.npz')
    root=P/'textures/graded'
    colors=base/'graded' if frozen else root
    rgb=np.array(Image.open(colors/f'{part}_basecolor.png'))
    mask=np.array(Image.open(root/f'{part}_mask.png'))
    f,xyz,ok=sample(part,len(rgb))
    t=f[ok]
    w=density(atlas['positions'],atlas['uv'])[t]
    rgb,mask=rgb[ok],mask[ok]
    labels=group(rgb,mask,xyz[ok],i)
    if i:
        # Project the two eyes and mouth in the bind front plane. Closest surface
        # projection alone slides onto the socket when a lid edge collapses.
        px,py,pz=xyz[ok].T
        face=(py<-50)&(abs(px)<57)&(pz>1465)&(pz<1620)
        front=cKDTree(xyz[ok][face][:,[0,2]])
        pigment=rgb[face]
        dye=mask[face]
    targets={}
    for tag in np.unique(labels):
        k=labels==tag
        targets[tag]=mean(rgb[k],w[k]),measures(rgb[k],w[k],mask[k])
        record[names[tag]]={'0':targets[tag][1].round(4).tolist()}
    for level in levels:
        prefix=f'lod{level}_p{i}'
        def read(kind):return np.array(Image.open(src/f'{prefix}_{kind}.png'))
        albedo,mask,orm,normal=map(read,['basecolor','mask','mr','normal'])
        n=len(albedo)
        shutil.copyfile(src/f'lod{level}.npz',dest/f'lod{level}.npz')
        data=np.load(src/f'lod{level}.npz')
        pr=doc['meshes'][level]['primitives'][i]
        tri,uv=unwrapped_uvs(doc,buf,pr,i,data)
        pos=floats(doc,buf,pr['attributes']['POSITION'])[tri]
        t,x,y,b=rasterize(uv,n)
        pt=np.einsum('ik,ikj->ij',b,pos[t])[:,[0,2,1]]*[1000,-1000,1000]
        px,py,pz=pt.T
        if i and level>=2:
            eyes=(abs(px)<51)&(pz>1557)&(pz<1604)
            lips=(abs(px)<29)&(pz>1496)&(pz<1522)
            patch=(eyes|lips)&(py<-62)
            dst=y[patch],x[patch]
            dist,near=front.query(pt[patch][:,[0,2]],k=12 if level==2 else 32)
            assert len(near)>60 and dist[:,0].max()<2
            albedo[dst]=np.rint(pigment[near].mean(1))
            mask[dst]=np.rint(dye[near].mean(1))
            normal[dst]=[128,128,255]
            orm[dst[0],dst[1],0]=np.maximum(orm[dst[0],dst[1],0],219)
        if not i:
            # Thin layers project onto one another along the slit. Locate the surviving
            # linen and belt from their retained source vertices on both sides of UV seams.
            source=np.load(P/'work/bound.npz')
            dist,ids=cKDTree(source['v']).query(pos[:,:,[0,2,1]]*[1,-1,1])
            assert dist.max()<2e-7
            def on(part):
                faces=source['tri'][np.isin(source['tag'],part.split())]
                return np.isin(ids,faces).all(1)[t]
            linen=on('Petticoat Ruffle') & (py<0)
            spill=linen & ((mask[y,x,0]>0)|(albedo[y,x,1]<152))
            albedo[y[spill],x[spill]]=[211,209,213]
            mask[y[linen],x[linen]]=0
            orm[y[spill],x[spill]]=[246,213,0]
            normal[y[spill],x[spill]]=[128,128,255]
            leather=on('Belt')
            if level>=2:
                # The frame replaces its socket on the reduced belt. Preserve its slant
                # and a two-texel minimum stroke on the low-resolution atlas.
                u,v=abs(px),abs(pz+.16*px-1069.4)
                frame=(u<28)&(v<25)&(py<-90)
                leather|=frame
                stroke=frame&((u>16)|(v>14))
                assert stroke.any()
            mask[y[leather],x[leather]]=0
            gray=albedo[y[leather],x[leather]]@LUMA
            albedo[y[leather],x[leather]]=np.rint(gray.clip(15,34)[:,None]*[1.04,.98,.93])
            if level>=2:
                albedo[y[stroke],x[stroke]]=[224,170,75]
                normal[y[frame],x[frame]]=[128,128,255]
                orm[y[stroke],x[stroke]]=[240,158,0]
        if frozen:
            # S5 only changes albedo and tangent normals. Measure with the installed masks.
            mask=np.array(Image.open(P/f'work/s4/balanced/{prefix}_mask.png'))
        labels=np.full((n,n),-1)
        labels[y,x]=group(albedo[y,x],mask[y,x],pt,i)
        weight=np.zeros((n,n))
        weight[y,x]=density(pos,uv)[t]
        channels=np.dstack([srgb_to_linear(albedo/255.),orm,normal/127.5-1])
        for tag,(avg,ref) in targets.items():
            k=labels==tag
            assert k.any(),(part,level,tag)
            w=weight[k]
            sigma=.43 if level==1 else {0:.48,1:1.28,2:1.04,3:.62,5:.8,7:.34}.get(tag,.78)
            if level==3 and tag==7:sigma=.32
            weighted=(weight*k)[...,None]
            blur=gaussian_filter(weighted*channels,(sigma,sigma,0))[k]
            values=blur/gaussian_filter(weighted,(sigma,sigma,0))[k]
            color=255*linear_to_srgb(values[:,:3])
            color+=avg-mean(color,w)
            # Averaging the highlights darkens the nonlinear black ramps, most at distance.
            # Compensate in the shared base colour before measuring every dye.
            if tag==2:
                # Restore lost strand contrast so the blonde stays below clipping
                # while the black ramps retain the sheen.
                color=avg+(color-avg)*[1.12,1.22,1.30][level-1]+[.5,.7,.8][level-1]
            if tag==3 and not frozen:
                # The few remaining brow samples are mostly edges. Restore their effective
                # pigment coverage after filtering, matching the darkest dye in linear light.
                pigment_rgb=color.clip(0,255).round().astype('u1')
                dye_mask=mask[k].copy()
                loss=np.maximum(255.-dye_mask[:,2],1)
                lo,hi=0.,32.
                for _ in range(16):
                    scale=(lo+hi)*.5
                    dye_mask[:,2]=255-np.clip(loss*scale,0,127).round()
                    test=mean(255*apply(pigment_rgb/255,dye_mask/255,ramps['m342_ba']),w)
                    if test@LUMA>ref[3]@LUMA:hi=scale
                    else:lo=scale
                mask[k]=dye_mask
            albedo[k]=color.round().clip(0,255)
            orm[k]=values[:,3:6].round().clip(0,255)
            vec=values[:,6:9]
            vec/=np.linalg.norm(vec,axis=1,keepdims=True)
            normal[k]=np.rint(127.5*(vec+1))
            result=measures(albedo[k],w,mask[k])
            pct=abs(result/ref-1)*100
            info=record[names[tag]]
            info[str(level)]=result.round(4).tolist()
            info[f'worst_{level}']=round(float(pct.max()),4)
            print(names[tag],level,int(k.sum()),round(pct.max(),2),flush=True)
        for kind,image in [('basecolor',albedo),('mr',orm),('normal',normal),('mask',mask)]:
            Image.fromarray(pad(image,labels>=0)).save(dest/f'{prefix}_{kind}.png')
if __name__=='__main__':
    assert SUPERSAMPLE==4
    args=sys.argv[2:] if frozen else sys.argv[1:]
    for i,part in enumerate(('body','head')):balance(i,part,tuple(map(int,args)) or (1,2,3))
    if args:sys.exit(0)
    report=P/('review/s5/means.json' if frozen else 'review/lods/means.json')
    report.write_text(json.dumps(record,indent=2))
    assert max(v[k] for v in record.values() for k in v if k.startswith('worst_'))<3
