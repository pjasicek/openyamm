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
    y=-radius-15.06
    z=94.
    for i,rows in enumerate(paths[:5]):
        p=local[rows]
        centre=p.mean(1)
        if i==0:
            dst=np.array([[-48,-21,50],[-50,-30,54.8],[-51,-38.7,60],[-50,-48.7,66.45],
                          [-48,-57.7,72.6],[-45,-64.7,78.6],[-40,-70.4,88.6],[-33,-71.6,98],
                          [-29,-71,102],[-26,-72.4,105]],float)
            dst[:,1]+=np.linspace(0,1.87,len(rows))
            for j,row in enumerate(rows):
                d=unit(np.gradient(dst,axis=0)[j])
                # Parallel transport the section about the thumb as it comes over the index.
                t=np.gradient(centre,axis=0)[j]
                t=unit(t)
                axis=unit(np.cross(t,d))
                a=1.89*min(1,j/6)**1.35
                spin=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
                R=frame(axis,d)@spin@frame(axis,t).T
                yield row,centre[j],dst[j],R
        else:
            lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
            for j,row in enumerate(rows[1:],1):
                axis=unit(p[j,3]-p[j,7])
                dorsal=unit(p[j,1]-p[j,5])
                source=frame(dorsal,unit(np.cross(axis,dorsal)))
                angle=(centre[0,2]-z)/(radius+12)+lengths[j]/(radius+9.6)
                if i==4:angle+=np.interp(j,[0,1,3,7,10],[0,.12,.32,.45,.5])
                c,s=cos(angle),sin(angle)
                R=np.array([[1.,0,0],[0,c,-s],[0,s,c]])@source.T
                inner=((centre[j]-p[j])@source[:,1]).max()
                r=radius+max(8.7,inner)+.56
                if j==1:r+=1
                if j in (3,5):r+=.45
                if j==6:r+=.84
                if j==4:r+=.55
                step=np.interp(j,[1,2,3,4,5,7,9,10],[22.5,21.8,21.25,19.8,18.8,17.1,15.2,14])
                x=step*(i-2.5)-(.68 if i==4 else 0)
                if i==1 and j>1:x-=.43
                if j>=2:x-=1.22*max(0,i-2)
                # Contact flattens the sides of each pad against its neighbours.
                R[0]*=.755 if j>=6 else (.882 if j>=3 else .93)
                yield row,centre[j],np.array([x,y+r*c,z+r*s]),R

def clearance(q,tri,radius):
    # Distance of the shaft axis from each filled triangle projected onto the normal plane.
    a=q[tri,1:]-[-radius-15.06,94.]
    b=np.roll(a,1,1)
    d=b-a
    cross=a[:,:,0]*b[:,:,1]-a[:,:,1]*b[:,:,0]
    inside=(cross.min(1)>0)|(cross.max(1)<0)
    t=np.clip(-(a*d).sum(2)/np.maximum((d*d).sum(2),1e-12),0,1)
    distance=np.linalg.norm(a+t[:,:,None]*d,axis=2).min(1)
    distance[inside]=0
    return distance-radius
