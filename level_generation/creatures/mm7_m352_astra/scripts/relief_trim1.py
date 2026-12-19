"""Filter high curvature normal transfers where one LOD1 face spans multiple sharp edges."""
import numpy as np
from transfer_textures import rasterize
from gutter_fill import pad

def toes(pos,n,f):
    # A collapsed welt shares positions with the underside. Select the outer
    # normal split on the triangles rising to the shoe, retaining the sole below.
    t=f.copy()
    side=(pos[f,1].max(1)>.020)&(pos[f,2].mean(1)>.070)
    bottom=(pos[f,1]<.010)&(n[f,1]<-.75)
    for i,j in zip(*np.where(side[:,None]&bottom)):
        ids=np.where((pos==pos[f[i,j]]).all(1)&(n[:,1]>-.2))[0]
        if len(ids):t[i,j]=ids[0]
    assert (t!=f).sum()==4
    return t

def filter_map(part,image,positions,uv):
    t,x,y,bary=rasterize(uv,len(image))
    u,h,z=np.einsum('ij,ijk->ik',bary,positions[t]).T*1000
    def fade(a):
        return np.clip(a,0,1)
    if part==0:
        toe=fade((43-h)/15)*fade((z-54)/18)
        arm=fade((h-1080)/50)*fade((1370-h)/50)*fade((270-abs(u))/30)
        hand=fade((abs(u)-224)/40)*fade((935-h)/30)
        lower_leg=fade((h-135)/15)*fade((257-h)/42)
        amount=np.maximum.reduce([toe,arm*.91,hand*.7,lower_leg*.84])
    else:
        # Keep the original painted eyes, lips and brows. Reduce the transferred
        # tangent slopes over the collapsed lids and mouth in face space.
        amount=.94*fade((z-34)/18)*fade((h-1430)/28)*fade((1590-h)/20)*fade((74-abs(u))/15)
    weight=np.zeros(image.shape[:2])
    valid=np.zeros_like(weight,bool)
    valid[y,x]=True
    weight[y,x]=amount
    weight=pad(weight,valid)
    use=weight>0
    result=image.copy()
    xy=(image[use,:2]/127.5-1)*(1-weight[use,None])
    vec=np.column_stack([xy,np.sqrt(np.maximum(0,1-(xy**2).sum(1)))])
    result[use]=np.rint((vec+1)*127.5)
    return result
