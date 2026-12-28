from parts import *
from PIL import Image
import rast

paint=P/'work/paint'
head=['Face','Crop','Cap','LEye','REye','LBrow','RBrow']
garment=['Doublet','Robe','Binding','Collar']
leather=['Belt','Tail','Buckle','Tab-1','Tab1','Purse','Latch','Stud','Flap']
# Binding coordinates and isolated parallel cameras. Right and left hands share paint.
views={
    'head':[(head,(0,-22,1554),411,az) for az in (0,-48,-90,180)],
    'wool':[(garment,(0,-25,880),1300,az) for az in (0,-90,180,90)],
    'gear': [(['R_Palm'],(-391,-93,811),259,az) for az in (-90,90)]+
            [(leather,(-85,-120,821),470,-21),(['R_Boot'],(-133,-41,179),419,-65)],
    'wood':[(['Club'],(0,0,180),582,az) for az in (0,-90,180,90)]
}
base=np.r_[V,B]
faces=np.r_[F,D+len(V)]
labels=np.concatenate([np.repeat(k,len(f)) for k,v,f,c,w in parts])
col=np.stack([palette[k] for k in np.r_[cl,bc]])
def camera(group,at,size,az):
    sel=np.isin(labels,group)
    u,inv=np.unique(faces[sel],return_inverse=True)
    im,idx,bc0,depth=rast.view(base[u]*.001,inv.reshape(-1,3),col[sel],az=az,at=np.array(at)*.001,size=size*.001,
                             ss=1,res=768,wh=.25 if group==['Club'] else 1,bg=(.27,.32,.38),buffers=True)
    keep=idx>=0
    im[keep]=.63*im[keep]+.37*col[sel][idx[keep]]
    return im,depth
if __name__=='__main__':
    for key,angles in views.items():
        images=[camera(*angle)[0] for angle in angles]
        full=np.hstack(images) if key=='wood' else np.vstack([np.hstack(images[:2]),np.hstack(images[2:])])
        Image.fromarray((full*255).clip(0,255).astype('uint8')).save(paint/f'{key}_in.png')
        small=Image.open(paint/f'{key}_in.png')
        small.thumbnail((600,600))
        small.save(P/f'work/tmp/src_{key}.jpg',quality=93)
