from film import *
from review import frame,without
def rigged(role,t):
    ts,x,r=loadtake(role)
    k=abs(ts-t).argmin()
    return modelpose(x[k],r[k])
def corpse():
    for role,ts in [('Death',[.53,.85,1.10]),('Dead',[.7])]:
        shots=[]
        for t in ts:
            m=rigged(role,t)
            for i,a in enumerate((0,45,90,135,180,225,270,315,15)):
                for dist in [3,4,5]:
                    d=dist*1000
                    h=570 if t<1.04 and role=='Death' else 200
                    # Reframe from the same eye height so the near tip and hem stay in the shot.
                    cy=-240 if h>300 else -720
                    distance=np.hypot(d,1500-h)
                    centre=np.array([0,cy,h])
                    axis=turn(2,a)@np.array([0,-d,1500-h])/distance
                    horizontal=unit(np.cross([0,0,1.],axis))
                    vertical=np.cross(axis,horizontal)
                    offset=m['v']-centre
                    size=abs(offset@np.array([horizontal*262/416,vertical]).T)
                    span=max(1660,2.1*np.max(size*distance/(distance-offset@axis)[:,None]))
                    im=frame(m,a,416,262,centre,span,distance=distance,elevation=np.degrees(np.arctan2(1500-h,d)))
                    shots.append(label(im,f'{role}    {t:.2f} s      /      {a}°      /      {dist} m'))
            sheet(shots,3).save(R/f'{role}_{round(t*100):03}.png')
            shots=[]
def shoulder():
    ims=[]
    for t in [.45,.60,.67]:
        m=rigged('Attack',t)
        ts,x,r=loadtake('Attack')
        j=abs(ts-t).argmin()
        for name,yaw in [('Front',0),('Behind',155)]:
            center=x[j,ids['R UpperArm']]
            for keep in [[],['back','shoulders','clasp']]:
                mask=np.r_[without(surface,*keep),np.ones(len(blade['tri']),bool)]
                ims.append(frame(m,yaw,342,334,center,654,f'{name}    /    {t:.2f} s',mask=mask))
    sheet(ims,4).save(R/'shoulder.png')
def player():
    shots=[]
    for time in [.30,.45,.53,.60,.67,.80]:
        m=rigged('Attack',time)
        shots.append(frame(m,0,616,412,(0,0,1500),2320,f'5 m     /     {time:.2f} s',distance=5000,offset=(308,93)))
    sheet(shots,3).save(R/'player.png')
def spin():
    m=rigged('Standing',0)
    for yaw in range(0,360,3):
        yield frame(m,yaw,528,640,(0,-116,838),1930,distance=4800,elevation=7)
def lineup():
    crew=[('gua','Guard',107.27),('pmn2','Mage',99.944016),('cle','Cleric',110.),('figc','Fighter',126.027899),
          ('pman_v2','Peasant',101.19956),('nobl','Installed',109.874099),('stand','Astra',109.874099)]
    lineup=[]
    metres=[]
    for k,name,scale in crew:
        obj=rigged('Standing',0) if k=='stand' else posed(k)
        center=(obj['v'][:,0].max()+obj['v'][:,0].min())*.5
        metres.append(frame(obj,0,242,494,(center,0,952),2050,f'{name}    /    {obj["v"][:,2].max()/1000:.3f} m'))
        obj['v']*=scale/1000
        center=(obj['v'][:,0].max()+obj['v'][:,0].min())*.5
        lineup.append(frame(obj,0,242,494,(center,0,114),246,f'{name}    /    {obj["v"][:,2].max():.1f} units'))
    sheet(lineup+metres,len(crew)).save(R/'lineup_rig.png')


def portrait():
    m=rigged('Standing',0)
    shots=[frame(m,a,554,536,(0,21,1550),354,f'Yaw {a}°   /   elevation {e}°',distance=1600,elevation=e,mask=m['tri'][:,0]<len(V))
           for e in (35,-30) for a in (0,-35,35)]
    cleric=posed('cle')
    shots[3:3]=[frame(cleric,a,554,536,(0,-61,1460),354,f'Cleric   /   yaw {a}°   /   elevation 35°',
                       distance=1600,elevation=35) for a in (0,-35,35)]
    sheet(shots,3).save(R/'above.png')
if __name__=='__main__':
    portrait()
    if 'portrait' in sys.argv:sys.exit(0)
    player()
    shoulder()
    lineup()
    corpse()
    movie("Turntable",spin(),30)
