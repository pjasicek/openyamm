"""Audit UV centres and render the visible triangles through the same linear ramp as the shader."""
import sys,json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from texels import P,tier,sample,neck_distance
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply,LUMA
from gutter_fill import coverage
tex=P/'textures'
w=P/'work'
d=np.load(w/'bound.npz')
V=np.load(w/'Standing_actual.npy')[0]
T=d['tri']
D=np.isin(d['tag'],tier)
U=np.zeros((*T.shape,2))
config=json.loads((tex/'fmp_ramps.json').read_text())
parts={}
report={'sets':{},'renders':{}}
for i,(part,size) in enumerate([('body',2048),('head',1024)]):
    a=np.load(w/f'{part}_uv.npz')
    uv=a['uv'].copy()
    uv[:,:,1]=1-uv[:,:,1]
    U[a['which']]=uv
    region=D[a['which']]
    stem=config['materials'][i]['prefix']
    mask=np.array(Image.open(tex/f'{stem}_region_mask.png'))[:,:,0]
    rgb=np.array(Image.open(tex/f'{stem}_basecolor.png'))[:,:,:3]
    assert set(np.unique(mask))=={0,255}
    parts[part]=rgb,mask
    pos=coverage(uv[region],1024,1024)
    neg=coverage(uv[~region],1024,1024)
    assert not (pos&neg).any()
    off=(pos&(mask!=255))|(neg&(mask!=0))
    f,p,valid=sample(part,size)
    neck=(a['tags']=='Neck')[f]&valid
    patch=rgb[neck][neck_distance(p[neck])<4]
    stats=report['sets'][part]=dict(faces=int(region.sum()),tags=sorted(set(a['tags'][region].tolist())),mask_pixels=int(pos.sum()),
        missed=int((pos&(mask!=255)).sum()),spill=int((neg&(mask!=0)).sum()),border=patch.mean(0).tolist())
    print(part,stats,flush=True)
    stats['dyes']={}
    for variant,ramps in config['materials'][i]['ramps'].items():
        base=rgb[valid&region[f]]/255.
        dyed=255*apply(base[:,None],np.ones_like(base[:,None]),ramps)[:,0]
        r,g,b=dyed.T
        ok={'a':(b>=r)&(r>g)&(b-g<37),'b':(b>r+42)&(b>g),'c':(r>g+33)&(g>b)}[variant[-1]]
        stats['dyes'][variant]=[len(base),int((~ok).sum())]
        print(variant,stats['dyes'][variant])
    assert not off.any() and all(v[1]==0 for v in stats['dyes'].values())
border=np.array([v['border'] for v in report['sets'].values()])
report['difference']=np.abs(np.diff(border,axis=0)[0]).tolist()
assert max(report['difference'])<=3

# Unlit, opaque ID and UV passes avoid confusing blue skylight with dye.
import ctypes as ct
draw=ct.CDLL(str(w/'clay.so')).drawClay
draw.argtypes=[ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p]
draw.restype=None
def raster(points,value):
    q=np.ascontiguousarray(np.dstack((points,value)),dtype='f')
    z=np.full((2048,1240),np.inf,dtype='f')
    image=np.full_like(z,-1)
    draw(z.shape[1],z.shape[0],image.ctypes.data,z.ctypes.data,len(T),q.ctypes.data)
    return image

def read(data,uv):
    coords=(uv[:,::-1]*data.shape[:2]-.5).T
    return map_coordinates(data.astype('f'),coords,order=1,mode='nearest')/255.

for key,yaw,pitch in [('front',0,0),('side',68,0),('rear',170,-10),('below',26,-42)]:
    a,b=np.radians([yaw,pitch])
    right=np.array([np.cos(a),np.sin(a),0])
    eye=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
    down=np.cross(right,eye)
    points=(V[T]-[0,0,825])@np.stack([right,down,-eye],1)*1.14+[620,1024,0]
    index=raster(points,np.repeat(np.arange(len(T))[:,None],3,1)).astype(int)
    visible=index>=0
    f=index[visible]
    uv=np.stack([raster(points,u)[visible] for u in U.transpose(2,0,1)],1)
    re=report['renders'][key]={}
    for i,part in enumerate(['body','head']):
        m=d['head'][f]==i
        rgb,mask=parts[part]
        channel=read(mask,uv[m])
        want=D[f[m]]
        dye=channel[want]
        base=np.stack([read(im,uv[m][want]) for im in rgb.transpose(2,0,1)],1)
        result=re[part]=dict(pixels=len(dye),min_mask=float(dye.min()),max_spill=float(channel[~want].max()),wrong={})
        for name,ramps in config['materials'][i]['ramps'].items():
            mixed=255*apply(base[:,None],dye[:,None,None],ramps)[:,0]
            r,g,b=mixed.T
            passed={'a':(b>=r)&(r>g)&(b-g<37),'b':(b>r+42)&(b>g),'c':(r>g+33)&(g>b)}[name[-1]]
            result['wrong'][name]=int((~passed).sum())
        print(key,part,result,flush=True)
(P/('review/s4c/dye.json' if 's4c' in sys.argv else 'review/s3b/dye.json')).write_text(json.dumps(report,indent=2))
for view in report['renders'].values():
    for row in view.values():
        assert not any(row['wrong'].values()) and row['min_mask']>.998 and row['max_spill']<.002
