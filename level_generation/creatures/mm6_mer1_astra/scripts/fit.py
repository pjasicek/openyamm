"""Fitting measurements in millimetres. MPFB's joint pivots and weighted anatomy are in the same rest pose."""
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
src=np.load(P/'work/base.npz')
names=src['bn'].tolist()
co=src['co'].copy()
body=src['g_body']
mask=np.zeros(len(co),bool)
mask[body]=True
weights=src['W']
weights/=np.maximum(weights.sum(1,keepdims=True),1e-10)
lo=co[body,2].min()
scale=1700/(co[body,2].max()-lo)
p,h,t=[(a-[0,0,lo])*scale for a in (co,src['head'],src['tail'])]
def joint(b):return h[names.index(b)]
from fit_region import regions
tn=src['tn'].tolist()
T=src['T']
def g(x,c,w):return np.exp(-((x-c)/w)**2)
def ramp(x,a,b):
    f=np.clip((x-a)/(b-a),0,1)
    return f*f*(3-2*f)
def portrait(store,out):
    surface=p.copy()
    for key,amount in [('head-fat-incr',.79),('neck-double-incr',.42),('cheek-volume-incr',.69),
                       ('eye-height1-incr',.41),('eye-height2-incr',.39),('eye-bag-incr',.11),
                       ('chin-width-incr',.10)]:
        for target in [key] if key in tn else ['l-'+key,'r-'+key]:
            surface+=T[tn.index(target)]*amount*scale
    x,y,z=surface.T
    face=ramp(-y,49,117)
    newz=np.interp(z,[1410,1440,1460,1473,1490,1524,1553,1591,1630,1700],
                     [1340,1385,1444,1483,1528,1559,1586,1623,1661,1710])
    face*=ramp(newz,1400,1490)
    width=np.interp(z,[1400,1450,1468,1490,1520,1550,1595,1650],[.57,.79,1.,1.16,1.20,1.23,1.17,1.21])
    xx=x*width
    # Draw the nose and lips in, while leaving the flanks of the cheeks full.
    xx-=x*.27*g(x,0,33)*g(z,1552,25)*face
    mouth=g(x,0,32)*g(z,1524,15)*face
    xx-=x*.045*mouth
    newz+=.29*(newz-1559)*mouth
    yy=y+26+10*ramp(y,-60,28)*g(z,1563,85)
    yy-=9*g(z,1576,65)*ramp(abs(x),59,78)
    yy+=face*(-17*g(z,1521,33)-10*g(abs(x),42,30)*g(z,1540,43)+5*g(z,1559,15)*g(x,0,15))
    # Shallow orbit and a high soft arc to the upper lid.
    orbit=g(abs(x),29,22)*face
    yy+=orbit*(6*g(z,1610,10)-4*g(z,1589,10))
    newz+=orbit*(2.5*g(z,1596,6)+2.2*g(z,1615,11)*g(x,0,25))
    # Interpolate transverse sections through cheek, ball of chin, crease and throat.
    from scipy.interpolate import PchipInterpolator
    rx,front,back=PchipInterpolator([1380,1438,1468,1488,1503,1511,1529,1559,1594,1622],
        [[81,-96,81],[84,-100,78],[84,-118,73],[85,-130,65],[85,-126,65],[86,-132,66],
         [87,-139,71],[89,-138,76],[91,-129,80],[86,-122,85]])(newz.clip(1380,1622)).T
    centre=(front+back)*.5
    dist=np.maximum(np.hypot(xx/rx,2*(yy-centre)/(back-front)),.1)
    blend=ramp(newz,1620,1550)*ramp(abs(xx),94,77)
    blend*=1-.96*face*np.exp(-(x/28)**4-((newz-1577)/39)**4)
    blend=np.maximum(blend,ramp(newz,1558,1515))
    xx+=blend*xx*(1/dist-1)
    yy+=blend*(yy-centre)*(1/dist-1)
    yy+=face*g(xx,0,43)*(5.5*g(newz,1506,6)-9*g(newz,1525,17)-3*g(newz,1485,15))
    yy-=face*4*g(abs(x),48,28)*g(newz,1561,32)
    yy-=mouth*1.7
    # Carry the chin forward in profile and round off the two corners of the lower jaw.
    yy+=g(newz,1521,27)*ramp(abs(xx),28,72)*6*face
    yy+=4*g(newz,1583,11)*g(x,0,16)*face
    yy-=ramp(newz,1580,1440)*ramp(yy,22,68)*3
    xx+=.107*(abs(xx)-32)*np.sign(xx)*g(newz,1624,10)*g(abs(xx),32,26)*face
    newz-=4.8*g(newz,1533,57)
    xx-=np.sign(xx)*ramp(abs(xx),66,94)*g(newz,1556,28)*np.maximum(0,abs(xx)-89)*.89
    xyz=np.column_stack([xx,yy,newz])
    for side in ['L','R']:
        ep=xyz[src['g_helper-'+side.lower()+'-eye']]
        center=.5*(ep.min(0)+ep.max(0))
        print(side,'eye',center.round(1),np.ptp(ep,0).round(1))
        out[side+'Eye']=center.tolist()
    top=ramp(newz,1443,1496)
    neck=ramp(newz,1375,1438)
    cheeks=g(abs(xx),54,32)*g(newz,1566,37)*ramp(-yy,2,68)*top
    store('Face',xyz,(p[:,2]>1439),dict(Head=top-cheeks,Cheeks=cheeks,Neck=neck-top,Spine2=1-neck))
regions(P,src,names,p,h,t,weights,mask,portrait)
