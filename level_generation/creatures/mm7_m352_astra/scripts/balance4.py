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
base=P/'work/s4'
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
    # Area-weight repeated samples once per unique base colour under the wool mask.
    if np.all(mask[:,0]==255):
        rgb,which=np.unique(rgb,axis=0,return_inverse=True)
        weight=np.bincount(which.ravel(),weights=weight)
        mask=mask[:len(rgb)]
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
        result[other]=np.select([z[other]<147,z[other]<745,abs(x[other])>232],
                                    [4,5,6],7)
        # Studs transfer as highlights on the cuff, collar and belt.
        result[other&(z>939)&(rgb[:,0].astype(int)-rgb[:,2]>97)&(rgb[:,1]>115)&(rgb[:,2]<102)]=8
    return result

names=['Skin','Tunic','Hair','Beard','Shoes','Trousers','Arms','Leather and steel','Brass']
def balance(i,part,levels=(1,2,3)):
    global ramps
    ramps=cfg['materials'][i]['ramps']
    atlas=np.load(P/f'work/{part}_uv.npz')
    root=P/'textures/graded'
    rgb=np.array(Image.open(root/f'{part}_basecolor.png'))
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
        face=(py<-57)&(abs(px)<55)&(pz>1453)&(pz<1565)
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
            eyes=(abs(px)<49)&(pz>1524)&(pz<1561)
            lips=(abs(px)<27)&(pz>1460)&(pz<1485)
            patch=(eyes|lips)&(py<-62)
            dst=y[patch],x[patch]
            dist,near=front.query(pt[patch][:,[0,2]],k=12 if level==2 else 32)
            assert len(near)>60 and dist[:,0].max()<2
            albedo[dst]=np.rint(pigment[near].mean(1))
            mask[dst]=np.rint(dye[near].mean(1))
            normal[dst]=[128,128,255]
            orm[dst[0],dst[1],0]=np.maximum(orm[dst[0],dst[1],0],219)
        if level==3 and not i:
            # At 72 px the belt is under two pixels high, with one continuous
            # opaque backing. Paint the frame on the new strip in bind space.
            # Coarse sleeve corners may project through a cuff onto the forearm.
            # Locate the outer fabric from its retained vertices, across UV seams.
            source=np.load(P/'work/bound.npz')
            ids=cKDTree(source['v']).query(pos[:,:,[0,2,1]]*[1,-1,1])[1]
            cloth=source['tri'][np.isin(source['tag'],['Cuff','Sleeve','Binding','Lining','Brass'])]
            sleeve=np.isin(ids,cloth).all(1)[t]&(abs(px)>190)&(pz>920)
            gold=(albedo[y,x,0].astype(int)-albedo[y,x,2]>104)&(albedo[y,x,2]<90)
            spill=sleeve&(mask[y,x,0]<225)&~gold
            assert sleeve.any()
            albedo[y[spill],x[spill]]=[129]*3
            mask[y[spill],x[spill],0]=255
            orm[y[spill],x[spill]]=[244,210,0]
            normal[y[spill],x[spill]]=[128,128,255]
            height=pos[t,:,1]
            ring=(np.isclose(height,.989)|np.isclose(height,1.028)).all(1)
            assert len(np.unique(t[ring]))>=40
            u,v=abs(px),abs(pz-1008.5)
            buckle=ring&(u<25)&(v<19)&(py<-113)
            edge=buckle&((u>16)|(v>10))
            assert edge.any()
            albedo[y[ring],x[ring]]=[124,72,39]
            albedo[y[edge],x[edge]]=[181,174,157]
            mask[y[ring],x[ring]]=0
            orm[y[ring],x[ring]]=[242,175,0]
            coat=(pz>718)&(pz<1400)&(u<240)
            normal[y[coat],x[coat]]=[128,128,255]
            # Do not project inset belt faces across the adjacent skirt triangles.
            bleed=(~ring)&(u<152)&(v<52)&((px<65)|(px>131)|(py>0))&(mask[y,x,0]<225)
            albedo[y[bleed],x[bleed]]=[125]*3
            mask[y[bleed],x[bleed],0]=255
            orm[y[bleed],x[bleed]]=[232,207,0]
        labels=np.full((n,n),-1)
        labels[y,x]=group(albedo[y,x],mask[y,x],pt,i)
        weight=np.zeros((n,n))
        weight[y,x]=density(pos,uv)[t]
        channels=np.dstack([srgb_to_linear(albedo/255.),orm,normal/127.5-1])
        for tag,(avg,ref) in targets.items():
            k=labels==tag
            assert k.any(),(part,level,tag)
            w=weight[k]
            sigma=.43 if level==1 else {0:.48,1:1.28,2:1.04,3:.62,5:1.1,8:.34}.get(tag,.78)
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
            if tag==3:color+=1.25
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
        if not i and level==2:
            # Remove the old split tangents only on the chest and sleeve join.
            chest=(pz>1090)&(pz<1395)&(abs(px)<263)&(labels[y,x]==1)
            assert chest.sum()>500
            normal[y[chest],x[chest]]=[128,128,255]
        for kind,image in [('basecolor',albedo),('mr',orm),('normal',normal),('mask',mask)]:
            Image.fromarray(pad(image,labels>=0)).save(dest/f'{prefix}_{kind}.png')
if __name__=='__main__':
    assert SUPERSAMPLE==4
    for i,part in enumerate(('body','head')):balance(i,part)
    (P/'review/lods/means.json').write_text(json.dumps(record,indent=2))
    assert max(v[k] for v in record.values() for k in v if k.startswith('worst_'))<3
