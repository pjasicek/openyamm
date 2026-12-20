"""Paint the corneal caps in bind millimetres. Measure lid distances in the two different UV charts."""
import json
import shutil
import sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from texels import P, sample

src, dst = (P/'textures'/s for s in ('s4b','s4c'))
out = P/'review/s4c'
stage = P/'work/s4c'
names = ('m406_head_basecolor.png','m406_head_orm.png')

def mix(a,b,x):
    return a+(np.asarray(b)-a)*np.clip(x[:,None],0,1)

def rail(arc,points):
    t = np.linspace(0,1,80)[None,:,None]
    line = arc[:-1,None]*(1-t)+arc[1:,None]*t
    return cKDTree(line.reshape(-1,2)).query(points)[0]

def frontal(tri,centre,radius,width):
    # Intersect the actual cap with the horizontal plane through the pupil.
    p = tri-centre
    q = np.roll(p,1,1)
    cross = p[:,:,2]*q[:,:,2]<0
    p,q = p[cross],q[cross]
    section = p+p[:,2:]/(p[:,2:]-q[:,2:])*(q-p)
    section = section[np.argsort(section[:,0])]
    x = np.arange(-radius,radius,.001)
    distance = np.hypot(x,np.interp(x,section[:,0],section[:,1]))
    iris,pupil = (x[distance<radius*k] for k in (1,.40))
    fraction = np.ptp(iris)/width
    offset = (iris[0]+iris[-1])/(2*width)
    assert .42<=fraction<=.50 and abs(offset)<=.06 and .37<=np.ptp(pupil)/np.ptp(iris)<=.44
    return dict(front_width_mm=np.ptp(iris),front_fraction=fraction,front_offset=offset,
                front_pupil_fraction=np.ptp(pupil)/np.ptp(iris))

def paint_eye(a,side,f,xyz,rgb,orm):
    pos = a['positions']*1000
    uv = a['uv']*[1024,-1024]+[0,1024]
    # The upper strip inside the rim and the crease above it both have the Lash tag.
    tags = a['tags']
    _,ids = np.unique(pos.reshape(-1,3),axis=0,return_inverse=True)
    ids = ids.reshape(-1,3)
    cap = np.isin(tags,['Eye','Iris','Pupil'])
    cap |= (tags=='Lash') & np.isin(ids,ids[tags=='Iris']).any(1)
    cap &= pos[:,0,0]*side>0
    rim = cap[:,None] & np.isin(ids,ids[tags=='Lid'])
    rim = np.unique(np.column_stack((pos[rim],uv[rim])),axis=0)
    assert len(rim)==24
    rim = rim[np.argsort(side*rim[:,0])]
    upper = rim[[0,*range(1,23,2),23]]
    lower = rim[[0,*range(2,23,2),23]]
    assert (upper[1:-1,2]>lower[1:-1,2]).all()
    lo = np.floor(rim[:,3:].min(0)).astype(int)-9
    hi = np.ceil(rim[:,3:].max(0)).astype(int)+9
    y,x = np.mgrid[lo[1]:hi[1],lo[0]:hi[0]].reshape(2,-1)
    coords = np.stack((x,y),1)+.5
    top = rail(upper[:,3:],coords)
    low = rail(lower[:,3:],coords)
    distance = np.minimum(top,low)
    inside = cap[f[y,x]]
    edit = inside | (distance<=3)
    skin = (distance>3)&(distance<7)&~inside&np.isin(tags[f[y,x]],['Face','Lid','Lash'])
    lid_orm = np.median(orm[y[skin],x[skin]],axis=0)
    skin_value = rgb[y[skin],x[skin]].max(1).mean()
    p = xyz[y,x]
    span = rim[-1,:3]-rim[0,:3]
    centre = np.array([rim[[0,-1],0].mean(),-90.55,1498.95])
    dx,_,dz = (p-centre).T
    # Chord distance follows the steep return of the cornea into both lids.
    radius = 7.12
    radial = np.linalg.norm(p-centre,axis=1)/radius
    u = (p[:,0]-rim[0,0])/span[0]
    corners = abs(2*u-1)
    shadow = np.exp(-(top/3.6)**2)
    sclera = [166,153,140]-(32*shadow+23*corners**2.5+7*np.exp(-low/2))[:,None]
    tear = np.exp(-((u-.078)/.086)**2)
    sclera = mix(sclera,[160,97,83],tear*.82)
    angle = np.arctan2(dz,dx)
    flecks = 6*np.cos(19*angle+radial)+4*np.cos(31*angle-3*radial)+4*np.sin(11*angle)
    iris = [124,83,48]+(flecks-22*dz/radius-22*shadow)[:,None]*[1,.76,.5]
    iris = mix(iris,[58,37,26],(radial-.83)/.11)
    iris = mix(iris,[15,10,9],(.455-radial)/.11)
    glint = np.exp(-((dx+1.53)**2+(dz-1.42)**2)/.48)
    iris = mix(iris,[178,161,137],glint)
    paint = mix(iris,sclera,(radial-.95)/.10)
    paint = np.where(inside[:,None],paint,rgb[y,x])
    # Thin dark upper lashes, warmer translucent lower margin and a soft transition to skin.
    paint = mix(paint,[98,57,45],.75*np.exp(-(low/1.43)**2))
    paint = mix(paint,[45,26,19],np.exp(-(top/1.19)**2))
    rgb[y[edit],x[edit]] = np.rint(paint[edit]).astype('u1')
    orm[y[inside],x[inside]] = lid_orm
    color = rgb[y,x]
    value = color.max(1)
    luma = color@[.2126,.7152,.0722]
    white = inside & (radial>1)
    ring = ~inside & (distance<=2)
    mid = inside & (distance>2)
    rough = orm[y[inside],x[inside],1].mean()/255
    assert np.all(orm[y[inside],x[inside],2]==0) and abs(rough-lid_orm[1]/255)<.10
    assert color[white].max()<=225 and value[white].mean()<=1.45*skin_value
    length = np.linalg.norm(span)
    def lid_depth(lid):
        point = [np.interp(side*centre[0],side*lid[:,0],c) for c in lid[:,:3].T]
        return np.linalg.norm(point-centre)
    cover = .5-lid_depth(upper)/(2*radius)
    gap = lid_depth(lower)-radius
    ratio = 2*radius/length
    offset = (centre[0]-rim[0,0])/span[0]-.5
    assert .42<=ratio<=.50 and abs(offset)<=.06 and .15<=cover<=.25 and 0<=gap<.5
    record = dict(centre_mm=centre.tolist(),span_mm=length,diameter_mm=radius*2,diameter_fraction=ratio,
                  centre_offset=offset,upper_covered=cover,lower_gap_mm=gap,pupil_fraction=.40,
                  sclera_mean=value[white].mean(),lid_mean=skin_value,sclera_max=int(color[white].max()),
                  sclera_ratio=value[white].mean()/skin_value,ring_V=value[ring].mean(),middle_V=value[mid].mean(),
                  ring_Y=luma[ring].mean(),middle_Y=luma[mid].mean(),roughness=rough,lid_roughness=lid_orm[1]/255,
                  AO=lid_orm[0],metallic=0,opening_texels=int(inside.sum()),margin_texels=int((edit&~inside).sum()))
    record.update(frontal(pos[cap],centre,radius,abs(span[0])))
    print('Eye',side,{k:round(float(v),4) for k,v in record.items() if not isinstance(v,list)},flush=True)
    assert value[ring].mean()<=value[mid].mean() and luma[ring].mean()<=luma[mid].mean()
    return record,(y[edit],x[edit])

def paint():
    for folder in (dst,out,stage):
        folder.mkdir(exist_ok=True)
    for path in src.iterdir():
        if path.name not in names:
            shutil.copyfile(path,dst/path.name)
    a = np.load(P/'work/head_uv.npz')
    f,xyz,valid = sample('head',1024)
    images = [np.array(Image.open(src/name)) for name in names]
    allowed = np.zeros_like(valid)
    records = {}
    for side in (-1,1):
        records[str(side)],pixels = paint_eye(a,side,f,xyz,*images)
        allowed[pixels] = True
    assert valid[allowed].all()
    for name,pic in zip(names,images):
        Image.fromarray(pic).save(dst/name)
        assert np.array_equal(np.asarray(Image.open(src/name))[~allowed],np.asarray(Image.open(dst/name))[~allowed])
    (out/'eyes.json').write_text(json.dumps(records,indent=2)+'\n')
    return allowed

def far(allowed):
    from means4 import D, evaluate, read_atlas, maps, lru_cache, linear, Y
    @lru_cache(None)
    def images(level,i):
        return read_atlas(dst if level<=1 else stage/f'lod{level}',i)

    maps(dst,stage,only=names)
    for level,count in enumerate([5000,2016,1200],1):
        if level>1:
            folder = stage/f'lod{level}'
            for path in (stage.parent/'s4b'/folder.name).iterdir():
                if path.name not in names:
                    shutil.copyfile(path,folder/path.name)
                    continue
                old = np.array(Image.open(path))
                new = np.array(Image.open(folder/path.name))
                n = len(old)
                affected = allowed.reshape(n,1024//n,n,1024//n).any((1,3))
                assert np.array_equal(old[~affected],new[~affected])
                print(level,path.name,'changed texels',np.any(old!=new,axis=2).sum())
        mesh = np.load(D/f'mesh{count}.npz')
        stats = evaluate(mesh['faces'],mesh['uv'],level,images=images)
        name = f'means{level}.json'
        before = json.loads((out.parent/'s4b'/name).read_text())
        for key,row in stats.items():
            assert max(row['linear_Y_error'],row['sRGB_error'])<.03, (level,key,row)
            a,b = [np.array(r['far']).reshape(-1,3) for r in (row,before[key])]
            change = max(abs(a/b-1).max(),abs((linear(a)@Y)/(linear(b)@Y)-1).max())
            assert change<.03,(level,key,change)
            row['change_from_s4b'] = float(change)
        print(level,'Face',stats['Face'],'max change',max(r['change_from_s4b'] for r in stats.values()),flush=True)
        (out/name).write_text(json.dumps(stats,indent=2)+'\n')

if __name__=='__main__':
    footprint = paint()
    if 'probe' not in sys.argv:
        far(footprint)
