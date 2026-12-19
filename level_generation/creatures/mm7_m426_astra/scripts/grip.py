"""Cross-section controls for the disposable grip study. Coordinates in the hand frame, mm."""
import numpy as np
from math import sin,cos
def unit(v):
    return v/np.linalg.norm(v)

def frame(t,z):
    x=unit(np.cross(t,z))
    return np.array([x,np.cross(z,x),z]).T

def targets(local,paths,radius):
    # The cylinder runs from index to little finger. Section normals follow the bend.
    y=-radius-17.5
    z=91.
    for i,rows in enumerate(paths[:5]):
        p=[local[row] for row in rows]
        centre=np.array([q.mean(0) for q in p])
        if i==0:
            dst=np.array([[-45,-21,50],[-50,-37,61],[-42,-60,79],
                          [-25,-68,91],[-12,-65,93],[-7,-62,91]],float)
            for j,row in enumerate(rows):
                d=unit(np.gradient(dst,axis=0)[j])
                # Parallel transport the section about the thumb as it comes over the index.
                t=np.gradient(centre,axis=0)[j]
                t=unit(t)
                axis=unit(np.cross(t,d))
                a=1.69*min(1,j/4)**1.35
                spin=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
                R=frame(axis,d)@spin@frame(axis,t).T
                yield row,centre[j],dst[j],R
        else:
            lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
            for j,row in enumerate(rows[1:],1):
                t=unit(np.gradient(centre,axis=0)[j])
                source=frame([0,1,0],t)
                angle=(centre[0,2]-z)/(radius+12)+lengths[j]/(radius+8.9)
                if j==1:angle+=.035
                if i==4:angle+=np.interp(j,[0,1,3,5,6],[0,.14,.345,.455,.46])
                c,s=cos(angle),sin(angle)
                R=np.array([[1.,0,0],[0,c,-s],[0,s,c]])@source.T
                inner=((centre[j]-p[j])@source[:,1]).max()
                r=radius+max(7.7,inner)+1.4
                if j==1:r+=1
                if j in (3,6):r+=.45
                if j==7:r+=.84
                if i==4:r-=.09
                # The fingers converge on the cylinder as their pads taper.
                step=np.interp(j,[1,2,3,4,5,6],[18.90,17.85,16.6,15.6,13.4,13])
                x=step*(i-2.5)-(.34 if i==4 else 0)
                yield row,centre[j],np.array([x,y+r*c,z+r*s]),R

def clearance(q,tri,radius):
    # Distance of the shaft axis from each filled triangle projected onto the normal plane.
    a=q[tri,1:]-[-radius-17.5,91.]
    b=np.roll(a,1,1)
    d=b-a
    cross=a[:,:,0]*b[:,:,1]-a[:,:,1]*b[:,:,0]
    inside=(cross.min(1)>0)|(cross.max(1)<0)
    t=np.clip(-(a*d).sum(2)/np.maximum((d*d).sum(2),1e-12),0,1)
    distance=np.linalg.norm(a+t[:,:,None]*d,axis=2).min(1)
    distance[inside]=0
    return distance-radius
