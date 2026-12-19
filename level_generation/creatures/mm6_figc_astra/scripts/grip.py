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
    # Catch the web in the crook between index and thumb as the metacarpal folds in.
    web={71:(-47.5,-11,75),86:(-36,-20,72),87:(-46.5,-6,86),102:(-44,-13,84),
         107:(-49,-11,66),108:(-44,-14,72),109:(-42,-24,69),
         115:(-51,-14,73),116:(-45,-17,78),117:(-35,-26,79),
         123:(-55,-21,79),124:(-45,-24,80),125:(-32,-31,82)}
    start=paths[0][0][0]-103
    for i in [71,86,87,102]:
        yield [start+i],local[start+i],np.array(web[i]),np.eye(3)
    for i,rows in enumerate(paths[:5]):
        p=local[rows]
        centre=p.mean(1)
        if i==0:
            dst=np.array([[-48,-21,50],[-50,-27,58],[-51,-34,68.3],[-51,-43,74.2],
                          [-49,-52,78],[-46,-61,83],[-41,-69.5,90],[-32,-74.7,99],
                          [-27,-75,102],[-23,-75,104]],float)
            dst[:,1]+=np.linspace(0,1.16*(19-radius),len(rows))
            for j,row in enumerate(rows):
                d=unit(np.gradient(dst,axis=0)[j])
                # Parallel transport the section about the thumb as it comes over the index.
                t=np.gradient(centre,axis=0)[j]
                t=unit(t)
                axis=unit(np.cross(t,d))
                a=1.89*min(1,j/6)**1.35
                spin=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
                R=frame(axis,d)@spin@frame(axis,t).T
                yield [k for k in row if k-start not in web],centre[j],dst[j],R
                for k in row:
                    if k-start in web:yield [k],local[k],np.array(web[k-start]),np.eye(3)
        else:
            lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
            for j,row in enumerate(rows[1:],1):
                axis=unit(p[j,3]-p[j,7])
                dorsal=unit(p[j,1]-p[j,5])
                source=frame(dorsal,unit(np.cross(axis,dorsal)))
                angle=(centre[0,2]-z)/(radius+12)+lengths[j]/(radius+9.6)
                c,s=cos(angle),sin(angle)
                R=np.array([[1.,0,0],[0,c,-s],[0,s,c]])@source.T
                inner=((centre[j]-p[j])@source[:,1]).max()
                r=radius+max(8.7,inner)+.54
                if j==1:r+=1
                if j in (3,6):r+=.45
                if j==7:r+=.94
                if j>=8:r-=[.4,1.4,2.4][j-8]
                x=[-33,-10.9,10.9,31.9][i-1]*(1-.155*(j/10)**2)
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
