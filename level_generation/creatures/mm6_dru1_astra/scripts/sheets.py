"""Clay inspection of the evaluated temporary armature, then the existing actors at game scale."""
from review import *
from scipy.spatial import cKDTree
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
sections=json.loads((w/'sections.json').read_text())
cape=np.isin(T,np.r_[np.ravel(sections['Cloak']),np.ravel(sections['rails'])]).all(1)

def study():
    mosaic([Image.open(w/f'full_{i}.png') for i in range(6,11)]+[
        view((-1,.3,.1),(0,0,1.486),.45,(560,560))],3,'busts')
    mosaic([view(a,(0,0,.852),1.85,(480,800),keep=~cape) for a in (30,145,180)],3,'under_cloak')
    mosaic([view(a,(0,-.035,.247),.55,(390,480),keep=~cape) for a in (0,65,112,175)],4,'boots')
    mosaic([view(a,(0,-.045,1.069),.218,(512,340)) for a in (0,48)],2,'belt')
    mosaic([view((.08,-.24,1),(0,.055,1.36),.51,(604,496),keep=cape),
            view((.08,-.24,1),(0,.055,1.36),.51,(604,496),keep=(T.min(1)>=sections['head'])&~np.isin(G,['Hair','Hood','Roll','Hood lining'])&~((T.min(1)>=hood_first)&(T.max(1)<=hood_last))),
            view((.32,-.56,1),(0,.06,1.42),.63,(604,496)),
            view((.5,.9,.87),(0,.10,.9),1.62,(604,496))],2,'cloak',
            ['Above  /  cloak','Shoulder seat  /  hood and hair lifted','Above  /  dressed','Rear  /  hem'])
    h=unit(np.array([.394,-.22,-.90]))
    n=unit(np.cross(h,[.33,.92,.06]))
    c=np.array([.346,.007,.947])+.075*h
    hands=[]
    for side in (1,-1):
        m=[side,1,1]
        keep=(V[T,0].mean(1)*side>.25)&~cape
        for direction in (n,-n,-np.cross(n,h)):
            hands.append(view(direction*m,c*m,.218,(344,456),keep=keep,up=-h*m))
    mosaic(hands,3,'hands',[s+'  /  '+a for s in ('Left','Right') for a in ('Back','Palm','Thumb')])

def posed(name):
    v=np.load(w/(name+'.npy'))
    # Carry the split normals with the local rotation of the incident edges.
    cov=np.zeros((len(V),3,3))
    for k in (1,2):
        i,j=T.ravel(),np.roll(T,k,axis=1).ravel()
        np.add.at(cov,i,unit(V[j]-V[i])[:,:,None]*unit(v[j]-v[i])[:,None,:])
    a,_,b=np.linalg.svd(cov)
    a[:,:,2]*=np.linalg.det(a@b)[:,None]
    return dict(v=v,n=np.einsum('tij,tijk->tik',N,(a@b)[T]))

def trials():
    for key,names,labels in [
        ('shoulders',['arms0','arms70','arms150'],['Hanging','Forward 70°','Overhead 150°']),
        ('hips',['lift','knee','kneel'],['Thigh 60°','Knee 90°','Kneel']),
        ('layers',['arms0','arms70','arms150','step','panel'],['Arms down','Arms 70°','Arms 150°','Step back 35°','Panel 45°'])]:
        images=[]
        for name in names:
            data=posed(name)
            z,span,keep=.93,2.0,None
            if key=='shoulders':z,span,keep=1.307,.63,~cape
            if key=='hips':z,span,keep=(.36 if name=='kneel' else .614),1.32,~cape
            if name=='panel':z,span=.842,.8
            for angle in [0,90,180 if name!='panel' else -45]:
                y=.035 if name=='kneel' else -.045
                if key=='layers' and name=='arms70' and angle==90:y=-.18
                if key=='hips' and angle==90:y={'lift':-.348,'knee':.163,'kneel':.186}[name]
                images.append(view(angle,(0,y,z),span,(412,430),keep=keep,**data))
        mosaic(images,3,key,[x for label in labels for x in (label,'','')])
    for turn,nod,prefix in [(60,35,'neck_'),(45,20,'look_')]:
        for sign,label in [(-1,'left'),(1,'right')]:
            images=[]
            labels=[]
            for yaw,pitch in [(turn*sign,0),(turn*sign,-nod),(turn*sign,nod),(0,nod*sign)]:
                data=posed(f'head{yaw}_{pitch}')
                for a in (0,90*sign,180,-90*sign):
                    images.append(view(a,(0,0,1.487),.665,(354,351),**data))
                    labels.append(f'{yaw:+}° yaw   {pitch:+}° pitch' if a==0 else '')
            mosaic(images,4,prefix+label,labels)

def peer(name):
    folder=P.parent/f'mm6_{name}_astra'
    g=Glb(folder/'export'/f'mm6_{name}_astra.glb')
    m=Model(g)
    world=m.world(m.sample('Standing',0))
    palette=world[m.joints]@m.inverse_binds
    vs,ns,ts,gs=[],[],[],[]
    if name in ('pfem','fmp'):
        reference=np.load(folder/'work/bound.npz')
        tree=cKDTree(reference['v'][reference['tri']].mean(1))
    for i,(v,f) in enumerate(m.skinned_positions(world)):
        part=m.primitives[i]
        normal=g.accessor(g.json['meshes'][0]['primitives'][i]['attributes']['NORMAL'])
        normal=np.einsum('vk,vkij,vj->vi',part['weights'],palette[part['joints']][:,:,:3,:3],normal)
        ns.append(unit(normal[:,[0,2,1]]*[1,-1,1])[f])
        ts.append(f+sum(map(len,vs)))
        vs.append(v[:,[0,2,1]]*[1,-1,1])
        if name in ('pfem','fmp'):
            rest=part['positions'][:,[0,2,1]]*[1,-1,1]
            dist,k=tree.query(rest[f].mean(1))
            gs.append(reference['tag'][k])
        else:gs.append(np.full(len(f),'Clay'))
    return dict(v=np.concatenate(vs),n=np.concatenate(ns),t=np.concatenate(ts),g=np.concatenate(gs))

def company():
    scales={'pfem':106.6034,'fmp':105.6564,'dru1':110.4,'gua':107.27,'pmn2':99.944016}
    actors={}
    tones=dict(zip(G,tone))
    neutral={'Face','Hand','Arm','Skin','Leg','Neck','Ear'}
    for name,scale in scales.items():
        data=dict(t=T,g=G,**posed('arms0')) if name=='dru1' else peer(name)
        g=data['g']
        data['grey']=np.array([.43 if t in neutral else tones.get(t,.35) for t in g])
        v=data['v']*(scale/110.4)
        v[:,2]-=v[:,2].min()
        data['v']=v
        print(name,round(v[:,2].max()*110.4,1),'units',len(g),'triangles')
        actors[name]=data
    mosaic([view(0,(0,0,.965),2.02,(332,638),**d) for d in actors.values()],5,'lineup',
           [f"{name}   {d['v'][:,2].max()*110.4:.1f} u" for name,d in actors.items()])
    pics=[]
    labels=[]
    for dist in [1.,1.5]:
        for angle in [-25,0,25]:
            for name in ['pfem','dru1','fmp']:
                d=actors[name]
                eye=d['v'][d['t'][d['g']=='Iris']].mean((0,1))
                assert np.isfinite(eye).all()
                pics.append(view(angle,(eye[0],eye[1]+.067,eye[2]),dist*.379,(366,326),dist=dist,**d))
                labels.append(f'{name}   {dist:.1f} m   {angle:+}°')
    mosaic(pics,3,'close',labels)

if __name__=='__main__':
    if len(sys.argv)==1:study()
    if len(sys.argv)==1 or 'trials' in sys.argv:trials()
    if len(sys.argv)==1 or 'company' in sys.argv:company()
