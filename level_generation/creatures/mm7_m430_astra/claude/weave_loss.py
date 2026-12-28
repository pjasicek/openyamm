"""Where did the weave of work/s4/cloth_paint.png go? Read-only over Astra's frozen inputs (scripts/bake.py, project.py, finish_paint.py).
Everything is measured on the same texels of Body_BaseColor: high-pass (sigma 2.5 texels) of the luma, sd and correlation with the painted sheet."""
import sys
sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts')
import project as pj
from bake import *
from bvh import ss
from scipy.ndimage import map_coordinates,gaussian_filter
size,y,x,p,N,col,label,uv,f,idx=pixels('Body')
cloth=np.isin(label,'Skirt Wrap LCuff RCuff LTails RTails LSleeve RSleeve LInside RInside Lining'.split())
outer=cloth&~np.isin(label,['Lining','LInside','RInside'])
tri3=bind[f];uvt=uv*size
A3=np.linalg.norm(np.cross(tri3[:,1]-tri3[:,0],tri3[:,2]-tri3[:,0]),axis=1)
e1=uvt[:,1]-uvt[:,0];e2=uvt[:,2]-uvt[:,0];A2=abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])
lab=labels[np.load(W/'frozen/Body.npz')['fid']]
print('texels per metre (sqrt area) by part:')
for k in np.unique(lab):
    m=lab==k;print('  %-8s %6.0f px/m  %5.1f %% of the used atlas'%(k,(A2[m].sum()/A3[m].sum())**.5,100*A2[m].sum()/A2.sum()))
samples=np.load(W/'s4/Body_samples.npz');art=samples['color'];conf=samples['confidence']
valid=ss(.001,.12,conf)
print('outer cloth: texels no camera saw (confidence<.003) %.1f %%, weak (<.35) %.1f %%'%(100*(conf[outer]<.003).mean(),100*(conf[outer]<.35).mean()))
w3=np.array([.299,.587,.114])
def hp(val,sel,s=2.5):
    im=np.zeros((size,size));m=np.zeros((size,size));im[y[sel],x[sel]]=val[sel];m[y[sel],x[sel]]=1
    lo=gaussian_filter(im,s)/np.maximum(gaussian_filter(m,s),1e-6)
    return (im-lo)[y,x]
# direct sheet samples of the front and back cloth tiles
im=np.asarray(Image.open(W/'s4/cloth_paint.png').convert('RGB')).astype('f');h=len(im)
direct=np.full(len(p),np.nan);dens=[]
for k,(mask,c,span,az,el) in enumerate(sets['cloth']):
    print('sheet tile',k,'%.0f px/m'%(h/2/span))
    basis=Rotation.from_euler('ZX',[az,el],degrees=True).as_matrix()[:,[0,2,1]]
    cosv=-N@basis[:,2];v=(p-c)@basis;box=.5+v[:,:2]*[1,-1]/span
    ok=(cosv>.75)&outer&(abs(box-.5).max(1)<.46)&(conf>.3)
    if k>1:ok&=p[:,2]<.72
    else:ok&=p[:,2]>.72
    co=((box[ok]+[k%2,k//2])*h/2-.5).T[::-1]
    direct[ok]=np.stack([map_coordinates(im[:,:,j],co,order=1) for j in range(3)],1)@w3
sel=np.isfinite(direct)
X,Y,Z=p.T
rng=np.random.default_rng(430);cloud=rng.normal(size=(84,84,84)).astype('f')
def noise(fr):return map_coordinates(cloud,(p*fr).T,order=1,mode='grid-wrap')
macro=noise(9);mottle=noise(47);grain=noise(243)
nap=map_coordinates(cloud,(p*[266,236,132]).T,order=1,mode='grid-wrap')
painted=art@[.30,.58,.12]
base=107-4+9*macro+6*mottle
front=ss(-.07,-.12,Y)*ss(.128,.058,abs(X-.01));clear=front*ss(.72,.80,Z)*ss(1.34,1.22,Z)*np.isin(label,['Wrap','Skirt'])
weight=.85*valid*ss(.15,.295,Z+.028*macro)*(1-clear)
s2=base+weight*(np.clip(painted,32,189)-base)
s3=s2+(6+11*ss(.08,.02,Z+.03*grain))*grain+5*nap+4*mottle
final=np.asarray(Image.open(P/'textures/Body_BaseColor.png').convert('RGB')).astype('f')[y,x]@w3
ref=hp(np.nan_to_num(direct),sel)
for name,zz in [('all seen cloth',(0,9)),('skirt above the hem, Z .35-.70',(.35,.70)),('chest and belly, front, Z .8-1.3',(.8,1.3)),('hem Z<.15',(0,.15))]:
    k=sel&(Z>zz[0])&(Z<zz[1])
    if 'front' in name:k&=Y<-.05
    if not k.any():continue
    print('\n%s (%d texels, mean paint weight %.2f)'%(name,k.sum(),weight[k].mean()))
    for t,v in [('sheet, sampled directly',direct),('blended projection',painted),('mixed with the flat colour',s2),('plus generated grain',s3),('final PNG',final)]:
        q=ref if t.startswith('sheet') else hp(np.nan_to_num(v),sel)
        print('  %-28s detail sd %5.2f   correlation with the sheet %.2f   sheet detail kept %3.0f %%'%(t,q[k].std(),np.corrcoef(q[k],ref[k])[0,1],100*(q[k]*ref[k]).sum()/(ref[k]**2).sum()))
nd=np.asarray(Image.open(P/'textures/Body_Normal.png').convert('RGB')).astype('f')[y,x]/127.5-1
print('normal map: tilt sd over outer cloth, x %.3f y %.3f; of it generated noise .052*grain + .040*noise(410) = %.3f'%(nd[outer,0].std(),nd[outer,1].std(),(.052**2+.040**2)**.5))
