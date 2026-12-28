"""Unwrap each reduced surface, keeping its approved triangle and skin order."""
from guides import *
sys.path.extend(map(str,(P.parent/'claude_shared/xatlas_venv/lib').glob('python*/site-packages')))
import xatlas
def charts(v,f,size):
    atlas=xatlas.Atlas()
    atlas.add_mesh((v*1000).astype('f'),f.astype('uint32'))
    packing=xatlas.PackOptions()
    packing.resolution=size;packing.padding=3;packing.rotate_charts=True
    atlas.generate(pack_options=packing)
    vi,ix,uv=atlas[0]
    assert np.array_equal(vi[ix],f)
    return uv[ix]

for level in [1,2,3]:
    q=np.load(W/f'surface{level}.npz')
    for arm in [True,False]:
        name=('Arm' if arm else 'Body')+str(level)
        size=([0,512,256,128] if arm else [0,1024,512,256])[level]
        fid=np.flatnonzero(q['gear']==arm)
        ids,f=np.unique(q['f'][fid],return_inverse=True)
        uv=charts(q['v'][ids],f.reshape(-1,3),size)
        area=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))/2
        print(name,len(fid),area.min(),area.sum(),flush=True)
        assert np.isfinite(uv).all() and area.min()>0
        np.savez(W/'frozen'/(name+'.npz'),uv=uv,fid=fid,size=size)
