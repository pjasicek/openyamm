"""Visible cloth, including shaded folds, in the same daylit front pose."""
from paint import B,bitmap,Image,np
def read(frames,start,split,end):
    a,b,c=np.array(frames,dtype=int).transpose(0,3,1,2)
    cloth=(b[1]>b[0]+4)&(b[1]>b[2]+4)&(c[0]>c[1]+4)&(c[0]>c[2]+4)
    row=np.arange(len(cloth))[:,None]
    for name,i,j in [('vest',start,split),('legs',split,end),('both',start,end)]:
        k=cloth&(row>=i)&(row<j)
        assert k.sum()>50
        print(name,k.sum(),'pixels')
        for tag,rgb in zip('ABC',frames):
            x=rgb[k]
            print(tag,'sRGB Y\' 10 / 50 / 90',np.percentile(x@[.2126,.7152,.0722],[10,50,90]).round(1),'RGB10 / 50',np.percentile(x,[10,50],axis=0).round(1).tolist())
print('Native')
native=[np.array(bitmap(i,0).crop(bitmap(i,0).getbbox()))[:,:,:3] for i in [215,216,217]]
print(native[0].shape)
read(native,30,80,182)
print('Studio')
read([np.array(Image.open(B/f'body_{i}.png'))[:,545:1090,:3] for i in 'abc'],130,292,630)
print('Daylight')
read([np.array(Image.open(B/f'game/portraits/{4*k+1:02}-{i}-body.png'))[:,530:720,:3] for k,i in enumerate('abc')],153,284,550)
