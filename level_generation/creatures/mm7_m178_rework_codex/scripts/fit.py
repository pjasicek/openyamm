"""Fit the Lesser Demon's axes to the installed body, with independent native claw chains.
Donor joint excursions layer on the existing ground, strike and fall choreography.
"""
from common import *
from claw_shape import digit_regions
from study import graph, dijkstra, connected_components
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from merge_head_material import compact,append_accessor

g=Glb(ROOT/'work/near.glb')
m=Model(g); dm=Model(Glb(DONOR))
doc=g.json;nodes=doc['nodes'];skin=doc['skins'][0]
ni={n['name']:i for i,n in enumerate(nodes)};di={n['name']:i for i,n in enumerate(dm.glb.json['nodes'])}
rest=m.world({}); dr=dm.world({}); world=list(rest.copy())
mapping={}; gains={}; fingers={}; bone_paths={}
def smooth(x):
    v=np.clip(x,0,1);return v*v*(3-2*v)
def native_finger(side,k,b):
    if side=='R' and k==0 and b:return f'B_R_Finger0.00{b}'
    return f'B_{side}_Finger{k}'+(str(b) if b else '')
def orient(name,donor,srcseg=None,dstseg=None,keep=False):
    i=ni[name];j=di[donor];mapping[name]=donor
    r=R.from_matrix(dr[j,:3,:3])
    if srcseg is not None:
        u,v=unit(srcseg),unit(dstseg);cross=np.cross(u,v)
        if np.linalg.norm(cross)>1e-8:
            r=R.from_rotvec(unit(cross)*np.arccos(np.clip(u@v,-1,1)))*r
    if not keep:world[i][:3,:3]=r.as_matrix()
def pos(w,k,i):return w[k[i],:3,3]
for old,donor,nxt,dn,keep in [
    ('B_Pelvis','Bip01 Pelvis','B_Spine','Bip01 Spine',True),('B_Spine','Bip01 Spine','B_Spine1','Bip01 Spine1',True),
    ('B_Spine1','Bip01 Spine1','B_Spine2','Bip01 Spine2',False),('B_Spine2','Bip01 Spine2','B_Neck','Bip01 Neck',False),
    ('B_Neck','Xneckpiv','B_Head','Xheadpiv',True),('B_Head','Xheadpiv','B_Neck','Xneckpiv',True)]:
    orient(old,donor,pos(dr,di,dn)-pos(dr,di,donor),pos(rest,ni,nxt)-pos(rest,ni,old),keep)
for side in 'LR':
    for seq in [('Thigh','Calf','Foot','Toe0'),('Clavicle','UpperArm','Forearm','Hand')]:
        for k,b in enumerate(seq):
            n='B_'+side+'_'+b;d='Bip01 '+side+' '+('Toe01' if b=='Toe0' else b)
            j=seq[min(k+1,len(seq)-1)]
            orient(n,d,pos(dr,di,'Bip01 '+side+' '+('Toe01' if j=='Toe0' else j))-pos(dr,di,d),
                   pos(rest,ni,'B_'+side+'_'+j)-pos(rest,ni,n),b in ('Hand','Foot','Toe0'))
tail=['Xtailbase','Xtailpiv','XtailA','XtailB','XtailC','XtailD','XtailD','XtailE']
for i,d in enumerate(tail):orient(f'B_Tail{i}',d,keep=i==0)
pr=Model(Glb(BODY)).primitives[0];xyz,inv,gr=graph(pr)
for side in 'LR':
    hand=ni[f'B_{side}_Hand']; js=np.array(m.joints)[pr['joints'][np.arange(len(inv)),pr['weights'].argmax(1)]]
    ids=np.unique(inv[js==hand]); wrist=rest[hand,:3,3]; gd=dijkstra(gr,indices=np.linalg.norm(xyz-wrist,axis=1).argmin())
    take=ids[gd[ids]>(.375 if side=='R' else .335)]
    nlab,lab=connected_components(gr[take][:,take]); groups=sorted([take[lab==k] for k in range(nlab) if sum(lab==k)>6],key=lambda q:-xyz[q,2].mean())
    assert len(groups)==4
    _,_,_,branches,tipids=digit_regions(pr,side,js==hand)
    # Native thumb (inner short spur), index, middle and outer hooked digit.
    groups=[branches[0],groups[1],groups[2],groups[3]]
    assert all(v is not None for v in groups)
    # Geodesics on each branch keep the curled distal pads on the correct digit, including the closest pair.
    labels=[];coords=[];params=[]
    for k,region in enumerate(groups):
        top=region[gd[region]<gd[region].min()+.065]
        distal=xyz[region[gd[region].argmax()]]
        start=xyz[top].mean(0);knuckle=start+.24*(wrist-start)
        last=gd[region].max();first=gd[top].mean()
        pct=(gd[region]-first)/(last-first)
        poly=[knuckle]
        for u in [.30,.66]:
            window=np.argsort(abs(pct-u))[:max(5,len(region)//8)]
            poly.append(xyz[region[window]].mean(0))
        poly=np.array([*poly,distal]);bone_paths[f'{side}{k}']=poly
        chain=[]
        for b in range(3):
            n=native_finger(side,k,b);d=f'Bip01 {side} Finger{k}'+(str(b) if b else '')
            j=di[d]; child=dm.glb.json['nodes'][j].get('children',[])
            dd=dr[child[0],:3,3]-dr[j,:3,3] if child else dr[j,:3,3]-dr[dm.parent[j],:3,3]
            orient(n,d,dd,poly[b+1]-poly[b]);world[ni[n]][:3,3]=poly[b];chain.append(m.joints.index(ni[n]))
        weights=np.zeros((len(region),4))
        for i,u in enumerate(pct):
            f=np.interp(u,[-.3,0,.30,.66,1],[0,.65,1.55,2.50,3])
            a=int(f);weights[i,a]=1-(f-a)
            if a<3:weights[i,a+1]=f-a
        labels.append(region);coords.extend(xyz[region]);params.extend(zip([chain]*len(region),weights))
    # Transfer the labelled topology, including intact unlabelled palm/web samples, to each reduced mesh.
    values={int(v):(chain,weights) for v,(chain,weights) in zip(np.concatenate(labels),params)}
    fingers[side]=(cKDTree(xyz[ids]),[values.get(int(v)) for v in ids])
jaw=len(nodes);ni['Jaw']=jaw;nodes.append(dict(name='Jaw'));nodes[ni['B_Head']].setdefault('children',[]).append(jaw)
jaw_world=np.eye(4);jaw_world[:3,:3]=R.from_matrix(dr[di['Xjawpiv'],:3,:3]).as_matrix();jaw_world[:3,3]=[0,1.393,.151]
world.append(jaw_world);skin['joints'].append(jaw);mapping['Jaw']='Xjawpiv'
def quat(mat):return R.from_matrix(mat[:3,:3])
for i in skin['joints']:
    parent=m.parent[i] if i<jaw else ni['B_Head'];local=np.linalg.inv(world[parent])@world[i]
    nodes[i].update(translation=local[:3,3].tolist(),rotation=quat(local).as_quat().tolist())
bind=[np.linalg.inv(world[i])@(rest[i]@m.inverse_binds[j] if j<len(m.inverse_binds) else np.eye(4)) for j,i in enumerate(skin['joints'])]
skin['inverseBindMatrices']=g.append_accessor(np.stack(bind).transpose(0,2,1).reshape(-1,16),'MAT4')
for mesh in doc['meshes']:
    pr2=mesh['primitives'][0];at=pr2['attributes'];vs=g.accessor(at['POSITION']);js=g.accessor(at['JOINTS_0']).astype(int);ws=g.accessor(at['WEIGHTS_0'])
    for side,(tree,values) in fingers.items():
        hand=m.joints.index(ni[f'B_{side}_Hand']);ii=np.flatnonzero((js[:,0]==hand)&(ws[:,0]>.98))
        nearest=tree.query(vs[ii])[1]
        for i,j in zip(ii,nearest):
            if values[j] is not None:
                chain,w=values[j];js[i]=[hand,*chain];ws[i]=w
    # Every detached lower tooth takes one rigid hinge weight. Upper teeth and eyes keep the head.
    pp={'positions':vs,'triangles':g.accessor(pr2['indices']).astype(int).reshape(-1,3)}
    xx,iv,gg=graph(pp);nc,lab=connected_components(gg);lbl=lab[iv]
    chin=smooth((vs[:,2]-.155)/.037)*smooth((1.389-.11*(vs[:,2]-.18)-vs[:,1])/.012)
    for k in range(nc):
        v=vs[lbl==k]
        if len(v)<len(vs)*.12 and v[:,2].mean()>.15:chin[lbl==k]=float(v[:,1].mean()<1.383)
    head=m.joints.index(ni['B_Head']);ii=np.flatnonzero((js[:,0]==head)&(ws[:,0]>.999)&(chin>0))
    js[ii,1]=len(skin['joints'])-1;ws[ii,1]=chin[ii];ws[ii,0]=1-chin[ii]
    at['JOINTS_0']=append_accessor(doc,g.bin,js.astype('u1'),dict(type='VEC4',componentType=5121),34962)
    at['WEIGHTS_0']=g.append_accessor(ws/ws.sum(1)[:,None],'VEC4')
# Re-express installed TRS in the fitted axes. The named palm, the two look nodes and root keep their bases.
orig=Model(Glb(BODY))
roles=dict(Standing='stand',Walk2='walk',Walking='walk',Running='run',Jog='run',Hit='wince1',Fidget='fidget1',Attack='Hattack1',Death='die1',Dead='die1')
for a in doc['animations']:
    role=a['name'];duration=max(orig.clip_times(role));don=roles[role]; dmax=max(dm.clip_times(don))
    st=np.unique(np.r_[orig.clip_times(role),np.linspace(0,duration,max(3,int(duration*32)+1))])
    if role=='Attack':
        out_t=st+.0383*smooth((st-.38)/.32)*(1-smooth((st-.985)/.42))
        du=PchipInterpolator([0,.54,.886,1.27,duration],[0,.10,.342,.82,1])(out_t)
    else:out_t=st;du=st/duration
    if role=='Dead':du=np.ones_like(st)
    native=[orig.sample(role,t) for t in st]
    donor=[dm.sample(don,float(u*dmax)) for u in du]
    time=g.append_accessor(out_t,'SCALAR')
    newch=[];sam=[]
    def track(i,path,v):
        if path=='rotation':
            v[1:]*=np.cumprod(np.where((v[1:]*v[:-1]).sum(1)<0,-1.,1.))[:,None]
        if np.allclose(v,v[0],atol=2e-6) and np.allclose(v[0],nodes[i].get(path,[0,0,0,1] if path=='rotation' else [1,1,1] if path=='scale' else [0]*3),atol=2e-6):return
        newch.append(dict(target=dict(node=i,path=path),sampler=len(sam)))
        sam.append(dict(input=time,output=g.append_accessor(v,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    for i in skin['joints']:
        name=nodes[i]['name']; parent=ni['B_Head'] if i==jaw else orig.parent[i]
        special='Finger' in name or i==jaw
        rot=R.from_quat(np.tile(nodes[i]['rotation'],(len(st),1)))
        if not special:
            before=np.linalg.inv(world[parent])@rest[parent];after=np.linalg.inv(rest[i])@world[i]
            raw=[p.get(i,orig.rest[i]) for p in native]
            rot=quat(before)*R.from_quat([v[1] for v in raw])*quat(after)
            trans=np.array([v[0] for v in raw])@before[:3,:3].T+before[:3,3]
            track(i,'translation',trans);track(i,'scale',np.array([v[2] for v in raw]))
        if role=='Attack' and name in ('B_Spine1','B_Spine2'):
            # Remove the last few degrees of chest fold while the legs and root drive the downward blow.
            qr=R.from_quat(nodes[i]['rotation']);rot=qr*R.from_rotvec((qr.inv()*rot).as_rotvec()*(1-.18*np.sin(np.pi*du)**2)[:,None])
        if name in mapping:
            j=di[mapping[name]]; dq=R.from_quat([p.get(j,dm.rest[j])[1] for p in donor])
            first=R.from_quat(dm.sample(don,0).get(j,dm.rest[j])[1]);v=(first.inv()*dq).as_rotvec()
            gain=.36 if 'Finger' in name else .19 if i==jaw else .14 if 'Tail' in name else .09 if 'Clavicle' in name or 'UpperArm' in name else .04 if 'Forearm' in name else 0
            if 'Tail' in name and role in ('Death','Dead'):gain=.025
            if 'Tail' in name and name.endswith('0'):gain*=.18
            if role in ('Walk2','Walking','Jog','Running','Standing','Fidget','Attack','Hit'):v-=du[:,None]*v[-1]
            if role=='Dead':gain=0
            if role=='Death':v*=smooth((1-du)/.32)[:,None]
            rot=rot*R.from_rotvec(v*gain)
        track(i,'rotation',rot.as_quat())
    a['samplers']=sam;a['channels']=newch
doc['asset'].setdefault('extras',{})['a11_donor']='STAGE1DEMON'
g.json,g.bin=compact(doc,g.bin);destination=Path(sys.argv[1]) if len(sys.argv)>1 else EXPORT
g.write(destination)
save(ROOT/'review/fit.json',dict(source=sha(BODY),donor=sha(DONOR),candidate=sha(destination),mapped=mapping,claw_centerlines=bone_paths,roles=roles))
