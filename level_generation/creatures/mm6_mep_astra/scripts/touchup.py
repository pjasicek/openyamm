"""Filter the transferred weave within skin only. Follow the actual uneven trouser fold."""
import sys,json,shutil,hashlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from texels import P,sample
sys.path.insert(0,str(P.parent/'claude_shared'))
import gutter_fill
w=P/'work'
dest=w/'s4/maps'
repo=P/'review/s4'
for f,h in json.loads((P/'review/s3/freeze.json').read_text()).items():
    assert hashlib.sha256((P/f).read_bytes()).hexdigest()==h
shutil.copytree(P/'textures',dest,dirs_exist_ok=True)
uv=gutter_fill.uv_triangles(w/'body.glb')
a=np.load(w/'body_uv.npz')
tags=a['tags']
result={}
for kind,n in [('basecolor',2048),('normal',1024)]:
    path=dest/f'mep_{kind}.png'
    old=np.array(Image.open(path))
    rgb=old.astype('f')
    face,xyz,inside=sample('body',n)
    skin=np.isin(tags,['Arm','Hand','Shin','Foot'])[face]
    if kind=='basecolor':
        weight=skin.astype('f')
        low=nd.gaussian_filter(rgb*weight[:,:,None],(2,2,0))[skin]
        low/=nd.gaussian_filter(weight,2)[skin,None]
        rgb[skin]+=.67*np.clip(low-rgb[skin],-19,19)
        def vertices(tag):return set(map(tuple,a['positions'][tags==tag].reshape(-1,3)))
        ring=np.array(sorted(vertices('Roll')&vertices('Trousers')))*1000
        assert len(ring)==24
        ring=ring[ring[:,0]>0]
        def angle(p):return np.arctan2(abs(p[:,0])-151,20-p[:,1])
        fold=np.isin(tags,['Roll','Trousers'])[face]&(xyz[:,:,2]<360)
        pts=xyz[fold]
        h=pts[:,2]-np.interp(angle(pts),angle(ring),ring[:,2],period=2*np.pi)
        rgb[fold]+=(17*np.exp(-((h+10)/9)**2)-8*np.exp(-((h-4)/8)**2))[:,None]
        assert np.array_equal(old[inside&~(skin|fold)],rgb[inside&~(skin|fold)])
    else:
        normal=rgb[skin]/127.5-1
        normal[:,:2]*=.48
        rgb[skin]=127.5*(1+normal/np.linalg.norm(normal,axis=1,keepdims=True))
    coverage=gutter_fill.coverage(uv,n,n)
    new=gutter_fill.pad(rgb.round().clip(0,255).astype('u1'),coverage)
    if kind=='basecolor':
        def signal(col):
            lum=col@np.array([.2126,.7152,.0722],'f')
            return lum-nd.gaussian_filter(lum,1.3)
        signals=list(map(signal,[old,new]))
        for tag in ['Hand','Foot','Shin','Arm','Roll','Neck']:
            m=nd.binary_erosion(inside&(tags==tag)[face],iterations=3)
            rms=[float(np.std(v[m])) for v in signals]
            delta=(new[m].mean(0)-old[m].mean(0)).round(3)
            result[tag]=dict(rms=rms,delta=delta.tolist())
            if tag in ('Hand','Foot','Shin','Arm'):
                assert max(abs(delta))<1 and .25<rms[1]/rms[0]<.8
            if tag=='Neck':assert np.array_equal(new[m],old[m])
    Image.fromarray(new).save(path)
(repo/'touchup.json').write_text(json.dumps(result,indent=2))
print(result)
