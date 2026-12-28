from boards import *
_,w=g.world('Standing')
x=skin(w,0)
d=np.load(W/'detail_surface.npz')
q=[]
for name,v,f in [('Game',x,F),('Detailed',d['v'],d['f'])]:
    if name=='Detailed':v=v-[0,.00743,0]
    for a in [0,-45,-90]:
        pic=fast.draw(v[:,[0,2,1]]*[1,-1,1],f,np.full((len(f),3),.58),a,0,[0,-.041,1.555],.438,540,persp=1)
        q.append((Image.fromarray((pic*255).astype('uint8')),f'{name}   1 m   {a}°'))
board('a3_head',q,3)
board('a3_feet',[(draw(x,a,12,[s*.174,.108,.055],.50,416),f'{k} foot    {a}°')
              for k,s in [('R',-1),('L',1)] for a in (s*42,s*92,180)],3)
film(True)
with (OUT/'a3_motion.txt').open('w') as log:
    p=w['B_Spine2'][:,:3,3]+w['B_Spine2'][:,:3,2]*.10
    print('sternum range xyz mm',np.ptp(p,axis=0)*1000,file=log)
    t,w=g.world('Death')
    print('head turn',np.degrees(np.arcsin(w['B_Head'][-1,0,2])),file=log)
    t,w=g.world('Sprint')
    q=channels(g,'Sprint',np.linspace(0,1,145),linear=True)
    for k in range(144):
        x=skin(q,k)
        if x[:,1].min()<-.00002:
            print('sprint',k/8,part[x[:,1].argmin()],round(x[:,1].min()*1000,3),file=log)
