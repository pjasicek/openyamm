"""One-off comparison with the STOP B inputs. Check every accessor and render both sets in one light."""
from view import *
from boards import save,select
import view,hashlib
old=[]
for model,file,digest in [(g,'mm7_m438','248f9cf9c5bcbe5af2b7b650d0d5c6ef03c702f5f71d9f4ff4f483ec6a7f0a0d'),
                          (prop,'mm7_m438_forearm_astra','09b69d0ecdd4e22e112f00c081b4876e071c297c69b11e379689d5089daa08f9')]:
    path=W/'s4/before'/(file+'.glb')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    prior=G('',path)
    old.append(prior)
    for k in ('nodes','scenes','skins','animations','meshes','textures','images','extensions'):
        assert prior.j.get(k)==model.j.get(k),k
    assert len(model.j['accessors'])==len(prior.j['accessors'])
    changed=set()
    for i in range(len(model.j['accessors'])):
        if prior.acc(i).tobytes()!=model.acc(i).tobytes():changed.add(i)
    print(file,digest,'mesh, LODs, shadows, bind, UVs and hierarchy unchanged')
    for animation in model.j.get('animations',[]):
        count=0
        for chan in animation['channels']:
            i=animation['samplers'][chan['sampler']]['output']
            if i not in changed:continue
            key=model.n[chan['target']['node']]['name']
            start=np.where(np.any(prior.acc(i)!=model.acc(i),axis=1))[0][0]
            print(animation['name'],key,chan['target']['path'],'first change at',start)
            assert animation['name'] in ('Death','Dead') and key in ('B_L_Thigh','B_L_Calf','B_L_Foot','B_L_Toe0')
            assert animation['name']=='Dead' or start>=30
            changed.remove(i)
            count+=1
        print(animation['name'],count,'changed output arrays')
    assert not changed,changed
    print(len(model.j['accessors']),'accessors checked')
m=pose('Standing',0)
skin=Image.new('RGB',(2460,2*765),bg)
for col,(az,dist,w,x) in enumerate([(0,1,766,0),(178,1,766,766),(0,3,464,1532),(180,3,464,1996)]):
    for row,(actor,weapon) in enumerate([old,(g,prop)]):
        view.g,view.prop=actor,weapon
        center=(0,0,1.402 if dist==1 else .882)
        pic=render(m,az,center=center,dist=dist,span=.765*dist,size=730,w=w,aa=2)
        skin.paste(pic,(x,row*765+31))
        draw(skin,x+21,row*765+6,['STOP B','STOP B2'][row]+f'     /     {dist} m     /     '+('Front' if not az else 'Back'),17,gold)
save(skin,'skin')
out=Image.new('RGB',(5*440,3*368),bg)
knee=(parts=='L trouser')&(abs(np.r_[a['POSITION'][:,1],b['POSITION'][:,1]]-.507)<.09)
foot=select('L foot|L heel|L toes')
print('frame, left knee pivot xyz, knee cloth and foot floor gaps, mm')
prev=old[0].world('Death')[1]
for i in range(29,45):
    v=pose('Death',i)[0]
    print(i,np.round(1000*point('Death','B_L_Calf',i),2),np.round([1000*v[m,2].min() for m in (knee,foot)],3))
    assert v[knee|foot,2].min()>-.0001
    assert all(np.array_equal(frames('Death')[1][k][i],prev[k][i]) for k in ['Sword','B_Pelvis','B_R_Foot'])
assert 0<=v[knee,2].min()<.001 and 0<=v[foot,2].min()<.004
assert np.max(abs(v-pose('Dead',0)[0]))<1e-6
for col,i in enumerate((29,34,37,39,44)):
    for row,(az,el) in enumerate([(0,-87),(0,-5),(90,-8)]):
        pic=render(pose('Death',i),az,el,(0,.05,.22),1.18,339,440,aa=2)
        out.paste(pic,(col*440,row*368+27))
        draw(out,col*440+14,row*368+4,f'Death   {i:02}     /     '+['Overhead','Foot end','Left side'][row],16,gold)
save(out,'settle')
