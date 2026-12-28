"""Skin painting in continuous bind space, millimetres. No projection seams."""
import numpy as np
from numpy import exp,sin,cos,abs
from scipy.ndimage import map_coordinates
from shape import S
from PIL import Image,ImageFilter
from pathlib import Path
from functools import lru_cache

@lru_cache(None)
def washes(name,blur):
    with Image.open(Path(__file__).resolve().parents[1]/'work'/f'{name}.png') as im:
        return np.asarray(im.convert('RGBa').filter(ImageFilter.GaussianBlur(blur)))

def overlay(name,x,y,blur=1):
    px=washes(name,blur)
    return np.stack([map_coordinates(c,[y*8-.5,x*8-.5],order=1,mode='nearest') for c in px.transpose(2,0,1)],axis=1).astype('f4')

def bell(a,w):return exp(-np.square(a/w))
cloud=np.random.default_rng(7452).standard_normal((73,73,73),dtype='f4')
def noise(x,y,z):
    return map_coordinates(cloud,[x,y,z],order=1,mode='grid-wrap')
def mix(a,b,t):
    return a+(np.float32(b)-a)*np.asarray(t,dtype='f4')[...,None]
def base(c,p):
    return np.tile(np.float32(c),(len(p),1))
def skin(p,n,hand=False):
    X,y,z=p.T
    x=abs(X)
    broad=noise(X/29,y/27,z/34)
    tide=noise(X/8,y/11,z/8)
    fine=noise(X/2.1,y/1.48,z/2.3)
    pore=noise(X/.71,y/.55,z/.68)
    tint=noise(.033*X,.033*y,.027*z)
    dot=np.maximum(0,-pore-.68)
    value=7*broad+5*tide+11*fine+11*pore-19*dot
    # Warmer on the exposed planes, cooler below a muscle or joint.
    under=S(-.25,-.91,n[:,2])
    c=base([143,163,78],p)+value[:,None]
    c+=tint[:,None]*[6,1,-1]
    c=mix(c,[71,96,72],.41*under)
    if hand:
        return c+np.c_[3*tide,2*tide,-tide]
    face=S(-95,-153,y)*S(1425,1460,z)*S(93,67,x)
    scalp=S(1580,1695,z)*S(146,90,x)
    c+=scalp[:,None]*[2,2,6]
    temple=bell(z-1642,50)*bell(x-74,19)
    c=mix(c,[89,111,75],.32*temple)
    cheek=bell(x-47,20)*bell(z-1564-.36*(x-39),13)
    hollow=bell(x-60,18)*bell(z-1539-.69*(x-55),19)
    c+=face[:,None]*(cheek[:,None]*[31,24,8]-hollow[:,None]*[44,43,17])
    c+=face[:,None]*bell(x,22)[:,None]*bell(z-1463,10)[:,None]*[14,10,5]
    # Cooler, translucent shadow at the temple and the outside of the arms.
    vessel=bell(noise(X/18+fine*.03,y/24,z/36)-.06,.105)
    c=mix(c,[91,133,98],.16*vessel*(temple+S(220,280,x))*S(-1,.4,broad))
    u=.615*(x-206)-.79*(z-1345)
    muscle=S(201,268,x)
    c+=muscle[:,None]*(bell(u-92,53)*18-16*bell(u-183,28)+12*bell(u-251,28)-24*bell(u-300,21))[:,None]
    c-=bell(x-60-.38*(z-1439),7)[:,None]*bell(z-1437,38)[:,None]*S(-17,-98,y)[:,None]*18
    ear=bell(x-93,9)*bell(y+67,19)*bell(z-1597,38)
    c=mix(c,[124,85,44],.64*ear)
    if not np.any(face):return c
    def wash(rgb,t):
        nonlocal c
        c=mix(c,rgb,np.clip(face*t,0,1))
    # Forehead compression lines, slightly broken on the temple.
    for h,amplitude in [(1655,25),(1671,15)]:
        line=z-h-4*cos(.052*x)-1.9*sin(.118*X)-.55*tide
        c+=(face*bell(x,46)*(bell(line-1.6,1.4)*14-amplitude*bell(line,1.32)))[:,None]
    socket=1595+.345*(x-33)
    wash([60,71,35],.68*bell(x-34,24)*bell(z-socket-2,15))
    wash([22,22,10],.83*bell(z-socket,6.65)*S(8,19,x)*S(63,47,x))
    wash([82,74,42],.61*bell(z-socket+11+3*cos(.127*(x-33)),2)*bell(x-41,19))
    wash([217,213,122],.34*bell(z-socket+8,1.45)*bell(x-35,15))
    # Hand-shaped tail, heavy root. The bristles follow the arch.
    arc=1602+.49*(x-7)+3.6*bell(x-46,14)-.28*np.maximum(x-49,0)
    h=z-arc
    hairs=noise(x*.62-.32*h,.11*h,.22*y)+.55*sin(2.2*x-.93*h)
    bristle=.7*fine+1.5*hairs
    breadth=(5.65+2.55*bell(x-29,22))*S(70,50,x)
    brow=S(3,10,x)*S(70,56,x)*S(breadth+2,breadth-1.2,abs(h+bristle))
    wash([36,34,21],.54*bell(h,10.6)*S(3,17,x)*S(74,54,x))
    wash(base([22,21,13],p)+(9*hairs+8*sin(x*.25)+.6*h)[:,None],.41*brow)
    wash([84,78,40],.64*bell(x-5-.23*(z-1610),2.5)*bell(z-1618,14))
    # Nose wing, nostril and transition into the muzzle.
    wash([233,222,140],.47*bell(x,7)*bell(z-1560,31))
    wash([119,104,52],.49*bell(x-16,15)*bell(z-1542,13))
    wash([31,31,16],.98*bell(x-17,7.1)*bell(z-1542-.16*(x-16),3.7))
    wash([84,84,38],.74*bell(z-1536,4)*bell(x,21))
    wash([70,80,40],.54*bell(x-25+.51*(z-1547)+.33*tide,3.8)*bell(z-1529,21))
    wash([223,209,127],.32*bell(x-32+.53*(z-1546),4)*bell(z-1529,23))
    wash([103,98,53],.54*bell(x,4.2)*bell(z-1517,13))
    lip=z-1497.3+.042*x-.57*sin(.18*X)+.21*fine
    width=S(45,28,x)
    wash([110,86,47],.69*width*bell(lip-1,9))
    wash([204,168,90],.59*width*bell(lip+5.4,3.7))
    wash([40,33,22],width*S(4.5,1.2,abs(lip)))
    wash([44,44,21],.86*bell(x-35,5)*bell(lip+.35*(x-35),4))
    wash([79,84,44],.57*bell(x,25)*bell(z-1479,3.8))
    # Use the frontal wash on the face only. Preserve the pores in half-tones.
    i=np.flatnonzero(face)
    coords=90+X[i]+.16*tide[i],1700-z[i]+.2*fine[i]
    rgba=overlay('face',*coords,4)
    glaze=S(1569,1583,z[i])*S(1603,1591,z[i])
    glaze=np.maximum(glaze,S(1562,1576,z[i])*S(44,56,x[i])*S(1595,1587,z[i]))
    glaze=np.maximum(glaze,S(1594,1575,z[i])*S(1538,1552,z[i]))
    rgba+=glaze[:,None]*(overlay('face',*coords,29)-rgba)
    c[i]+=face[i,None]*(rgba[:,:3]-c[i]*rgba[:,3:]/255)
    return c
