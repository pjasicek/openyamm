"""Perspective proof of the two frozen UV sets on actual Standing frame zero."""
from review import *
from bind import skin
from frozen import layout
from scipy.ndimage import map_coordinates
import sys
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import LUMA,srgb_to_linear

temp=work/'s3'
tex=P/'textures'
plates=out/'s3'
parts={'body':2048,'head':1024}
rig=np.load(work/'motion.npz')
pose=skin(1000*rig['StandingX'][0],rig['StandingR'][0])
rot=np.einsum('ij,jkl->ikl',rig['weights'],rig['StandingR'][0])
normal=unit(np.einsum('fcij,fcj->fci',rot[T],N))
uv=np.empty((len(T),3,2))
group=np.empty(len(T),int)
for index,part in enumerate(parts):
    a=layout(part)
    uv[a['which']]=a['uv']
    group[a['which']]=index
uv[:,:,1]=1-uv[:,:,1]

def byte(rgb):return np.clip(np.rint(rgb),0,255).astype('u1')

def load_raw():
    return {p:np.asarray(Image.open(temp/f'{p}_raw.png')) for p in parts}

class View:
    def __init__(self,width,height,scale,distance,centre,angle=0,pose=pose,T=T,normal=normal,uv=uv,group=group,tags=tags,V=V):
        self.size=width,height
        axes=camera(angle)
        q=(pose-centre)@axes.T
        depth=distance-q[:,2]
        q[:,:2]=q[:,:2]*[1,-1]*(scale*distance/depth[:,None])+[width/2,height/2]
        q[:,2]=-1000/depth
        values=np.broadcast_to(np.arange(1,len(T)+1)[:,None],T.shape)
        buf=np.ascontiguousarray(np.dstack((q[T],values)),np.float32)
        img=np.zeros((height,width),np.float32)
        z=np.zeros_like(img)
        clay(width,height,img.ctypes.data,z.ctypes.data,len(T),buf.ctypes.data)
        y,x=self.y,self.x=np.nonzero(img)
        f=self.face=np.rint(img[y,x]).astype(int)-1
        a,b,c=q[T[f],:2].transpose(1,0,2)
        b-=a
        c-=a
        u,v=(np.c_[x,y]+.5-a).T
        den=b[:,0]*c[:,1]-b[:,1]*c[:,0]
        r=(u*c[:,1]-v*c[:,0])/den
        s=(v*b[:,0]-u*b[:,1])/den
        weights=np.c_[1-r-s,r,s]/depth[T[f]]
        weights/=weights.sum(1,keepdims=True)
        def interp(tris):return np.einsum('ij,ijk->ik',weights,tris[f])
        self.uv=interp(uv)
        self.xyz=interp(V[T])
        n=unit(interp(normal))@axes.T
        # Same soft key for every cloth, skin and tier, no specular.
        self.light=.64+.36*np.maximum(0,n@unit(np.array([-.34,.49,.8])))
        self.tag=tags[f]
        self.sample={}
        for i,(p,size) in enumerate(parts.items()):
            mask=group[f]==i
            self.sample[p]=mask,self.uv[mask,::-1].T

    def pixels(self,maps):
        rgb=np.empty((len(self.x),maps['body'].shape[2]),np.float32)
        for p,(mask,coord) in self.sample.items():
            coord=coord*np.array(maps[p].shape[:2])[:,None]-.5
            for j,channel in enumerate(maps[p].transpose(2,0,1)):
                rgb[mask,j]=map_coordinates(channel,coord,order=1,mode='nearest',output=np.float32)
        return rgb

    def render(self,maps):
        w,h=self.size
        image=np.zeros((h,w,3),'u1')
        image[:]=np.linspace([55,64,76],[29,34,41],h)[:,None]
        image[self.y,self.x]=byte(self.pixels(maps)*self.light[:,None])
        return Image.fromarray(image)

def head_view():return View(576,648,2.1,1000,[0,-70,1566])
def full_view(angle=0):return View(840,1740,.92,3000,[0,0,850],angle)
def chest_view():return View(576,648,1.08,3000,[0,-90,1148])

if __name__=='__main__':
    raw=load_raw()
    for name,v in [('face',head_view()),('front',full_view()),('back',full_view(180)),('chest',chest_view())]:
        v.render(raw).save(temp/f'raw_{name}.png')
