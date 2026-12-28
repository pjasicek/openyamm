from actor import *
from PIL import Image,ImageDraw
def tag(im,k):
    q=Image.fromarray((im*255).astype('uint8'))
    d=ImageDraw.Draw(q)
    d.text((3,1),str(k),fill='#e3e1d3')
    return np.asarray(q)/255
def strip(c,handsOnly=False,bodyOnly=False):
    t,W=g.world(c)
    keys={'Attack':[0,6,12,16,19,21,22,23,24,25,26,27,30,37,43,48],
          'Death':[0,2,3,4,5,6,8,11,15,17,20,24,28,30,34,40],
          'Fidget':[0,3,5,8,13,20,25,32,55,77,91,100,107,111,114],
          'Hit':[0,1,2,3,4,6,8,10,12,14,16,18,20,22,24]}.get(c,np.linspace(0,len(t)-1,12,dtype=int))
    if bodyOnly and c=='Jog':keys=[0,2,4,5,6,8,9,10,11,13,14,15,16,17,19,21]
    rows=[[] for i in range(6)]
    for i in keys:
        v,f,rgb=scene(W,i)
        for h,a in enumerate(() if handsOnly else (0,-90)):
            xyz=v@np.array(fast.view_axes(a,0)).T
            mid=(v.max(0)+v.min(0))*.5
            size=np.ptp(xyz,axis=0)[:2].max()*1.054
            at=np.array(fast.view_axes(a,0)).T@((xyz.max(0)+xyz.min(0))*.5)
            rows[h].append(tag(fast.draw(v,f,rgb,a,0,at,size,396,2),i))
        if bodyOnly:continue
        for h,(s,k) in enumerate([('L',1),('R',-1)]):
            M=W['B_'+s+'_Hand'][i]
            x=(v-C@M[:3,3])@C@M[:3,:3]
            # Isolate the forearm and prop together. Long shaft faces span the close crop.
            forearm=ids('B_'+s+'_Forearm')|np.isin(tagsV,['Palm'+s,'Cuff'+s,'Stud'+s])
            sel=np.r_[forearm,np.ones(len(pv),bool)][f].all(1)
            for j,(a,b) in enumerate([(146,k*48),(-16,-k*51)]):
                rows[2+h*2+j].append(fast.draw(x,f[sel],rgb[sel],a,b,[0,.052,-.014*k],.336,320,2)[:,40:280])
    def blocks(group):
        cuts=(len(keys)+1)//2
        return [r[j:j+cuts] for j in [0,cuts] for r in group]
    if not handsOnly:fast.save(blocks(rows[:2]),O/(c+'.png'))
    if not bodyOnly:fast.save(blocks(rows[2:]),O/(c+'Hands.png'))
def blow():
    t,W=g.world('Attack')
    rows=[[] for a in range(6)]
    for i in [8,14,18,20,21,22,23,24,25,26,27,31,37,42]:
        v,f,col=scene(W,i)
        for h,a in enumerate([0,44,-44,90,-90]):
            rows[h].append(fast.draw(v,f,col,a,6,center(W,i,'B_Spine2')+[0,-.09,.037],1.08,320,2))
        rows[-1].append(tag(fast.draw(v,f,col,0,11,[0,0,1.10],3.24,320,2,persp=2.6),i))
    fast.save([r[j:j+7] for j in (0,7) for r in rows],O/'shoulders.png')
    out=Image.new('RGB',(1740,870))
    for j,a in enumerate([0,-90]):
        mid=[0,-.766,1.286]
        im=Image.fromarray((drawing(W,24,a,0,mid,2.84,870)*255).astype('uint8'))
        d=ImageDraw.Draw(im);x,y,z=fast.view_axes(a,0)
        for label,col in [('B_L_Hand','#4be9e6'),('B_R_Hand','#ffcea1'),('tip','#ff865e')]:
            path=[]
            for i in range(len(t)):
                loc=prop(W,i)[pv[:,0].argmax()] if label=='tip' else center(W,i,label)
                path.append(tuple(435+870/2.84*np.array([x,-y])@(loc-mid)))
            d.line(path,col,2)
            for i,(u,v) in enumerate(path):
                d.ellipse((u-3,v-3,u+3,v+3),fill=col)
                if i==24:d.ellipse((u-8,v-8,u+8,v+8),outline='white',width=3)
            for i in ([0,8,16,20,22,24,26,29,34,40] if label=='tip' else []):
                u,v=path[i];d.text((u+6,v-8),str(i),fill='white')
        out.paste(im,(870*j,0))
    out.save(O/'trajectory.png')

    corpse()
def corpse():
    _,W=g.world('Dead')
    fast.save([[drawing(W,0,a,b,[0,.43,.207],2.29,536) for a,b in [(0,90),(12,17),(-69,19),(132,15)]]],O/'corpse.png')
def victim(W):
    fast.save([[tag(drawing(W,i,0,11,[0,0,1.10],4.12,736,2,persp=2.6)[:,176:560],i) for i in range(22,27)]],O/'victim.png')
if __name__=='__main__':
    import sys
    if len(sys.argv)==1:blow()
    if 'Dead' in sys.argv[1:]:corpse()
    for c in sys.argv[1:] or body.clips:strip(c)





