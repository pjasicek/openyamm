"""S6. Touch only the S5 head albedo. Work in bind coordinates across chart boundaries."""
from bake import W, bind, tri, labels, lookup, gutter, gaussian_filter, Tree, q
from retouch import revised
from bvh import ss
from finish_paint import tex, write
from scipy.ndimage import map_coordinates
from PIL import Image
import numpy as np

def jaw_shadow(p):
    # The other side of the jaw seam is part of the frozen body atlas.
    body=np.load(W/'frozen/Body.npz')
    ids=body['fid']
    neck=np.isin(labels[ids],['Throat','Tendon'])
    d,i,_,b,_=Tree(bind,tri[ids[neck]]).near(p)
    coords=np.einsum('ij,ijk->ik',b,body['uv'][neck][i])
    neck_rgb=np.asarray(Image.open(tex/'Body_BaseColor.png'),'f')
    soft=gaussian_filter(neck_rgb,(2,2,0))
    colour=np.column_stack([map_coordinates(c,(coords*len(soft)-.5).T[::-1],order=1) for c in soft.transpose(2,0,1)])
    x,y,z=p.T
    corner=ss(-.042,-.067,y)*ss(-.156,-.113,y)
    # Feather farther up the ramus than towards the chin.
    width=.014+.013*corner
    weight=ss(width,.0008,d)*ss(.025,.051,abs(x))*ss(-.174,-.14,y)
    # Blend into the narrow highlight on the neck tendon just before it meets the jaw.
    ridge=np.exp(-((y+.104+.28*(z-1.54))/.009)**2)
    colour+=ridge[:,None]*np.maximum(0,125-colour)
    return colour,weight

def restore():
    atlas=np.load(W/'frozen/Head.npz')
    size=int(atlas['size'])
    y,x,idx,bary=lookup(atlas['uv'],size)
    fi=atlas['fid'][idx]
    p=np.einsum('ij,ijk->ik',bary,revised(0,q)[tri[fi]])
    part=labels[fi]
    rgb=np.asarray(Image.open(W/'s6/Head_BaseColor.png'))[y,x].astype(float)
    side=np.isin(part,['Skull','Ear'])
    X,Y,Z=p[side].T
    # Carry the fine capillaries and speckle of the painted temple over the old strand shadows.
    paint=np.asarray(Image.open(W/'s4/portrait_paint.png').convert('RGB'),'f')
    def highpass(sample,u,v):
        detail=sample-gaussian_filter(sample,(4,4,0))
        return np.column_stack([map_coordinates(c,[v,u],order=1,mode='reflect') for c in detail.transpose(2,0,1)])
    u=63-1170*(Y+.082)+135*(Z-1.621)+11*np.sign(X)
    v=79-1390*(Z-1.645)-80*(Y+.076)
    veins=highpass(paint[65:168,627+261:627+383],u,v)
    wrinkle=highpass(paint[305:381,354:402],.84*u+7*np.sin(v*.04),v+u*.16)
    grain=.66*wrinkle+veins*(.14+.68*ss(1.606,1.646,Z))[:,None]
    grain=grain*.55+grain.mean(1)[:,None]*.45
    micro=np.random.default_rng(430).normal(size=(54,54,54))
    grain+=6.5*map_coordinates(micro,(p[side]*580).T,order=1,mode='grid-wrap')[:,None]
    cheek=ss(.045,.069,abs(X))*ss(-.15,-.117,Y)*ss(.004,-.046,Y)*ss(1.516,1.56,Z)*ss(1.733,1.68,Z)
    grain-=np.average(grain,axis=0,weights=cheek)
    rgb[side]+=cheek[:,None]*(grain*[1.1,1.03,1.0]+1.45)
    jaw=(part=='Skull')&(p[:,2]<1.585)
    neck,w=jaw_shadow(p[jaw])
    rgb[jaw]+=w[:,None]*(neck-rgb[jaw])
    lock=part=='Temple'
    # Extend the silver streaks into the local underlayer to hide the short lock boundaries.
    a,b,c=p.T
    along=b+.21*(c-1.61)+.004*np.sin(37*c)
    streak=9*np.sin(1235*along+130*abs(a))+6*np.sin(546*along)
    grey=103+streak+7*ss(.015,-.008,b)
    outer=np.isin(part,['Hair','Underhair'])*ss(.043,.057,abs(a))*ss(-.034,-.008,b)*ss(.043,.021,b)
    fringe=outer*ss(1.533,1.598,c)*ss(1.717,1.68,c)
    silver=grey[:,None]*[1.02,1,.977]
    rgb+=fringe[:,None]*np.maximum(0,silver-rgb)
    rgb[lock]=silver[lock]+.10*(rgb[lock]-rgb[lock].mean(0))
    write('Head','BaseColor',size,y,x,rgb,gutter(size,y,x))

if __name__=='__main__':
    from pack import pack,body
    restore()
    pack(body,'mm7_m430.glb')
