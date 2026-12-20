"""Paired Stage 5/6 views using the original perspective rasterizer and the embedded maps."""
from functools import lru_cache
import sys, json
import numpy as np
from scipy.ndimage import gaussian_filter, minimum_filter
from scipy.spatial import cKDTree
from crops5 import decode, render, grid, unit, plates
from clay import photo
from reduce6 import Glb, V, bound, work, source, export, steps, stage, out

looks = [v['name'] for v in Glb(source).json['extensions']['KHR_materials_variants']['variants']]
tree = cKDTree(V*1000)
@lru_cache(maxsize=5)
def model(path):
    (v,f,n,uv,j), sets, normal = decode(path)
    error, ids = tree.query(v)
    assert error.max() < .0002
    doc = Glb(path).json
    maps = []
    for p,(base,mask,_) in zip(doc['meshes'][0]['primitives'],sets):
        ramps = {}
        for m in p['extensions']['KHR_materials_variants']['mappings']:
            for t in m['variants']:
                ramps[looks[t]] = doc['materials'][m['material']]['extras']['openyamm_region_ramps']
        maps.append((base,mask,ramps))
    return (V*1000,ids[f],n,uv,j),maps,normal

@lru_cache(maxsize=12)
def pose(path,clip,frame):
    mesh,sets,normal = model(path)
    if clip=='Bind':
        return mesh,sets,normal
    _,f,n,uv,j = mesh
    pts = np.load(work/f'{clip}_reimport.npy',mmap_mode='r')[frame]
    rot = np.load(work/f'{clip}_poses.npz')['R'][frame]
    r = np.einsum('ij,jkl->ikl',bound['W'],rot)
    norm = unit(np.einsum('abij,abj->abi',r[f],n))
    return (pts,f,norm,uv,j),sets,normal

def view(path,look,angle,center,span,w,h,clip='Standing',frame=0,tilt=0,distance=0,ss=2,unlit=False):
    mesh,sets,n = pose(path,clip,frame)
    return render(mesh,sets,angle,center,span,w,h,look,tilt,distance,ss,unlit,normal_maps=None if unlit else n)

def ssim(ia,ib):
    a,b = [np.array(im.convert('L'),dtype='f')/255 for im in (ia,ib)]
    def blur(x):return gaussian_filter(x,1.5)
    ma,mb = blur(a),blur(b)
    va,vb,cov = blur(a*a)-ma*ma,blur(b*b)-mb*mb,blur(a*b)-ma*mb
    return float(np.mean((2*ma*mb+.0001)*(2*cov+.0009)/((ma**2+mb**2+.0001)*(va+vb+.0009))))

def scores():
    report = json.loads((out/'deviation.json').read_text())
    center = [0,0,850]
    h,w = 742,384
    span = 1704*h/700
    for i,angle in enumerate([0,45,90,135,180,225,270,315]):
        tiles = []
        for tag in ('source',*steps,'fit'):
            path = source if tag=='source' else stage/f'{tag}.glb'
            (v,f,*_),_,_ = pose(path,'Standing',0)
            mask = photo(v,angle,w,h,center,span,mesh=f)[2]
            pic = view(path,looks[i],angle,center,span,w,h)
            if tag=='source':
                ref,orig = mask,pic
            else:
                iou = float((ref & mask).sum()/(ref | mask).sum())
                report[tag].setdefault('views',[]).append(dict(angle=angle,iou=iou,ssim=ssim(orig,pic)))
            tiles.append((pic,f'{angle}°    {tag}     {len(f):,} triangles'))
        grid(tiles,len(tiles),out/f'ladder_{angle:03}.png')
    for tag,row in report.items():
        iou = min(v['iou'] for v in row['views'])
        sim = float(np.mean([v['ssim'] for v in row['views']]))
        row.update(min_iou=iou,mean_ssim=sim)
        row['pass'] = iou>=.99 and sim>=.95 and row['p99_mm']<=5.112 and row['max_mm']<=25.56
        print(tag,iou,sim,row['pass'])
    (out/'ladder.json').write_text(json.dumps(report,indent=2))
    assert report['fit']['pass']

def sheets():
    def pair(label,*args,**kw):
        return [(view(path,*args,**kw),f'{label}   /   {text}') for text,path in [('S5',source),('S6',export)]]
    assert export.read_bytes()==(stage/'fit.glb').read_bytes()
    plates.out=out
    plates.seam(*model(export)[:2])
    # Only compare pixels whose entire Lanczos footprint sees the face in both models.
    face_diff = {}
    facial = np.isin(bound['tag'],'Face Ear Brow Lip Lash Eye Iris Pupil'.split())
    fixed = set(map(tuple,bound['tri'][facial]))
    visible = []
    for path in (source,export):
        mesh,sets,_ = pose(path,'Standing',0)
        mask = np.array([tuple(t) in fixed for t in mesh[1]]+[False])
        assert mask.sum()==facial.sum()
        ids = render(mesh,sets,0,[0,-65,1551],221,504,518,distance=1000,face_ids=True)
        visible.append(mask[ids])
    pixels = minimum_filter(visible[0]&visible[1],size=12)[1::2,1::2]
    assert pixels.sum()>80000
    for look in looks:
        key=look[-2:]
        pics=[]
        for clip,k in [('Standing',0),('Walk2',12),('Jog',20)]:
            pts=pose(source,clip,k)[0][0]
            center=(pts.min(0)+pts.max(0))/2
            for a in (0,35,180):
                pics+=pair(f'{key}  {clip}  {a}°',look,a,center,1810,232,388,clip,k)
        grid(pics,6,out/f'body_{key}.png')
        pics=[]
        for label,a,t in [('Front',0,0),('Three-quarter',35,0),('Profile',90,0),('Low',-35,-18)]:
            pics+=pair(label,look,a,[0,-25,1550],330,228,252,tilt=t,distance=1250)
        pics+=pair('Party',look,35,[0,0,1300],1000,228,252,distance=2900)
        pics+=pair('Crown',look,145,[0,55,1475],620,228,252,tilt=35)
        grid(pics,6,out/f'head_{key}.png')
        close=pair(key+'   1 m',look,0,[0,-65,1551],221,504,518,distance=1000)
        grid(close,2,out/f'face_{key}.png')
        a,b=[np.asarray(im)[pixels].astype(int) for im,_ in close]
        face_diff[key]=dict(samples=len(a),changed_pixels=int((a!=b).any(-1).sum()),maximum=int(abs(a-b).max()))
        assert np.array_equal(a,b)
        print(look,face_diff[key],flush=True)
    (out/'face_pixels.json').write_text(json.dumps(face_diff,indent=2))
    pics=[]
    for clip,k,angle,center,span,tilt in [
            ('Walk2',12,25,[0,36,599],1110,0),('Jog',20,-45,[-4,-27,565],1090,0),
            ('Death',54,72,[-56,574,556],1440,17),('Dead',0,38,[-25,891,187],1220,35)]:
        pics+=pair(f'{clip}    {k/60:.2f} s',looks[4],angle,center,span,416,454,clip,k,tilt)
    grid(pics,4,out/'skirt.png')
    pics=[]
    for label,look,angle,center,span,tilt,distance in [
            ('Party',0,35,[0,0,870],1920,12,2900),('Crown',1,20,[0,-12,1550],370,35,1000),
            ('Waves',5,155,[0,90,1440],624,35,1250),('Nape',3,180,[0,100,1430],616,0,1250)]:
        pics+=pair(label,looks[look],angle,center,span,390,590,tilt=tilt,distance=distance)
    grid(pics,4,out/'party_hair.png')
    pics=[]
    for clip,k,a,center,span in [('Hit',17,168,[0,375,1280],940),('Fidget',84,12,[23,-362,1090],416),
                                  ('Walk2',12,20,[0,36,150],572),('Standing',0,8,[0,0,1160],620)]:
        pics+=pair(clip,looks[7],a,center,span,425,336,clip,k)
    grid(pics,4,out/'details.png')

if __name__=='__main__':
    if sys.argv[1]=='scores':scores()
    else:sheets()
