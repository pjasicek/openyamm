"""Parametrize the folded cuff and the three dimensions of its four-control cage."""
import numpy as np
from math import sin,cos,pi,radians

def ease(a):
    t=min(1.,max(0.,a))
    return t*t*(3-2*t)

def cut(V,sec):
    coords=[]
    shape=[]
    for j,rail in enumerate(sec['bell'][1:9],1):
        f=(.33,.68,1,1,1,1,1,.52)[j-1]
        radius=(1,1,1,.985,.945,.9,.86,.86)[j-1]
        inset=(0,0,0,8,11,8,0,0)[j-1]
        for l,i in enumerate(rail):
            angle=2*pi*l/len(rail)
            u=cos(angle);v=sin(angle)
            depth=(122+inset)*f+(1-f)*(40 if j<7 else 52)
            size=f*radius*(92+5*cos(4*angle+.56))+(1-f)*(55 if j<7 else 50)
            size+=sin(pi*f)*(11 if j<7 else 2)
            hang=(1168-V[i,2]-depth)/540
            width=size*u*(1+.18*v)
            deploy=f*radius*(.07+1.026*(max(0.,-v-.28)/.72)**1.05)+f*(-21+67*v+12*u)/540
            if j==2:deploy+=max(-v,0)**1.2*(.22+.26*u*u)
            pinch=ease((.16-v)/.73)
            xnew=(size*(1-.875*pinch*f)+sin(pi*f)*(26 if j<7 else -12))*u
            if j==2:xnew+=42*max(-v,0)**2*u
            coords.append([xnew-width,deploy-hang,hang])
            shape.append([width,size*v,-depth-540*hang])
    def rotate(i,j,angle):
        R=np.eye(3)
        c,s=cos(radians(angle)),sin(radians(angle))
        R[i,i]=R[j,j]=c
        R[i,j],R[j,i]=-s,s
        return R
    basis=rotate(1,2,8)@rotate(2,0,-14)@rotate(0,1,-2)
    drop=np.array([78.,42.,-536.])
    shift=np.array([[10,-12,0],basis[:,0]*.15,drop*.16,drop+540*basis[:,2]])
    positions=np.array(shape)@basis.T+np.c_[np.ones(len(coords)),coords]@shift
    return positions+[235,20,1168],coords,basis,shift
