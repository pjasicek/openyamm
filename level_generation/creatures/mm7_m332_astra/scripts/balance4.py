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
cfg=json.loads((P/'textures/final/ramps.json').read_text())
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
    # Area-weight repeated samples once per unique base colour under the hose mask.
    if np.all(mask[:,0]==255):
        rgb,which=np.unique(rgb,axis=0,return_inverse=True)
        weight=np.bincount(which.ravel(),weights=weight)
        mask=mask[:len(rgb)]
    x=rgb/255.
    w=mask/255.
    return np.array([mean(255*apply(x,w,stops),weight) for stops in ramps.values()])

def group(rgb,mask,xyz,index):
    x,y,z=xyz.T
    r,g,b=rgb.astype(float).T
    if index: return np.where(mask[:,1]>=128,2,0)
    return np.select([mask[:,0]>=128,z<146,(r-b>88)&(g>88)&(b<96),b>92,
                      (x<-123)&(x>-247)&(z<1164)&(z>812)&(r<55)&(b<40)],
                     [1,3,4,5,6],7)

names=['Face and neck','Hose','Hair and brows','Shoes','Brass','Exposed body skin','Sheath and grip','Leather and cords']
def cross_lacing(px,py,pz,albedo,mask,x,y,level):
    # The crossed strips are less than one pixel thick at the two far switches.
    # Trace the centre of each woven strip from its own LOD0 rows, with a soft edge.
    d=np.load(P/'work/bound.npz')
    cords=d['tri'][d['tag']=='Lace'].reshape(10,40,3)
    patch=(abs(px)<49)&(py<-98)&(pz>1115)&(pz<1390)
    pts=np.column_stack([px[patch],pz[patch]])
    dist=np.full(len(pts),np.inf)
    for strip in cords:
        ends=[]
        for i in [8,24]:
            end=np.intersect1d(strip[i:i+8],strip[i+8:i+16])
            assert len(end)==4
            ends.append(d['v'][end].mean(0)[[0,2]]*1000)
        a,b=ends
        uv=b-a
        u=np.clip((pts-a)@uv/(uv@uv),-.43,1.43)
        dist=np.minimum(dist,np.linalg.norm(pts-a-u[:,None]*uv,axis=1))
    fade=1.6 if level==2 else 3.2
    coverage=np.clip(.5+(3-dist)/(2*fade),0,1)
    dst=y[patch],x[patch]
    rgb=albedo[dst].astype(float)
    # The projection can also hit the original elevated cords under the new surface.
    chest=abs(pts[:,0])<np.interp(pts[:,1],[1115,1225,1335,1390],[16,21,29,39])-3
    rgb[chest&(rgb[:,0]<150)]=[195,143,118]
    albedo[dst]=np.rint(rgb+coverage[:,None]*([65,35,20]-rgb))
    mask[dst]=0

def balance(i,part,levels=(1,2,3)):
    global ramps
    ramps=cfg['materials'][i]['ramps']
    atlas=np.load(P/f'work/{part}_uv.npz')
    root=P/'textures/final'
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
        face=(py<-74)&(abs(px)<57)&(pz>1537)&(pz<1662)
        front=cKDTree(xyz[ok][face][:,[0,2]])
        pigment=rgb[face]
        dye=mask[face]
    else:
        # Match far points to the original surface where extended UVs cross
        # material seams. Keep the woven hose, laces and belt outside this repair.
        arm=(abs(xyz[ok][:,0])>85)&(xyz[ok][:,2]>902)
        sample_tree=cKDTree(xyz[ok][arm])
        samples=rgb[arm]
        original=xyz[ok][arm]
        skin=samples[:,2]>92
        skin_tree=cKDTree(original[skin])
        mesh=np.load(P/'work/surface.npz')
        rings=json.loads((P/'work/sections.json').read_text())['arms']
        edge=np.full(len(mesh['v']),-1.)
        for start,end,rows in rings:
            edge[start:end]=1
            edge[rows[0]]=-1
            edge[rows[1]]=0
        vertices=cKDTree(mesh['v'])
    targets={}
    for tag in np.unique(labels):
        k=labels==tag
        if tag==2:
            # Thin dark roots and bright strands are lost at low resolution.
            # Match the area distribution of the dye input before the nonlinear lookup.
            def distribution(color,weight):
                value=linear_to_srgb(srgb_to_linear(color/255.)@LUMA)*255
                order=np.argsort(value)
                cdf=(np.cumsum(weight[order])-.5*weight[order])/weight.sum()
                return value,order,cdf
            carrier,idx,quantiles=distribution(rgb[k],w[k])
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
        if i:
            eyes=(abs(px)<49)&(pz>1611)&(pz<1654)
            lips=(abs(px)<27)&(pz>1546)&(pz<1574)
            patch=(eyes|lips)&(py<-80)
            dst=y[patch],x[patch]
            dist,near=front.query(pt[patch][:,[0,2]],k=[5,12,23][level-1])
            assert len(near)>20 and dist[:,0].max()<2
            albedo[dst]=np.rint(pigment[near].mean(1))
            mask[dst]=np.rint(dye[near].mean(1))
            normal[dst]=[128,128,255]
            orm[dst[0],dst[1],0]=np.maximum(orm[dst[0],dst[1],0],219)
        if not i:
            arm=((abs(px)>115)&(pz>1100))|((abs(px)>282)&(pz>925))
            d,near=sample_tree.query(pt[arm],k=7)
            paint=np.median(samples[near],axis=1)
            u=abs(px[arm])
            # A nearest point can jump across a folded armhole. Follow the
            # original sewn ring through the reduced triangles on either side.
            corner=pos[:,:,[0,2,1]]*[1000,-1000,1000]
            dist,idx=vertices.query(corner)
            assert dist.max()<.002
            side=np.sum(edge[idx[t[arm]]]*b[arm],axis=1)
            shoulder=pz[arm]>1190
            offset=pz[arm]-1299-.44*(u-221)
            band=shoulder&(px[arm]<0)&(offset<=0)&(offset>=-40)&(side>0)
            leather=shoulder&((side<=0)|band)&(paint[:,2]>89)
            bare=shoulder&~band&(side>0)&(paint[:,2]<=92)
            paint[leather]=[77,43,25]
            _,near=skin_tree.query(pt[arm][bare],k=7)
            paint[bare]=np.median(samples[skin][near],axis=1)
            albedo[y[arm],x[arm]]=paint
            mask[y[arm],x[arm]]=0
            normal[y[arm],x[arm]]=[128,128,255]
            waist=(abs(px)<156)&(pz>976)&(pz<1012)
            hose=waist&(pz<1009)&(py>-125)
            albedo[y[hose],x[hose]]=130
            mask[y[hose],x[hose]]=[255,0,0,0]
        if not i and level>=2:cross_lacing(px,py,pz,albedo,mask,x,y,level)
        labels=np.full((n,n),-1)
        labels[y,x]=group(albedo[y,x],mask[y,x],pt,i)
        weight=np.zeros((n,n))
        weight[y,x]=density(pos,uv)[t]
        channels=np.dstack([srgb_to_linear(albedo/255.),orm,normal/127.5-1])
        for tag,(avg,ref) in targets.items():
            k=labels==tag
            assert k.any(),(part,level,tag)
            w=weight[k]
            sigma=.4 if level==1 else {0:.46,1:1.04,2:.72,4:.32,5:.46,7:.34}.get(tag,.64)
            weighted=(weight*k)[...,None]
            blur=gaussian_filter(weighted*channels,(sigma,sigma,0))[k]
            values=blur/gaussian_filter(weighted,(sigma,sigma,0))[k]
            color=255*linear_to_srgb(values[:,:3])
            color+=avg-mean(color,w)
            # Averaging the highlights darkens the nonlinear black ramps, most at distance.
            # Compensate in the shared base colour before measuring every dye.
            if tag==2:
                value,order,cdf=distribution(color.clip(1,255),w)
                target=np.interp(cdf,quantiles,carrier[idx])
                color[order]+=np.clip(target-value[order],-30,30)[:,None]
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
    for i,part in enumerate(('body','head')):balance(i,part)
    (P/'review/lods/means.json').write_text(json.dumps(record,indent=2))
    assert max(v[k] for v in record.values() for k in v if k.startswith('worst_'))<3
