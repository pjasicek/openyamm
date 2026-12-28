"""Textured character and keyed motion at the held socket, including the victim's sightline."""
from studio import *
from rows import sprite
a=world('Standing')
V=vertices(a,0)
top=V[:,2].max()
turn=[]
for i in range(5):
    q=sprite(497,i)
    im=Image.new("RGB",(352,520),bg)
    s=round(q.width*492/q.height)
    q=q.resize((s,492),Image.Resampling.NEAREST)
    im.paste(q,((352-s)//2,14),q)
    axis=fast.view_axes(-45*i,0)[0]
    x=scene(a,0)[0]@axis
    at=np.array([0,0,top/2])+axis*((x.min()+x.max())/2)
    assert np.ptp(x)*492/top<352
    turn.append([im,view(az=-45*i,h=520,at=at,size=top*520/492,width=352)])
sheet([turn[0]+turn[1]+turn[2],turn[3]+turn[4]],'turn')
if 'turn' in __import__('sys').argv:quit()
keys={'Standing':[0,18,42,61,83,96],'Walking':[0,5,11,16,22,28,33],'Jog':[0,4,7,10,14,18,21],
      'Fidget':[0,7,19,32,55,77,100,114],'Hit':[0,2,4,7,11,15,20,24],'Attack':[0,10,16,21,24,27,34,48],
      'Death':[0,4,8,13,18,23,30,40],'Dead':[0,15,30]}
for c,times in keys.items():
    rows=[]
    for az in (0,-90):
        el=24 if c=='Dead' else 5
        axes=np.array(fast.view_axes(az,el))
        box=np.vstack([scene(world(c),i)[0]@axes.T for i in times])
        at=(box.min(0)+box.max(0))/2@axes
        size=np.ptp(box[:,:2],axis=0).max()*1.04
        width=int(364*np.ptp(box[:,0])/size)+12
        rows.append([label(view(c,i,az=az,el=el,h=368,at=at,size=size,width=width),i) for i in times])
    sheet(rows,c)
sheet([[label(view('Attack',i,az=0,el=11,at=[0,0,1.10],size=4.12,h=580,width=320,persp=2.6),i) for i in times]
        for times in ([8,14,18,20,21,22],[23,24,25,26,27,32])],'victim')
rows=[]
for side in ('R','L'):
    row=[]
    for c,k in [('Standing',0),('Fidget',7),('Walking',15),('Jog',10),('Attack',16),('Attack',24)]:
        w=world(c)
        p=vertices(w,k)[tagsV=='Palm'+side].mean(0)
        row.append(label(view(c,k,h=330,at=p,size=.305,el=6),f'{side}   {c}  {k}'))
    rows.append(row)
sheet(rows,'hands')
# Reuse the measured trajectory without drawing another set of clay shoulders.
t,w=g.world('Attack')
out=Image.new('RGB',(1520,760))
for j,a in enumerate((0,-90)):
    mid=[0,-.766,1.286]
    im=view('Attack',24,az=a,at=mid,h=760,size=2.84)
    d=ImageDraw.Draw(im);x,y,z=fast.view_axes(a,0)
    for name,color in [('B_L_Hand','#4be9e6'),('B_R_Hand','#ffcea1'),('tip','#ff865e')]:
        path=[]
        for i in range(len(t)):
            pos=prop(w,i)[pv[:,0].argmax()] if name=='tip' else center(w,i,name)
            path.append(tuple(380+760/2.84*np.array([x,-y])@(pos-mid)))
        d.line(path,color,2)
        for i,(u,v) in enumerate(path):
            d.ellipse((u-3,v-3,u+3,v+3),fill=color)
            if i==24:d.ellipse((u-8,v-8,u+8,v+8),outline='white',width=3)
            if name=='tip' and i in (0,8,16,20,22,24,26,29,34,40):d.text((u+6,v-8),str(i),font=font,fill='white')
    out.paste(im,(j*760,0))
out.save(O/'trajectory.png')
