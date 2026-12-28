"""Same exported joint transforms and framing on both sides of each switch."""
from review import *
from studio import photo,geometry
poses={c:frames(c)[0] for c in ('Standing','Attack','Running','Death')}
views=[('Standing',0,0,1),('Standing',0,-90,0),('Standing',0,180,2),
       ('Attack',33,90,1),('Running',15,-90,2),('Death',19,35,0)]
def pair(ids,size,nviews):
    cells=[]
    for c,k,a,tier in views[:nviews]:
        p=poses[c][k]
        q=p@basis(a).T
        centre=(q.min(0)+q.max(0))@basis(a)*.5
        h=int(size*1.04)
        w=int(size*.9) if c=='Standing' else h
        span=max(np.ptp(q[:,1]),np.ptp(q[:,0])*h/w)*1.04
        cells.append([photo(p,a,h,h,centre,span,tier=tier,lod=i,ss=3 if h<=250 else 2) for i in ids])
    return cells
def board(cells,levels,cols):
    flat=[q for row in cells for q in row]
    images=[str(i%4) for _ in cells for i in levels] if flat[0].width>=200 else []
    return sheet(flat,cols,images)
for i,n in enumerate([500,200,80],1):
    ids=[i-1,i]
    samples=pair(ids,n,6)
    board(samples,ids,4).save(OUT/f'switch_{i}.png')
    for v,row in zip(views,samples):
        a,b=[np.asarray(im).astype(float) for im in row]
        diff=np.abs(a-b).max(2)
        A,B=[np.abs(img-img[:,:1]).max(2)>4 for img in (a,b)]
        print(i,n,v[:3],'IoU',round((A&B).sum()/(A|B).sum(),4),'RGB max-delta mean / p99',round(diff[A|B].mean(),2),np.percentile(diff[A|B],99))
    if i>1:
        board(pair(ids,385,6),ids,4).save(OUT/f'large_{i}.png')
shadow=[]
for i,n in enumerate([256,192,64],5):
    ids=[i-1,i]
    img=board(pair(ids,n,4),ids,4)
    shadow.append(img)
board(pair(range(4,8),370,5),range(4,8),4).save(OUT/'shadows.png')
canvas=Image.new('RGB',(max(r.width for r in shadow),sum(r.height for r in shadow)),(82,88,96))
y=0
for im in shadow:
    canvas.paste(im,(0,y))
    y+=im.height
canvas.save(OUT/'shadow_switch.png')
imgs=[]
for sd,az in [('R',-55),('L',55)]:
    v,J=frames('Standing')
    k=J['B_'+sd+'_Hand'][0,:,3]
    p=J['B_'+sd+'_Finger2'][0,:,3]
    for i in (0,1):imgs.append(photo(v[0],az,395,410,.48*k+.52*p,.28,18,lod=i))
sheet(imgs,2,['0','1']*2).save(OUT/'hands_1.png')
