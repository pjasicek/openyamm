"""Compare profiles in bind space. Same scale and origin on both curves."""
from stage import *
from PIL import ImageFont
s=Stage()
K=(177.1/107.88625268173915)/float(np.load(P/'work/height.npy'))
high=Mesh.load(P/'work/detail_low.npz',['Skin']).p['Skin']
low=s.v[:,:3]@C.T/K,s.f[(s.labels[s.f]=='Skin').all(1)]
z=np.arange(1480,1614,.1)
def section(v,f):
    tree=Tree(v,f)
    def depth(x,h):
        p=np.stack(np.broadcast_arrays(x,-300,h-23.5),axis=-1)*.001
        return 300-1000*tree.ray(p,[0,1,0])[0].astype(float)
    x=np.arange(-80,80,.05)
    widths=[]
    for h,cut in [(1548,85),(1516,85),(1481.8,110)]:
        widths.append(K*np.ptp(x[depth(x,h)>cut]))
    d=depth(.05,z)
    assert np.isfinite(d).all()
    chin=np.argmax(np.where(z<1502,d,-np.inf))
    nose=np.argmin(np.where((z>1525)&(z<1534),d,np.inf))
    line=np.interp(z,z[[chin,nose]],d[[chin,nose]])
    lift=K*(d-line)[(z>1505)&(z<1525)].max()
    return np.array(widths),d,lift,(chin,nose)
curves=[section(*low),section(*high[:2])]
names=['GLB','Detailed']
with (A/'face.txt').open('w') as log:
    print('natfsta0 cheek / mouth level / chin 25 21 8 px, each about +/- 1 px',file=log)
    print('rest levels before scale and torso shift 1548 / 1516 / 1481.8 mm',file=log)
    for name,(w,d,lift,ref) in zip(names,curves):
        print(name,'widths mm',w.round(2),'ratios %',(w[1:]/w[0]*100).round(2),
              'lip offset mm',round(lift,3),'chin / nose base levels',z[list(ref)].round(1),file=log)
        assert .80<=w[1]/w[0]<=.85 and 0<lift<=5
    delta=K*abs(curves[0][1]-curves[1][1])
    print('midline depth difference mm, mean / max / level of max',delta.mean(),delta.max(),z[delta.argmax()],file=log)
path=A/'18_sculpt_face.png'
card=Image.new('RGB',(3160,1400),(30,33,40))
card.paste(Image.open(path).crop((0,0,2800,1400)))
pen=ImageDraw.Draw(card)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
def label(x,y,t,col='#f4eee6'):
    pen.text((2800+x,y),t,font=font,fill=col)
label(24,22,'Midline in bind pose')
for row,(start,stop,origin,scale) in enumerate([(1480,1614,105,4.2),(1486,1536,141,11)]):
    def xy(d,h):
        return 2828+(d-origin)*scale,680+row*626-(h-start)*scale
    for h in range(start,stop,10):
        pen.line([xy(origin,h),xy(origin+290/scale,h)],fill='#39404c')
    for i,(_,d,lift,ref) in enumerate(curves):
        color=['#f0aa68','#89edff'][i]
        label(24+115*i,57,names[i],color)
        pen.line([xy(a,b) for a,b in zip(d,z) if start<=b<stop],fill=color,width=5-3*i)
        if row:
            pen.line([xy(d[j],z[j]) for j in ref],fill=color,width=1)
            label(24+i*149,1332,f'{names[i]} {lift:.2f} mm',color)
label(24,707,'Lip projection')
card.save(path)
