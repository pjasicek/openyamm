"""Adapted from the cutpurse projection. Register the nine views with landmarks,
reject hidden samples against each depth buffer, combine in frozen head UV space."""
from views import S,views,P,q,face,v,render,camera,project,work
from raster import tri_raster
from PIL import Image
from scipy import ndimage as nd
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
import numpy as np
N=1024
sheet=np.asarray(Image.open(P/'references_repaint/head.png').convert('RGB'),'f')
assert sheet.shape==(1254,1254,3)
# Correspondences in full sheet pixels. In particular align eye corners,
# centres of irises, upper lids, nose wings, lip corners, jaw and ears.
anchors=[
[(86,191,67,144),(152,363,142,260),(351,294,250,198),(444,294,314,198),
 (464,372,315,252),(420,412,287,288),(390,480,278,339),(233,304,162,210),
 (150,156,111,113),(350,150,240,100),(450,204,330,149),(240,29,181,20)],
[(672,191,489,140),(1057,191,764,142),(740,361,537,253),(989,361,715,253),
 (736,267,532,195),(990,267,723,195),(864,150,627,99),
 (768,290,560,194),(804,294,585,195),(830,302,606,202),(899,302,649,202),
 (926,294,671,195),(959,290,694,194),(805,288,584,190),(925,288,671,190),
 (805,301,585,201),(925,301,671,201),(864,304,627,204),
 (766,265,553,171),(836,276,609,184),(892,276,646,184),(962,265,702,171),
 (841,372,608,253),(887,372,647,253),(864,378,627,258),
 (827,412,595,288),(899,412,660,288),(864,412,627,287),(864,397,627,276),
 (864,426,627,301),(864,481,627,340),(780,424,561,299),(948,424,695,299)],
[(1644,191,1186,142),(1570,368,1101,260),(1284,294,936,198),(1376,294,1001,198),
 (1265,372,941,252),(1308,412,967,288),(1338,480,976,339),(1495,304,1090,210),
 (1578,156,1140,113),(1378,150,1013,100),(1278,204,921,149),(1488,29,1069,20)],
[(194,767,145,553),(266,945,199,675),(329,878,246,624),(449,868,325,616),
 (508,925,366,663),(476,991,346,703),(457,1051,327,753),(290,1025,186,715),
 (210,939,146,682),(168,925,124,674),(58,838,49,606),(270,594,196,436),(504,731,356,521)],
[(958,767,686,557),(886,945,633,675),(823,878,583,624),(703,868,498,616),
 (644,925,458,663),(676,991,477,703),(695,1051,497,753),(862,1025,637,715),
 (942,939,686,681),(984,925,705,674),(1094,838,776,606),(882,594,621,436),(648,731,467,521)],
[(1247,767,902,555),(1633,767,1189,555),(1327,945,961,675),(1553,945,1133,675),
 (1340,951,985,700),(1540,951,1104,700),(1440,949,1045,727),(1440,594,1045,437),(1270,810,925,599),(1610,810,1164,599)],
[(345,1344,252,970),(361,1520,260,1091),(217,1508,155,1115),(315,1510,207,1097),(83,1379,60,1010),(283,1176,201,853)],
[(691,1438,505,1028),(1037,1438,748,1028),(864,1218,625,871),(864,1661,625,1199)],
[(1383,1344,1000,970),(1367,1520,992,1091),(1511,1508,1093,1118),(1413,1510,1046,1096),(1645,1379,1192,1010),(1445,1176,1051,853)]]
def clip(t):return np.clip(t,0,1)
def dilate(a,mask):
    return a[tuple(nd.distance_transform_edt(~mask,return_distances=False,return_indices=True))]
def align(j):
    x,y,a,b=np.array(anchors[j],float).T
    # Anchor the outer bounds so a local shift never reaches into another view.
    offset=np.array([j%3,j//3])
    source=np.r_[np.c_[x,y]-offset*S,[[0,0],[S,0],[0,S],[S,S]]]
    target=np.r_[np.c_[a,b]-offset*418,[[0,0],[418,0],[0,418],[418,418]]]
    fit=RBFInterpolator(source,target,smoothing=3.)
    yy,xx=np.mgrid[:S,:S]
    uv=fit(np.c_[xx.ravel(),yy.ravel()]).reshape(S,S,2)
    assert np.abs(fit(source)-target).max()<1.2
    oy,ox=offset[::-1]*418
    rgb=sheet[oy:oy+418,ox:ox+418]
    rgb=np.stack([nd.map_coordinates(ch,uv.transpose(2,0,1)[::-1],order=1,mode='nearest') for ch in rgb.transpose(2,0,1)],2)
    fg=nd.binary_erosion(rgb[:,:,0]>rgb[:,:,2]-8,iterations=3)
    return dilate(rgb,fg)
def project_atlas():
    idx=np.full((N,N),-1)
    bar=np.zeros((N,N,3))
    for i,r,c,b in tri_raster((q['uv']*[1,-1]+[0,1])*N,N,N,0):
        idx[r,c]=i
        bar[r,c]=b
    mask=idx>=0
    i=idx[mask]
    pts=np.einsum('ij,ijk->ik',bar[mask],v[i])
    normals=np.einsum('ij,ijk->ik',bar[mask],q['n'][i])
    x,y,z=pts.T
    hair=face[i]=='Hair'
    ear=face[i]=='Ear'
    free=hair&(q['f'][i].min(axis=1)>=4099)
    centre=clip((58-abs(x))/10)*clip((-y-52)/15)*clip((z-1494)/24)
    cheek=clip((abs(x)-28)/12)*clip((-y-10)/10)*clip((1610-z)/10)*clip((z-1542)/15)*(~ear)
    bangs=clip((z-1620)/11)*clip((1700-z)/16)*clip((-y-46)/26)*clip((70-abs(x))/16)
    nape=clip((1620-z)/28)*clip((z-1525)/18)*clip((y-32)/26)
    # Towards either ear the side and rear three-quarter views see under the roll.
    rear=nape*clip((52-abs(x))/18)
    temple=clip((abs(x)-55)/10)*clip((z-1555)/14)*clip((1660-z)/22)*clip((-y-12)/9)*(~ear)
    C=np.zeros_like(pts)
    W=np.zeros(len(i))
    fringe=np.zeros(len(i))
    for j,view in enumerate(views):
        cam=camera(view)
        d=nd.grey_closing(render(view)[0],(3,3))
        u,t,h=project(pts,cam).T
        def get(a):return nd.map_coordinates(a,[t-.5,u-.5],order=1,mode='nearest')
        depth=abs(get(d)-h)
        dot=normals@cam[2]
        w=clip((4-depth)/2)*clip((dot-.04)/.96)**5
        if view==0:
            w=np.maximum(w,centre*clip((6-depth)/3))*(1-cheek)
            w=np.maximum(w,bangs)
        else:
            w*=(1-centre)*(1-bangs)
        if view in (-90,90):
            w=np.maximum(w,cheek*(x*view>0)*clip((8-depth)/4))
        else:
            w*=1-cheek
        if view==180:w=np.maximum(w,rear*clip((6-depth)/4))
        else:w*=1-rear
        rgb=align(j)
        # Separate the neutral silver from warm skin before projecting across
        # material boundaries. A fine painted fringe may extend onto the forehead.
        warm=rgb[:,:,0]-rgb[:,:,2]
        grey=warm<np.maximum(22,rgb[:,:,0]*.165)
        silver=dilate(rgb,nd.binary_erosion(grey,iterations=2))
        skin=dilate(rgb,~grey)
        sample=lambda im:np.stack([get(ch) for ch in im.transpose(2,0,1)],1)
        H=sample(silver).mean(1)
        col=sample(skin)
        # Let the painting define the hairline, including the skin showing
        # through a lock. This crosses UV and mesh seams without clipping curls.
        tips=np.maximum.reduce([bangs,nape,temple])
        A=clip((61-get(warm))/29)
        alpha=hair*(1-tips)+A*tips
        col=col*(~hair)[:,None]+H[:,None]*hair[:,None]
        raw=sample(rgb)
        raw+=(raw.mean(1,keepdims=True)-raw)*A[:,None]
        col=col*(1-tips[:,None])+raw*tips[:,None]
        # At a wispy boundary use the actual strand luminance. Dilating silver
        # through a narrow highlight would turn it into a solid white triangle.
        blend=.2*(1-alpha[free,None])
        col[free]=col[free]*(1-blend)+raw[free].mean(1,keepdims=True)*blend
        alpha[free]=np.maximum(alpha[free],.52)
        C+=col*w[:,None]
        W+=w
        fringe+=w*alpha
        print(view,'strong samples',sum(w>.15))
    C/=np.maximum(W,1e-10)[:,None]
    fringe/=np.maximum(W,1e-10)
    # Back sides of tips and ear folds borrow from the same material in 3D.
    for subset in (hair,ear,~hair&~ear):
        ok=subset&(W>.0004)
        bad=subset&~ok
        dist,ids=cKDTree(pts[ok]).query(pts[bad])
        print('material',sum(subset),'borrowed',sum(bad),'max distance mm',dist.max(initial=0))
        C[bad]=C[ok][ids]
        fringe[bad]=fringe[ok][ids]
    assert np.isfinite(C).all() and np.count_nonzero(fringe>.999)>300000
    C[fringe>.995]=C[fringe>.995].mean(1,keepdims=True)
    # Match the peach of the approved body, fading into the existing neck bake.
    C+=((1-fringe)*clip((C[:,0]-62)/88))[:,None]*[12,19,25]
    lip=clip((22-abs(x))/6)*clip((12-abs(z-1547))/4)*clip((-y-89)/10)
    C+=(C.mean(1,keepdims=True)-C)*.23*lip[:,None]
    a=clip((z-1480)/42)
    out=np.zeros((N,N,5),'f')
    out[mask]=np.c_[C,fringe,a]
    np.save(work/'repaint/head.npy',dilate(out,mask))
if __name__=='__main__':project_atlas()
