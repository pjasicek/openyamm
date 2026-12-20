"""Paired on-mesh captures with identical lights, projections and pose, including true coverage."""
from crops5 import decode, render, grid, unit, work, np, json
from reduce6 import V,source,export,out,cKDTree
from scipy.ndimage import gaussian_filter,distance_transform_edt
import hashlib
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def ssim(x,y):
    # RGB SSIM with the standard 11x11 Gaussian window and population moments.
    x,y=np.asarray(x,float),np.asarray(y,float)
    def blur(a):return gaussian_filter(a,(1.5,1.5,0),radius=5)
    a,b=blur(x),blur(y)
    c1,c2=2.55**2,7.65**2
    lum=(2*a*b+c1)/(a*a+b*b+c1)
    contrast=(2*(blur(x*y)-a*b)+c2)/(blur(x*x+y*y)-a*a-b*b+c2)
    return (lum*contrast).mean(2)
def standing(m):
    pos,faces,normals,uv,types=m
    dist,ids=cKDTree(V).query(pos)
    assert dist.max()<.0002
    pose=np.load(work/'Standing_reimport.npy',mmap_mode='r')[0]
    motion=np.load(work/'motion.npz')
    r=np.einsum('ij,jkl->ikl',motion['weights'],motion['StandingR'][0])
    normals=unit(np.einsum('tijk,tik->tij',r[ids[faces]],normals))
    return pose[ids],faces,normals,uv,types
def capture(name,angle,center,span,w,h,ss=2,tilt=0,pose=False):
    panels=[]
    colors=[]
    masks=[]
    for clay in [False,True]:
        for label,(mesh,images,normals) in models:
            layers=plain if clay else images
            pic=render(standing(mesh) if pose else mesh,layers,angle,center,span,w,h,'aa',ss=ss,tilt=tilt,
                       sun=True,normal_maps=None if clay else normals,coverage=None if clay else masks)
            panels.append((f'{name}   /   {label}   /   {"Clay" if clay else "Colour"}',pic))
            if not clay:colors.append(pic)
    x,y=masks
    mask=(x|y).reshape(h,ss,w,ss).any((1,3))
    assert mask.sum()>100
    score=ssim(*colors)
    stats[name]=dict(iou=round(float((x&y).sum()/(x|y).sum()),6),
                     ssim=round(float(score.mean()),6),foreground_ssim=round(float(score[mask].mean()),6))
    if pose:
        peak=max(distance_transform_edt(~a)[b].max() for a,b in [(x,y),(y,x)])/ss
        stats[name]['outline_max_px']=round(float(peak),3)
    print(name,stats[name],flush=True)
    return panels

models=[('S5',decode(source)),('S6',decode(export))]
plain=[(np.full((2,2,3),177,'u1'),np.zeros((2,2,4),'u1'),{'aa':[]}) for _ in range(2)]
stats={}
for name,views in {
    'face':[('Front',0,[0,-65,1583],245,0),('Three-quarter',-39,[0,-65,1583],245,0)],
    'hands':[('Left',56,[389,0,891],232,0),('Right',-56,[-389,0,891],232,0)],
    'belt':[('Belt',0,[0,-60,1060],390,0),('Hilt',61,[187,-85,985],333,5)],
    'hair':[('Crown',0,[0,-40,1595],283,87),('Nape',180,[0,-32,1583],277,0)]
}.items():
    panels=[]
    for label,a,c,s,p in views:panels.extend(capture(label,a,c,s,348,352,tilt=p))
    grid('s6/compare_'+name,4,panels)
panels=[]
for a in range(0,360,45):
    panels.extend(capture(str(a)+'°',a,[0,0,850],1700*466/450,270,466,ss=3,pose=True))
    if len(panels)==16:
        grid('s6/compare_body_'+str(a//180+1),4,panels)
        panels=[]
(out/'compare.json').write_text(json.dumps(dict(source=sha(source),candidate=sha(export),views=stats),indent=2))
assert len(stats)==16
