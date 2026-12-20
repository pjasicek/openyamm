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

names=['Skin and features','Vest','Hair','Brows','Boots','Trousers','Linen','Leather and steel','Brass','Hands','White bands']
def group(mask,base):
    return np.select([mask[:,i]>=128 for i in range(3)],[1,2,3],base)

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
    if i:
        base=np.zeros(len(t),int)
    else:
        # Source part at the nearest painted surface. The actual dye coverage
        # takes precedence over triangle names on the rolls and at the hem.
        tags=atlas['tags']
        def part_is(s):return np.isin(tags,s.split())
        parts=np.select([part_is('Boot Shoe Sole Turn'),part_is('Trousers'),
             part_is('Belt Leather Hanger Steel'),part_is('Brass'),part_is('Hand Nail'),
             part_is('Roll Stripe Facing')],[4,5,7,8,9,10],6)
        base=parts[t]
        base[(xyz[ok,2]<535)&(base==6)]=4
        surface=cKDTree(xyz[ok])
        # Preserve the pattern across the collapsed strips by projecting the
        # original lace strokes and their linen backing together.
        for key in ('Lace','Shirt'):
            sel=part_is(key)[t]&(xyz[ok,1]<-90)
            samples=cKDTree(xyz[ok][sel][:,[0,2]]),rgb[sel]
            if key=='Lace':cord=samples
            else:shirt=samples
    labels=group(mask,base)
    if i:
        # Project the two eyes and mouth in the bind front plane. Closest surface
        # projection alone slides onto the socket when a lid edge collapses.
        px,py,pz=xyz[ok].T
        face=(py<-70)&(abs(px)<56)&(pz>1500)&(pz<1620)
        front=cKDTree(xyz[ok][face][:,[0,2]])
        pigment=rgb[face]
        dye=mask[face]
    targets={}
    for tag in np.unique(labels):
        k=labels==tag
        targets[tag]=mean(rgb[k],w[k]),measures(rgb[k],w[k],mask[k])
        if tag==3:brow_opacity=mean(mask[k,2],w[k])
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
            eyes=(abs(px)<46)&(pz>1576)&(pz<1608)
            lips=(abs(px)<27)&(pz>1516)&(pz<1537)
            patch=(eyes|lips)&(py<-90)
            dst=y[patch],x[patch]
            dist,near=front.query(pt[patch][:,[0,2]],k=12 if level==2 else 32)
            assert len(near)>60 and dist[:,0].max()<2
            albedo[dst]=np.rint(pigment[near].mean(1))
            mask[dst]=np.rint(dye[near].mean(1))
            normal[dst]=[128,128,255]
            orm[dst[0],dst[1],0]=np.maximum(orm[dst[0],dst[1],0],219)
        if not i and level>=2:
            patch=(abs(px)<32)&(py<-100)&(pz>1204)&(pz<1375)
            uvp=pt[patch][:,[0,2]]
            dist,j=cord[0].query(uvp,k=12)
            textile=shirt[1][shirt[0].query(uvp,k=25)[1]].mean(1)
            lace=cord[1][j].mean(1)
            tone=(1-dist.mean(1)/[5.,8.][level-2]).clip(0,1)
            dst=y[patch],x[patch]
            albedo[dst]=np.rint(textile+(lace-textile)*tone[:,None])
            normal[dst]=[128,128,255]
            assert len(tone)>20 and tone.max()>.65
        labels=np.full((n,n),-1)
        origin=0 if i else base[surface.query(pt)[1]]
        labels[y,x]=group(mask[y,x],origin)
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
                color=avg+(color-avg)*[1.27,1.56,1.68][level-1]
            if tag==3:
                # Downsampling softens narrow strokes. Restore the covered fraction
                # inside them so the dark eyebrows do not fade towards skin.
                blue=mask[k,2].astype(float)
                factor=(255-brow_opacity)/(255-mean(blue,w))
                if level==3:factor*=.94
                mask[k,2]=np.rint(255-(255-blue)*factor).clip(128,255)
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
