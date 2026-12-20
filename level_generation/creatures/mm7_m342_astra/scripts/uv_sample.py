"""Orthographic unlit UV sampling at twice the review resolution."""
from clay import Image,clay,unit,np

def sample(v,tri,uv,angle,center,span,w,h,tilt=0):
    a,p=np.radians([angle,tilt])
    view=np.array([np.sin(a)*np.cos(p),-np.cos(a)*np.cos(p),np.sin(p)])
    right=unit(np.cross([0,0,1],view))
    up=np.cross(view,right)
    xyz=(v-center)@np.column_stack([right,up,-view])*[2*h/span,-2*h/span,1]+[w,h,3000]
    def channel(x):
        buf=np.ascontiguousarray(np.dstack((xyz[tri],x)),np.float32)
        res=np.zeros((h*2,w*2),np.float32)
        z=np.full_like(res,16000)
        clay(2*w,2*h,res.ctypes.data,z.ctypes.data,len(buf),buf.ctypes.data)
        return res
    face=channel(np.broadcast_to(np.arange(1,len(tri)+1)[:,None],tri.shape)).round().astype(int)-1
    y,x=np.where(face>=0)
    f=face[y,x]
    t=np.column_stack([channel(a)[y,x] for a in uv.transpose(2,0,1)])*[1,-1]+[0,1]
    def image(pixels):
        rgb=np.empty((*face.shape,3),np.uint8)
        rgb[:]=[35,41,51]
        rgb[y,x]=np.clip(pixels,0,255)
        return Image.fromarray(rgb).resize((w,h),Image.Resampling.LANCZOS)
    return t,f,image,channel,y,x,view,up,right
