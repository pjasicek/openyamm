"""Sample the MM9 skeletons in mage units. Measure the shoulder line from both clavicles."""
from transfer6 import *
pairs=dict(Walking=['guard Walking'],Jog=['guard Running'],Running=['guard Running'],
    Attack=['lichking AttackMelee','guard AttackMelee'],
    Cast=['lichking ResurrectSpell','evilsorcerer AttackRanged'],
    Hit=['dookmilitia Hit2','lich Hit','evilsorcerer Hit'],
    Death=['dookmilitia Death','clansoldier Death','evilsorcerer Death2'])
def normalize(v):return v/length(v)[...,None]
def triad(across,up):
    z=normalize(up)
    y=normalize(np.cross(z,across))
    return np.stack((np.cross(y,z),y,z),axis=-1)
def mm9(key):
    name,clip=key.split()
    g=Glb(root/f'assets_source/worlds/mm9/models/mm9_{name}.glb')
    m=Model(g)
    names=[o['name'].removeprefix('Bip01 ') for o in g.json['nodes']]
    ids=['Pelvis','Spine','Spine1','Spine2','Neck','Head']
    for side in ['L','R']:
        ids+=[side+' '+k for k in ['Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0']]
    j=[names.index(k if k in names else ('LHand1' if k=='L Hand' else k+'2')) for k in ids]
    worlds=np.array([m.world(m.sample('Standing',0))[j]]+[m.world(m.sample(clip,t))[j] for t in m.clip_times(clip)])
    pos=worlds[:,:,:3,3]@C.T
    scale=823/(length(pos[0,11]-pos[0,10])+length(pos[0,12]-pos[0,11]))
    pos*=scale
    axes0=normalize((C@worlds[:,:,:3,:3]).swapaxes(-2,-1)).swapaxes(-2,-1)
    r=axes0@trans(axes0[0])
    x=pos[:,7]-pos[:,15]
    for k in range(1,4):
        r[:,k]=triad(x,pos[:,4]-pos[:,k-1])
    r[:,0]=triad(pos[:,10]-pos[:,18],pos[:,1]-pos[:,0])
    return pos[1:],r[1:]
def compare():
    import take6,clay
    take6.source=mm9
    for role,opts in pairs.items():
        for name in opts:
            if role=='Running':continue
            if role in stride:take6.walks.append(name)
            frames=rough(name)
            strip=Image.new('RGB',(16*124,166))
            for j,pose in enumerate(frames):
                for k,angle in enumerate([0,-90]):
                    tile=clay.render(pose/1000,angle,124,166,[*(pose[3316:3500,:2].mean(0)/1000),.88],3.05,distance=5)[0]
                    strip.paste(tile,(124*(2*j+k),0))
            strip.save(w/(name+'.png'))
    for i,grp in enumerate((['Walking','Jog','Running','Attack'],['Cast','Hit','Death'])):
        a=[]
        for role in grp:
            for name in pairs[role]+[chosen[role]]:
                im=Image.open(w/(name+'.png'))
                if name==chosen[role]:
                    im=im.copy()
                    orig=Image.open(w/'library'/(role+'6.png'))
                    for j,k in enumerate(np.linspace(0,9,8).round().astype(int)):
                        for v in range(2):
                            im.paste(orig.crop((180*k,272*v,180*k+180,272*v+272)).resize((124,166)),(124*(j*2+v),0))
                ImageDraw.Draw(im).text((3,0),name,fill='white',font=font(14,True))
                a.append(im)
        Image.fromarray(np.vstack(a)).save(w/f'compare{i}.png')
if __name__=='__main__':compare()
