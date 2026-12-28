"""Standing sa0–4 registration in the enlarged bitmap's own pixel grid."""
from actor import *
from PIL import Image
from scipy.ndimage import binary_dilation,binary_erosion
import sys
ref=Image.open(P/'review/lead_native/head.png').convert('RGB')
_,W=g.world('Standing')
V=vertices(W,0)
shift=center(W,0,'B_Head')-[0,-.052,1.532]
m=ids('B_Head')&(tagsV=='Skin')&(V[:,1]<-.116+shift[1])
crown=V[ids('B_Head')&(tagsV=='Skin'),2].max()
height=crown-V[m,2].min()
print('crown to chin',height,'full',V[:,2].max())
# Reference crown at y=90, chin y=390. Corresponding centres on the skull
# axis behind the eyes. Retain the same scale for hair, ears and neck.
size=height*448/300
refpoints=[(712,0),(1537,0),(2433,0),(310,576),(1575,576)]
rows=[[],[],[],[]]
draft='draft' in sys.argv
if not draft:
    from detail import render
    from shape import S
    data=dict(np.load(P/'work/detail.npz'))
    z=data['Lockv']
    u=S(1.77,1.69,z[:,2])*S(.043,.09,z[:,1])
    M=C@W['HairTip'][0,:3]@body.ib[names.index('HairTip')]
    z+=(z@C@M[:,:3].T+M[:,3]-shift-z)*u[:,None]
    hi=render(data,{'Skin','Eye','Iris','Pupil','Lock','Tie','Fleece'})
for i,(x,y) in enumerate(refpoints):
    az=-45*i
    at=np.array([shift[0],-.055+shift[1],crown-height*(224-90)/300])
    native=np.array(ref.crop((x-208,y,x+208,y+448)))/255.
    lo=drawing(W,0,az,0,at,size,448,3)[:,16:432]
    sel=np.isin(tags,['Skin','Tie','Lock','Eye','Pupil','Iris'])
    silhouette=fast.draw(V,F[sel],body.C[sel],az,0,at,size,448,2,bg=np.zeros(3))[:,16:432]
    from scipy.ndimage import binary_fill_holes
    mask=binary_fill_holes(silhouette.max(2)>.1)
    outline=binary_dilation(mask)^binary_erosion(mask)
    if i==0:
        with open(O/'checks/widths.txt','w') as log:
            for label,j in zip(['vault','temple','ear','nose','mouth','chin'],[118,166,225,275,325,355]):
                width=np.any(native[j]!=native[j,0],axis=1).sum()/10
                print(label,j,width,mask[j].sum()/10,file=log)
                assert abs(width-mask[j].sum()/10)<=1.6
    overlay=native.copy()
    overlay[outline]=[.18,.97,1]
    rows[0].append(native)
    rows[1].append(lo)
    rows[3].append(overlay)
    if not draft:
        rows[2].append(hi(az,0,at-shift,size,448)[:,16:432])
fast.save([r for r in rows if r],O/'head.png')
