"""Fit skin transitions and trim the hidden calves after the live-pose inspection."""
import numpy as np
from scipy.sparse import coo_matrix
def smooth(a,b,x):
    w=np.clip((x-a)/(b-a),0,1);return w*w*(3-2*w)

def finish(a,g):
    v=a['v'];t=a['t'];cc=a['cc'];b=a['bind'].copy()
    j=a['joints'].copy();w=a['weights'].copy()
    names=[g.j['nodes'][n]['name'] for n in g.j['skins'][0]['joints']]
    x,y,z=v.T
    weights=np.zeros((len(v),len(names)))
    np.add.at(weights,(np.arange(len(v))[:,None],j),w)
    # Continuous neck rotation across both material islands. The braid clears the collar.
    central=(1-smooth(.054,.080,abs(x+.004)))*smooth(.295,.326,y)*(cc==0)
    central[(cc==4)|(cc==5)|(cc==7)]=1
    head=smooth(.340,.376,y)
    hair=(1-smooth(-.048,-.026,z))*smooth(.315,.349,y)
    head=np.maximum(head,hair)
    neck=smooth(.288,.331,y)*(1-head)
    spine=1-neck-head
    weights*=1-central[:,None]
    for name,val in [('FHP Head',head),('FHP Neck',neck),('FHP Spine3',spine)]:
        weights[:,names.index(name)]+=central*val
    edges=np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]))
    ix=np.unique(np.sort(edges,axis=1),axis=0);ed=np.vstack((ix,ix[:,::-1]))
    graph=coo_matrix((np.ones(len(ed)),ed.T),shape=(len(v),len(v))).tocsr()
    count=np.asarray(graph.sum(axis=1)).ravel().clip(1)
    # Sample density is low along the top of the puff sleeve; regularize the bone blend on the surface.
    arm=(cc==0)&(abs(x)>.061)&(y>.203)&(y<.349)
    for _ in range(5):weights[arm]=weights[arm]*.52+.48*(graph@weights)[arm]/count[arm,None]
    # The upper shin is hidden by the double-walled skirt; its old thigh-length stump pierced it on Walk2.
    # Retain the shoe, ankle and full visible taper, then close the hidden end just above the hem.
    for ci in (2,3):
        leg=cc==ci
        upper=leg&(y>-.325)
        q=np.clip((y[upper]+.325)/(.325-.117),0,1)
        ring=leg&(np.abs(y+.325)<.017)
        center=np.median(b[ring],axis=0)
        b[upper,1]=np.interp(-.325,[-.37,.15],[-.706,.187])+.032*(1-(1-q)**3)
        scale=1-.92*smooth(0,1,q)
        b[upper,0]=center[0]+(b[upper,0]-center[0])*scale
        b[upper,2]=center[2]+(b[upper,2]-center[2])*scale
    # Match the donor's ground support during roll-off and in the settled corpse using the dress and shoes.
    rear=(cc==1)*(1-smooth(-.69,-.48,b[:,1]))*(1-smooth(-.22,-.13,b[:,2]))
    corner=np.exp(-((abs(b[:,0])-.167)/.059)**2)
    b[:,1]+=rear*(.022*np.exp(-(b[:,0]/.11)**2)+.005*corner)
    b[:,2]-=rear*.0168*corner
    toe=np.isin(cc,[2,3])*(1-smooth(-.885,-.84,b[:,1]))*smooth(.06,.135,b[:,2])
    b[:,2]+=.020*toe
    best=np.argsort(-weights,axis=1)[:,:4];new=np.take_along_axis(weights,best,axis=1);new/=new.sum(1,keepdims=True)
    # Keep the original five-digit arms exactly byte-for-byte, including influence order.
    best[cc==8]=j[cc==8];new[cc==8]=w[cc==8]
    return b,best,new

def hair_lining(a,v,t,uv,head,j,w):
    # The sculpt's hairline is an open folded ribbon. Turn its outer lip inward behind the hair.
    cc=a['cc'];raw=a['v']
    edges=t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
    _,ix,count=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True)
    mask=count[ix]==1
    mask &= (cc[edges[:,0]]==0)&(raw[edges,1].min(1)>.400)
    rim=np.where(mask)[0];verts=np.unique(edges[rim]);assert len(verts)>30
    inner=dict(zip(verts,range(len(v),len(v)+len(verts))))
    inset=v[verts].copy()
    inset[:,0]=-.008+(inset[:,0]+.008)*.88
    inset[:,2]=-.027+(inset[:,2]+.027)*.85
    inset[:,1]-=.002
    center=len(v)+len(verts)
    v=np.vstack((v,inset,[np.mean(inset[:,0]),np.mean(inset[:,1]),-.052]))
    j=np.vstack((j,j[verts],j[verts[:1]]));w=np.vstack((w,w[verts],w[verts[:1]]))
    extra=[];extra_uv=[]
    for ei in rim:
        f,k=divmod(ei,3); a0,b=edges[ei]; ua,ub=uv[f,k],uv[f,(k+1)%3]
        ui=.9*ua+.1*uv[f,(k+2)%3];uj=.9*ub+.1*uv[f,(k+2)%3]
        extra.extend([[b,a0,inner[a0]],[b,inner[a0],inner[b]],[inner[b],inner[a0],center]])
        extra_uv.extend([[ub,ua,ui],[ub,ui,uj],[uj,ui,(ui+uj)*.5]])
    return v,np.vstack((t,extra)),np.concatenate((uv,extra_uv)),np.r_[head,np.ones(len(extra),bool)],j,w
