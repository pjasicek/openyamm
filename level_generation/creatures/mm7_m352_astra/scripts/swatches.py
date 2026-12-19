"""Perspective-correct review of the bind mesh and the exported levels in the same camera."""
from ramps import *
from sheets import grid
from scipy.ndimage import map_coordinates
from tier_textures import apply
def raw(part,kind):
    return np.asarray(Image.open(tex/'raw'/part/f'texture_urls_0_{kind}.png').convert('RGB'))
def model():
    return (data['v']*1000,tri,data['normals'],data['uv']*[1,-1]+[0,1],data['head'])
def render(mesh,images,angle,center,span,w,h,look=None,tilt=0,distance=0,ss=2,unlit=False,sun=False,normal_maps=None):
    v,f,n,uv,head=mesh
    a,p=np.radians([angle,tilt])
    view=np.array([np.sin(a)*np.cos(p),-np.cos(a)*np.cos(p),np.sin(p)])
    right=unit(np.cross([0,0,1],view))
    up=np.cross(view,right)
    xyz=(v-center)@np.column_stack([right,up,-view])
    inv=distance/np.maximum(distance+xyz[:,2],1) if distance else np.ones(len(v))
    xyz[:,:2]=xyz[:,:2]*inv[:,None]*[h*ss/span,-h*ss/span]+[w*ss/2,h*ss/2]
    def channel(x):
        buf=np.ascontiguousarray(np.dstack((xyz[f],x)),np.float32)
        res=np.zeros((h*ss,w*ss),np.float32)
        z=np.full_like(res,16000)
        clay(ss*w,ss*h,res.ctypes.data,z.ctypes.data,len(buf),buf.ctypes.data)
        return res
    face=channel(np.broadcast_to(np.arange(1,len(f)+1)[:,None],f.shape)).round().astype(int)-1
    y,x=np.where(face>=0)
    ind=face[y,x]
    inv=inv[f]
    scale=channel(inv)[y,x]
    def attr(arr):
        return np.column_stack([channel(a*inv)[y,x]/scale for a in arr.transpose(2,0,1)])
    t=attr(uv)
    pixels=np.empty((len(x),3),'f')
    if normal_maps is not None:xy=np.empty((len(x),2),'f')
    for j,(rgb,mask,ramps) in enumerate(images):
        k=head[ind]==j
        def fetch(img):
            if img is None:return
            coord=(t[k,::-1]*len(img)-.5).T
            return np.column_stack([map_coordinates(c,coord,order=1,mode='nearest',output='f')
                        for c in img.transpose(2,0,1)])/255
        if normal_maps is not None:xy[k]=fetch(normal_maps[j][:,:,:2])*2-1
        base=fetch(rgb)
        pixels[k]=base if look is None else apply(base,fetch(mask),ramps[look])
    if look and not unlit:
        normal=unit(attr(n))
        if normal_maps is not None:
            from transfer_textures import frame
            edges=v[f[:,1:]]-v[f[:,:1]]
            delta=uv[:,1:]-uv[:,:1]
            tangent,bitangent=frame(edges[ind,0],edges[ind,1],delta[ind,0],delta[ind,1],normal)
            z=np.sqrt(np.maximum(0,1-(xy**2).sum(1,keepdims=True)))
            normal=unit(normal*z+tangent*xy[:,:1]-bitangent*xy[:,1:])
        key=unit(view+up*1.1) if sun else unit(view+up*.86-right*.68)
        sky=normal[:,2]
        light=.55+.13*sky+.53*np.maximum(0,normal@key)
        rim=np.maximum(0,normal@unit(-view+up*.5+right))**2
        pixels*=light[:,None]*[1.02,1,.985]+rim[:,None]*[.28,.34,.43]
    rgb=np.empty((*face.shape,3),np.uint8)
    rgb[:]=[51,59,68]
    rgb[y,x]=(pixels*255+.5).clip(0,255)
    return Image.fromarray(rgb).resize((w,h),Image.Resampling.BOX if sun else Image.Resampling.LANCZOS)
if __name__=='__main__':
    images=[(raw(part,'base_color'),None,None) for part in ('body','head')]
    assert all(im.shape==(4096,4096,3) for im,_,_ in images)
    mesh=model()
    views=[]
    for a in (0,-48,180):
        body=render(mesh,images,a,[0,0,830],1730,560,1070)
        head=render(mesh,images,a,[0,0,1488],370,560,720)
        page=Image.new('RGB',(560,1790))
        page.paste(body)
        page.paste(head,(0,1070))
        views.append((f'{a}°   /   unlit',page))
    grid('raw_paint',3,views)
