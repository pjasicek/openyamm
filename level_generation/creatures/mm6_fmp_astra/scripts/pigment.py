"""Broad colour correction from samples on each surface in millimetres. Retain the draw's local RGB."""
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from texels import boundary,neck_distance
LUMA=np.array([.2126,.7152,.0722],'f')
skin=np.array([223.,156.,111.],'f')
def mix(a,b,t):return a+(b-a)*t[:,None]
def fade(x):return np.clip(x,0,1)

class Broad:
    """Normalised 16 mm Gaussian on a 4 mm lattice in bind space. No other material can contribute."""
    def __init__(self,pos,colors):
        self.origin=pos.min(0)
        q=np.rint((pos-self.origin)/4).astype(int).T
        shape=q.max(1)+1
        i=np.ravel_multi_index(q,shape)
        def smooth(w):
            a=np.bincount(i,w,minlength=shape.prod()).astype('f').reshape(shape)
            return gaussian_filter(a,4,mode='constant')
        count=smooth(None)
        self.mean=colors.mean(0)
        self.maps=[smooth(c)/np.maximum(count,1e-10) for c in colors.T]
    def __call__(self,p):
        q=((p-self.origin)/4).T
        return np.stack([map_coordinates(c,q,order=1,mode='nearest') for c in self.maps],1)

def broad_field(tag,xyz,rgb):
    lum=rgb@LUMA
    # Keep neighbouring features out of the diffuse skin/cloth reference.
    if tag in ('Neck','Ear','Face'): keep=(lum>136)&(lum<186)
    elif tag in ('Ponytail','Hair'):keep=lum<48
    elif tag in ('Band','Crown'):keep=lum>100
    elif tag in ('Bodice','Skirt'):keep=(lum>30)&(lum<157)&(rgb[:,0]>rgb[:,2])
    else:keep=np.ones(len(xyz),bool)
    if keep.sum()<30:keep[:]=True
    return Broad(xyz[keep],rgb[keep])

def prepare_head(a,face,xyz,rgb,valid):
    # Pull strands for the cloth contamination on the tail from the same head, just above the tie.
    tag=a['tags']
    y=xyz[:,:,1]
    z=xyz[:,:,2]
    donor=valid&(tag=='Hair')[face]&(y>60)&(abs(xyz[:,:,0])<45)&(z>1455)&(z<1564)
    q=xyz[donor][:,[0,2]]
    return dict(edge=boundary(a,'Hair','Face Ear Neck'),donor=cKDTree(q),strands=rgb[donor],seam=boundary(a,'Crown','Band'))

def portrait(tag,p,rgb,low,ctx):
    x,y,z=p.T
    a=abs(x)
    lum=rgb@LUMA
    zero=x*0
    repaired=np.zeros(len(p),bool)
    height=zero
    if tag in ('Band','Crown'):
        # The lower rim picked up black hair across the edge. Rebalance the cap without flattening its creases.
        value=166+.89*(lum-144)-.08*(low@LUMA-144)
        if tag=='Band':
            repaired=lum<96
            value=np.where(repaired,155+.11*(lum-35),value)
        d=ctx['seam'].query(p,distance_upper_bound=4)[0]
        stitch=-16*np.exp(-(d/.72)**2)+7*np.exp(-((d-1.08)/.76)**2)
        value+=.67*stitch
        height=stitch*.001
        color=np.repeat(value[:,None],3,1)
    elif tag in ('Hair','Ponytail','Tail end'):
        color=rgb+[23,17,13]-.26*(low-[29,22,17])
        if tag=='Hair':
            # Small skin islands behind the ears and cap splashes are defects. Preserve the soft drawn hairline elsewhere.
            patch=fade((1494-z)/12)*fade((20-y)/11)*fade((z-1439)/15)*fade((a-45)/8)
            alpha=fade((lum-37)/26)*patch
            repaired=alpha>0
            color=mix(color,np.array([52,38,28])+np.minimum((lum-80)*.085,5)[:,None],alpha)
        else:
            # Patch the V-shaped cloth print with undamaged hair from higher on the nape.
            back=y-np.interp(z,[1352,1370,1390,1410,1428],[83,80,76,71,57])
            u=x+np.interp(z,[1352,1370,1390,1410,1428],[10,9,9,5,0])
            arc=np.arctan2(u,back)
            sample=ctx['strands'][ctx['donor'].query(np.stack([arc*13,z+122],1))[1]]
            alpha=fade((1411-z+abs(u)*.6)/13)*fade((2.46-abs(arc))/.88)
            alpha=np.maximum(alpha,fade((lum-48)/15))
            repaired=alpha>0
            color=mix(color,sample+[22,17,12],alpha)
    elif tag=='Tie':
        color=rgb+[27,13,4]
    elif tag in ('Pupil','Iris','Limbus','Eye'):
        # The draw already centres both irises. Add only the missing reflection and a little transmitted amber.
        v=z-1523.4
        r=np.hypot(a-30.6,v)
        color=rgb+[3,1,1]+np.exp(-((r-3.85)/1.44)**2)[:,None]*[21,10,5]
        color=mix(color,[255,246,225],np.exp(-((x-np.sign(x)*30.6+1.53)**2+(v-1.04)**2)/.71))
    elif tag=='Lash':color=rgb
    elif tag=='Lip':color=rgb+[12,7,3]
    elif tag in ('Face','Ear','Brow','Neck'):
        offset=skin-[203,149,111]
        color=rgb+offset
        if tag!='Brow':
            color-=.20*(low-[203,149,111])
        if tag in ('Face','Brow'):
            socket=np.exp(-((a-30)/21)**4-((z-1522)/12)**4)*fade((-y-73)/13)
            brow=fade((z-1533)/5)*fade((1549-z)/4)*fade((a-11)/6)*fade((58-a)/8)*fade((-y-68)/13)
            # Lift mid-tones. The dark lash line still defines the lid.
            lift=.47*socket*fade((lum-31)/62)*np.maximum(0,156-lum)
            lift+=brow*(.075+.27*fade((a-35)/18))*np.maximum(0,155-lum)
            color+=lift[:,None]*[1,.92,.76]
            color-=np.maximum(0,118-lum)[:,None]*[.13,.052,0]
            strand=(a>50)&(z>1445)&(z<1516)&(y>-74)&(y<-16)
            weight=strand*fade((1516-z)/8)*fade((y+74)/10)*fade((160-lum)/21)*fade((-y-16)/8)
            color=mix(color,skin+np.clip(low-[203,149,111],-6,5),weight)
            blotch=(rgb[:,0]-rgb[:,1]>72)&(z<1510)&(a>23)&(y<-65)&(lum>125)
            color[blotch,0]-=np.minimum(14,rgb[blotch,0]-rgb[blotch,1]-72)
            repaired=(weight>0)|(socket>.15)|(brow>.02)|blotch
        if tag=='Ear':
            # Clear only the continuation of the sideburn on the front rim, preserving the concha.
            w=fade((-y-21)/8)*fade((1503-z)/8)*fade((155-lum)/38)
            color=mix(color,skin-[5,7,4],w)
            repaired=w>0
        if tag=='Neck':
            d=neck_distance(p)
            collar=fade((7-d)/4)
            patch=fade((y+25)/16)*fade((1437-z)/7)
            weight=np.maximum(patch,collar)
            color=mix(color,skin,weight)
            repaired=weight>0
    else:raise ValueError(tag)
    # Rejoin the hairline behind the ear where the draw left a bald triangular wedge.
    if tag in ('Hair','Face','Ear','Neck'):
        patch=fade((1485-z)/13)*fade((z-1439)/13)*fade((a-45)/9)*fade((y+13)/9)*fade((21-y)/9)
        temple=fade((1526-z)/12)*fade((z-1494)/13)*fade((a-53)/8)*fade((-y-10)/11)*fade((y+72)/14)
        s=np.maximum(patch,temple)
        m=s>0
        if m.any():
            d=ctx['edge'].query(p[m],distance_upper_bound=9)[0]
            strand=ctx['strands'][ctx['donor'].query(np.stack([y[m]+20,z[m]+39],1))[1]]
            feather=(strand@LUMA-23)*.118
            signed=d if tag=='Hair' else -d
            weight=fade(.5+(signed+feather+2.6*temple[m])/6.4)
            fixed=mix(skin,strand+[22,17,12],weight)
            blend=fade((8.5-d)/3)*s[m]
            color[m]=mix(color[m],fixed,blend)
            repaired[m]|=blend>0
    return color,height,repaired
