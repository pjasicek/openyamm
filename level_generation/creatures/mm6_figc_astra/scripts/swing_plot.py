"""Plot the same 60 Hz cutting-point measurement as the lead's edge probe."""
from PIL import Image,ImageDraw,ImageFont
from steel import P,out,z,names,ref,np,mv,mag
from motion import unit,dot

j=names.index('Axe')
u=ref['Axe'][np.argmin(ref['Axe'][:,0])]
e=unit(u*[1,1,0])
def curve(data):
    R=data['AttackR'][:,j]
    point=data['AttackX'][:,j]*1000+mv(R,u)
    v=.06*np.gradient(point,axis=0)
    return mag(v),dot(v,mv(R,e)),dot(v,mv(R,np.cross(e,[0,0,1]))),dot(v,R[:,:,2])

old=curve(z)[0]
speed,edge,flat,haft=curve(np.load(out/'motion.npz'))
rise=speed[41:52]
assert np.min(rise/np.maximum.accumulate(rise))>=.95
assert speed.argmax()==51 and speed[54]>=5 and np.all(np.diff(speed[51:59])<0)
assert edge[51]>abs(haft[51]) and np.degrees(np.arctan2(abs(flat[51]),edge[51]))<=15
image=Image.new('RGB',(1416,760),'#141e28')
draw=ImageDraw.Draw(image)
ink,gray,gold,blue='#f5f6f7','#b7c5ce','#ffbd5b','#86c8eb'
def label(x,y,t,size,color=ink,anchor='lm',bold=False):
    font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
    draw.text((x,y),t,font=font,fill=color,anchor=anchor)
def xy(i,v):
    return 102+(i-36)*45,638-v*20
label(60,51,'Axe speed through impact',36,bold=True)
label(60,101,'Cutting point in m/s   ·   60 samples per second',22,gray)
for x,name,color in [(850,'Installed Stage 7',blue),(1160,'Stage 8',gold)]:
    draw.line((x,65,x+48,65),fill=color,width=5)
    label(x+64,65,name,22,color,bold=True)
for v in range(0,26,5):
    x,y=xy(36,v)
    draw.line((x,y,xy(63,v)[0],y),fill='#334555',width=2)
    label(x-20,y,str(v),20,gray,'rm')
for i in range(36,64,3):
    x,y=xy(i,0)
    draw.line((x,y,x,138),fill='#334555' if i!=51 else '#758594',width=2)
    label(x,y+30,f'{i/60:.2f}',20,gray,'mm')
for series,color in [(old,blue),(speed,gold)]:
    pts=[xy(i,series[i]) for i in range(36,64)]
    draw.line(pts,fill=color,width=5,joint='curve')
    for x,y in pts:draw.ellipse((x-5,y-5,x+5,y+5),fill=color)
for i in (48,51,54):
    for series,c,dx,dy in [(old,blue,-12,28 if i!=51 else -23),(speed,gold,18,-23)]:
        x,y=xy(i,series[i])
        if i==48:dx,dy=(-22,-32) if series is old else (14,32)
        if i==51 and series is old:dx,dy=-50,-46
        if i==51 and series is speed:dx,dy=60,0
        if i==54:dx,dy=(24,-26) if series is old else (-30,22)
        label(x+dx,y+dy,f'{series[i]:.1f}',22,c,'rm' if dx<0 else 'lm',True)
label(709,718,'Time in Attack (seconds)',21,gray,'mm')
image.save(P/'review/s8/swing.png')
