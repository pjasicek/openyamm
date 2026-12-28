from actor import *
from PIL import Image,ImageDraw,ImageOps
def picture(im):return Image.fromarray((im*255).astype('uint8'))
def pair(native,x):
    return native.resize((round(native.width*x/native.height),x),Image.Resampling.NEAREST)
t,W=g.world('Standing')
V=vertices(W,0);H=V[:,2].max()
ref=Image.open(P/'review/lead_native/stand.png').convert('RGB')
out=Image.new('RGB',(3*748,1080),(31,34,41))
for i,(l,h) in enumerate([(0,472),(478,862),(868,1184),(1190,1644),(1650,2104)]):
    az=-45*i
    img=pair(ref.crop((l,0,h,788)),540)
    xy=scene(W,0)[0]@fast.view_axes(az,0)[0]
    offset=fast.view_axes(az,0)[0]*(xy.max()+xy.min())*.5
    fig=picture(drawing(W,0,az,0,offset+[0,0,H/2],H*788/772,540))
    x,y=(i%3)*748,(i//3)*540
    out.paste(img,(x+(336-img.width)//2,y))
    out.paste(fig.crop((64,0,476,540)),(x+336,y))
for j,res in enumerate([96,200]):
    for i,angle in enumerate([0,-90]):
        img=picture(drawing(W,0,angle,0,[0,0,H/2],H*1.04,res,ss=3))
        out.paste(img,(1496+172+i*290-img.width//2,645+j*167))
out.save(O/'compare.png')
print('height',H,'weapon length',np.ptp(pv[:,0]),'head',np.ptp(V[ids('B_Head')&(tagsV=='Skin'),2]),'shoulders',np.ptp(V[(V[:,2]>1.25)&(V[:,2]<1.4)&(tagsV=='Skin'),0]),'belt',V[tagsV=='Belt',2].mean(),'knees',[center(W,0,'B_'+s+'_Calf')[2] for s in 'LR'])
