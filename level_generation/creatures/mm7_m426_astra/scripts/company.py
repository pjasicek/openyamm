"""One scale for the group, one physical distance per row for the portrait study."""
from studies import *
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
from collections import Counter
def actor(name):
    world='mm7' if name=='m426' else 'mm6'
    path=P.parents[2]/'assets_source/worlds'/world/'models'/f'{world}_{name}.glb'
    g=Glb(path)
    m=Model(g)
    pose=m.world(m.sample('Standing',0))
    palette=pose[m.joints]@m.inverse_binds
    vs=[];ts=[];ns=[]
    count=Counter()
    for p,(v,t) in zip(m.primitives,m.skinned_positions(pose)):
        node=p['node']
        src=g.json['meshes'][g.json['nodes'][node]['mesh']]['primitives'][count[node]]
        count[node]+=1
        n=g.accessor(src['attributes']['NORMAL'])
        assert n.shape==v.shape
        if p['skinned']:
            n=np.einsum('vk,vkij,vj->vi',p['weights'],palette[p['joints']][:,:,:3,:3],n)
        else:n=n@pose[node,:3,:3].T
        ns.append(unit(n[:,[0,2,1]]*[1,-1,1])[t])
        ts.append(t+sum(map(len,vs)))
        vs.append(v[:,[0,2,1]]*[1000,-1000,1000])
    return np.vstack(vs),np.vstack(ts),np.vstack(ns)
scales={'pfem':106.6034,'fmp':105.656395,'gua':107.27,'pmn2':99.944016,'figc':126.027899,'m426':109,'Astra':109}
actors={s:actor(s) for s in list(scales)[:-1]}
q=trial('carry')
pole=np.array(cases['carry']['wand'])
R=np.array(cases['carry']['staff_axes'])
n=normals(q,T)
skull=T.max(1)<sections['head']
n[skull]=N[skull]
actors['Astra']=(np.vstack((q,pole)),np.vstack((T,staff['tri']+len(V))),np.vstack((n,staff['normals']@R.T)))
group=[];labels=[]
for k,(v,t,n) in actors.items():
    p=v*scales[k]/1000
    if k=='figc':p[:,2]-=1.512415
    print(k,len(t),v.min(0).round(),v.max(0).round(),flush=True)
    group.append(draw(p,t,n,np.full(len(t),.4),camera(0),[0,0,114],322,640,2.52)[0])
    labels.append(f'{k}   /   ×{scales[k]:.2f}')
sheet('lineup',group,7,labels)
pairs=[];labels=[]
for d in [1000,1500]:
    for angle in [0,-32]:
        for k in ['pfem','fmp','Astra']:
            v,t,n=actors[k] if k!='Astra' else (V,T,N)
            top=v[v[:,2]>v[:,2].max()-200]
            center=[np.median(top[:,0]),np.median(top[:,1]),v[:,2].max()-135]
            pairs.append(draw(v,t,n,np.full(len(t),.415),camera(angle),center,410,460,1.32,d)[0])
            labels.append(f'{k}     {d/1000:.1f} m     {angle}°')
sheet('close',pairs,3,labels)
frames=[];labels=[]
for i,a in enumerate((0,-45,-90,-135,180)):
    im=Image.open(P.parent/f'mm7_m426/native/m426sa{i}.png').convert('RGBA')
    im=im.crop(im.getchannel('A').getbbox())
    im=im.resize((round(420*im.width/im.height),420),Image.Resampling.NEAREST)
    canvas=Image.new('RGB',(316,462),(54,59,65))
    canvas.paste(im,((316-im.width)//2,21),im.getchannel('A'))
    frames.extend((canvas,shot('carry',a,[0,0,885],1947,316,462)))
    labels.extend((f'm426sa{i}',f'{a}°   /   carry'))
sheet('standing',frames,4,labels)
