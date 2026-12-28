"""spare.py: AO, colour and source share of the spare arrows and of the collar's rim"""
import numpy as np, sets, raster
from PIL import Image
P=sets.P; R=raster.load('Bow',1024); n=np.array(sets.names()); ao=np.asarray(Image.open(P/'work/Bow_ao.png').convert('L').resize((1024,1024))); c=np.asarray(Image.open(P/'work/maps/m628_bow_basecolor.png').convert('RGB')); o=np.asarray(Image.open(P/'work/maps/m628_bow_orm.png').convert('RGB').resize((1024,1024))); nm=np.asarray(Image.open(P/'work/maps/m628_bow_normal.png').convert('RGB').resize((1024,1024)))
q=np.load(P/'work/frozen/geo_Bow.npz'); M=np.array(sets.MATS)[q['mat']]
for part in ('Bow.Spare','Bow.Arrow','Bow.Limb'):
    for mt in ('shaft','feather','limb'):
        k=(R['face']>=0); k&=(n[R['part']]==part)&(M[R['face']]==mt)
        if k.any(): print(part,mt,k.sum(),'ao pct',np.percentile(ao[k],[5,25,50,75]),'colour',np.median(c[k],0),'orm',np.median(o[k],0),'normal',np.median(nm[k],0),'|n|',np.linalg.norm(q['n'][(M==mt)&(n[q['part']]==part)],axis=2).min())
V,F=q['v'],q['f']; fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12
for part in ('Bow.Spare','Bow.Arrow','Bow.Limb'):
    k=n[q['part']]==part; a=np.einsum('ij,ikj->ik',fn[k],q['n'][k]); print(part,'faces',k.sum(),'corner normal . face normal: min',a.min().round(2),'share negative',(a<0).mean().round(3)); uv=q['uv'][k]; ar=np.cross(uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]); print('  uv area negative',(ar<0).mean(),'zero',(abs(ar)<1e-9).mean())
