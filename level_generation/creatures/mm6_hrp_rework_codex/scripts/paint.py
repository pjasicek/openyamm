"""Reproject the accepted PBR maps and both native ramp masks onto the rebuilt near charts."""
from pathlib import Path
import copy,json,sys
from scipy.spatial import cKDTree
import numpy as np
from glb import Glb,png
from texlib import raster,corresponding_uv,bilinear,nearest,pad
P=Path(__file__).resolve().parents[1]
# Validate the selected near surface before reprojecting its paint.
trial=P/'work/geometry-trial.json'
if trial.exists() and max(q['max_mm'] for q in json.loads(trial.read_text()))>34:
    import subprocess
    subprocess.run(['bash',P/'scripts/repair_near.sh'],check=True)
g=Glb(P/'work/reduced.glb');d=g.doc
# The accepted mid-level has a different seam graph. Keep its three source UV sets at the authored density.
offset=len(d['materials'])
for mat in d['materials'][:7]:
    clone=copy.deepcopy(mat);clone['name']+='_LOD1';d['materials'].append(clone)
for pr in d['meshes'][1]['primitives']:
    pr['material']+=offset
    for m in pr.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):m['material']+=offset
for i in range(7):
    m=d['materials'][i]
    for dic in [m.get('normalTexture'),m['pbrMetallicRoughness']['baseColorTexture'],
                m['pbrMetallicRoughness']['metallicRoughnessTexture'],m['extras'].get('openyamm_region_mask')]:
        if dic: dic['index']+=len(d['textures']) # original count until new textures are appended
nt=len(d['textures']);ni=len(d['images'])
for i in range(11):
    t=copy.deepcopy(d['textures'][i]);t['source']=ni+i;d['textures'].append(t)
    im=copy.deepcopy(d['images'][i]);im['name']+='_recharted';d['images'].append(im)
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-12)
def basis(xyz,uv):
    du=uv[:,1:]-uv[:,:1];dp=xyz[:,1:]-xyz[:,:1]
    deriv=np.linalg.pinv(du)@dp
    return deriv[:,0],deriv[:,1]
def frame(n,du,dv):
    tan=unit(du-n*(du*n).sum(1,keepdims=True))
    bit=unit(np.cross(n,tan));bit*=np.where((bit*dv).sum(1,keepdims=True)<0,-1.,1.)
    return np.stack((tan,bit,n),axis=2)
# Resolve same-material source triangles by geometry. The collapsed wedge UVs can cross an old chart seam.
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import closest_on_triangles
original=Glb(P/'work/before_rework/mm6_hrp.glb')
stats={}
for lod in range(4):
 for k,pr in enumerate(d['meshes'][lod]['primitives']):
    old={key:g.accessor(a) for key,a in pr['attributes'].items()}
    tr=g.accessor(pr['indices']).reshape(-1,3)
    new=np.load(P/(f'work/chart{k}.npy' if lod==0 else f'work/chart{lod}_{k}.npy')).astype('f4')
    assert len(tr)==len(new)
    original_pr=original.doc['meshes'][0]['primitives'][k]
    otr=original.accessor(original_pr['indices']).reshape(-1,3)
    a=original_pr['attributes']
    sx=original.accessor(a['POSITION'])[otr];su=original.accessor(a['TEXCOORD_0'])[otr];sn=original.accessor(a['NORMAL'])[otr]
    tx=old['POSITION'][tr];tn=old['NORMAL'][tr]
    def facekeys(x):
        return [tuple(sorted(map(tuple,face))) for face in x]
    byface={}
    for i,key in enumerate(facekeys(sx)):byface.setdefault(key,[]).append(i)
    ix=np.full(len(tr),-1)
    reorder=np.tile(np.arange(3),(len(tr),1))
    for j,key in enumerate(facekeys(tx)):
        same=byface.get(key)
        if same:
            ix[j]=max(same,key=lambda i:sn[i].mean(0)@tn[j].mean(0))
            reorder[j]=(tx[j,:,None,:]==sx[ix[j]][None,:,:]).all(-1).argmax(1)
    ti=[0,3,6][k] if lod<2 else [[14,17,21],[25,28,32]][lod-2][k]
    width=original.image(ti).width
    ids,bc=raster(new,width);cov=ids>=0;tids=ids[cov];tw=bc[cov]
    hits=ix[tids];sw=np.zeros_like(tw)
    exact=hits>=0
    sw[np.nonzero(exact)[0][:,None],reorder[tids[exact]]]=tw[exact]
    xyz=(tx[tids]*tw[:,:,None]).sum(1)
    surf=unit(np.cross(sx[:,1]-sx[:,0],sx[:,2]-sx[:,0]))
    destnorm=unit((tn[tids]*tw[:,:,None]).sum(1))
    tree=cKDTree(sx.mean(1));missing=np.where(~exact)[0];dist=[]
    for ii in np.array_split(missing,max(1,len(missing)//4096)):
        if not len(ii):continue
        qq=xyz[ii];near=tree.query(qq,k=24)[1];abc=sx[near].reshape(-1,3,3)
        cp,bary=closest_on_triangles(np.repeat(qq,24,axis=0),*abc.transpose(1,0,2))
        dd=np.linalg.norm(cp.reshape(-1,24,3)-qq[:,None],axis=-1)
        # Disambiguate folded feathers, lips and fingers using their shading normals.
        score=dd+.018*(1-np.einsum('ij,ikj->ik',destnorm[ii],unit(sn[near].mean(2)))).clip(0,2)
        choice=score.argmin(1);r=np.arange(len(ii))
        hits[ii]=near[r,choice];sw[ii]=bary.reshape(-1,24,3)[r,choice];dist.extend(dd[r,choice])
    srcuv=(su[hits]*sw[:,:,None]).sum(1)
    srcnorm=unit((sn[hits]*sw[:,:,None]).sum(1))
    du,dv=basis(sx,su);oldbasis=frame(srcnorm,du[hits],dv[hits])
    du,dv=basis(tx,new);newbasis=frame(destnorm,du[tids],dv[tids])
    originals=[[0,1,2,9],[3,4,5],[6,7,8,10]][k]
    dests=([ni+i for i in originals] if lod==0 else originals if lod==1 else
        [[3,0,1,2],[6,4,5],[10,7,8,9]][k])
    if lod>=2:dests=[i+(11 if lod==2 else 22) for i in dests]
    for i,dest in zip(originals,dests):
        im=np.asarray(original.image(i).convert('RGB')).astype('f4')
        samples=(nearest if i>=9 else bilinear)(im,srcuv)
        if i in (0,3,6):
            world=np.einsum('nij,nj->ni',oldbasis,unit(samples/127.5-1))
            samples=(unit(np.einsum('nji,nj->ni',newbasis,world))+1)*127.5
        out=np.zeros((width,width,3),dtype='u1');out[cov]=samples.round().clip(0,255).astype('u1')
        g.set_image(dest,png(pad(out,cov)))
    rows,back=np.unique(np.c_[tr.flatten(),new.reshape(-1,2)],axis=0,return_inverse=True)
    for key,idx in pr['attributes'].items():g.set_accessor(idx,rows[:,1:] if key=='TEXCOORD_0' else old[key][rows[:,0].astype(int)])
    g.set_accessor(pr['indices'],back.flatten())
    stats[f'{lod}_{k}']=dict(unchanged_triangles=int((ix>=0).sum()),projected_triangles=int((ix<0).sum()),projected_texels=len(missing),distance_mm_p99_max=(np.percentile(dist,[99,100])*1000).tolist() if dist else [0,0])
    print(lod,k,stats[f'{lod}_{k}'],flush=True)
(P/'review/reprojection.json').write_text(json.dumps(stats,indent=2))
g.save(P/'work/repainted.glb')
