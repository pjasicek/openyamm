from frozen import *
from regions import rgb
colors=np.array([rgb[k] for k in G],np.float32)
def camera_at(yaw,el):
    a,e=np.radians([yaw,el])
    return np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)
def ref(name,box,size):
    im=Image.open(next((P/'references_hd').glob(name+'*'))).convert('RGBA')
    pic=Image.new('RGB',im.size,bg)
    pic.paste(im,mask=im.getchannel('A'))
    return pic.crop(box).resize(size,Image.Resampling.LANCZOS)
size=(540,734)
art=ref('01',(293,8,731,603),size)
mosaic([art]+[view(a,(0,0,1.421),.635,size,grey=np.full(len(G),.42),colors=colors if a==0 else None) for a in (0,25,78)],4,'s3b/locks')
size=(540,460)
mosaic([ref('06',(153,50,1103,859),size)]+[view(camera_at(0,el),(0,-.074,1.552),.305,size,grey=np.full(len(G),.42),colors=colors) for el in (-10,0,10)],4,'s3b/parting')
