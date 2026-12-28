"""Orthographic colour guides and depth for the nine projections."""
import numpy as np
from PIL import Image
from raster import P,tri_raster
S=576
views=[-43,0,43,-90,90,180,-136,'above',136]
work=P/'work'
q=dict(np.load(work/'geo_Head.npz'))
g=dict(np.load(work/'rig.npz'))
face=g['mats'][g['mat'][q['tri']]]
v=q['v'][q['f']]*1000
def camera(view):
    if view=='above':return np.array([[1,0,0],[0,-1,0],[0,0,1.]])
    ca,sa=np.cos(np.radians(view)),np.sin(np.radians(view))
    return np.array([[ca,sa,0],[0,0,-1],[sa,-ca,0]])
def project(p,cam):
    return ((p-[0,-6,1613])@cam.T)*[S/304,S/304,1]+[S/2,S/2,0]
def render(view,paint=False):
    cam=camera(view)
    p=project(v,cam)
    d=np.full((S,S),-1000.)
    img=np.full((S,S,3),[34,54,67],dtype='u1')
    colors=dict(Hair=[193,193,193],Lash=[41,28,21],Iris=[64,55,43],Limbus=[31,29,25],
                Pupil=[10,9,7],Eye=[187,163,148],Lip=[149,94,83],Ear=[190,137,116])
    for i,r,c,b in tri_raster(p[:,:,:2],S,S,.002):
        z=b@p[i,:,2]
        ok=z>d[r,c]
        r,c,b=r[ok],c[ok],b[ok]
        d[r,c]=z[ok]
        if paint:
            color=np.broadcast_to(colors.get(face[i],[201,151,131]),(len(b),3)).copy()
            if face[i]=='Face':
                x,y,h=(b@v[i]).T
                x=abs(x)
                stroke=(x>45)&(y<-26)&(y>-80)&(abs(h-1597-.44*(y+26))<8+.08*(y+26))
                brow=(y<-63)&(abs(x-33)<22)&(abs(h-1622-.13*(x-33))<3)
                color[stroke]=[156,75,61]
                color[brow]=[63,39,26]
            l=.81+.22*((b@q['n'][i])@(.52*cam[2]+[0,0,.84]))
            img[r,c]=color*l[:,None]
    return d,img
if __name__=='__main__':
    img=np.array([render(a,True)[1] for a in views])
    Image.fromarray(img.reshape(3,3,S,S,3).transpose(0,2,1,3,4).reshape(3*S,3*S,3)).save(work/'repaint/input.png')
