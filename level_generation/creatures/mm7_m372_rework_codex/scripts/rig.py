"""Fit the FHP hierarchy and dress chains to the uncooked MM7 skin, then graft the female MPFB hands."""
from common import *
sys.path.insert(0,str(C/'mm9_peasantf8_claude/scripts'))
from rig_bones import SKIRT_CHAINS
import copy
old=model(oldpath);don=model(donorpath);g=Glb(oldpath)
def worlds(m):return {n['name']:w.copy() for n,w in zip(m.glb.json['nodes'],m.world({}))}
M=worlds(old);D=worlds(don);dnames=[don.glb.json['nodes'][i]['name'] for i in don.joints]
parent={dnames[i]:dnames[p] if p>=0 else None for i,p in enumerate(don.parent[:len(dnames)])}
W={};mapold={'B_Pelvis':'FHP Pelvis','B_Spine':'FHP Spine1','B_Spine1':'FHP Spine2','B_Spine2':'FHP Spine3','B_Neck':'FHP Neck','B_Head':'FHP Head'}
for s in 'LR':
    for k in ('Clavicle','UpperArm','Forearm','Hand','Calf','Foot','Toe0','Thigh'):
        mapold[f'B_{s}_{k}']=f'FHP {s} {k}'
    for num,name in enumerate(names5):
        for j in range(3):
            suffix=(f'.00{j}' if s=='R' and num==0 else str(j)) if j else ''
            mapold[f'B_{s}_Finger{num}{suffix}']=f'FHP {s} {name}{j+1}'
    for k in ('UpperArm','Forearm'):mapold[f'B_{s}_{k}Twist']=f'FHP {s} {k}Twist'
    mapold[f'Socket_Palm_{s}']=f'Socket_Palm_{s}'
jpos={n:M[o][:3,3] for o,n in mapold.items()}
# Fit the knee and ankle to transverse sections of the actual stocking. The old left knee pivot
# was 11 cm in front of the frontmost stocking surface, sending the calf through the petticoat.
pr=old.primitives[0];op=pr['positions'];tri=pr['triangles'];labels=components(op,tri)
# Each shoe has its own connected shell. The knee section is above the last retained cuff vertex.
leglabels=np.unique(labels[op[:,1]<.014])
lt=tri[np.isin(labels[tri[:,0]],leglabels)]
edges=np.unique(np.sort(np.vstack([lt[:,[0,1]],lt[:,[1,2]],lt[:,[2,0]]]),axis=1),axis=0)
for side,sign in [('L',1),('R',-1)]:
    for part in ('Calf','Foot'):
        key='FHP '+side+' '+part
        y=min(jpos[key][1],.45)
        a,b=op[edges[:,0]],op[edges[:,1]]
        cross=((a[:,1]-y)*(b[:,1]-y)<0)&(a[:,0]*sign>0)
        ring=a[cross]+(b[cross]-a[cross])*((y-a[cross,1])/(b[cross,1]-a[cross,1]))[:,None]
        centre=(ring.min(0)+ring.max(0))/2;centre[1]=jpos[key][1];jpos[key]=centre
hand_data={}
for s in 'LR':
    h=np.load(P/'work/hand0.npz');co,hj,rot=hand_fit(h,s,M);hand_data[s]=hj
    for idx,f in enumerate(names5,1):
        for seg in (1,2,3):jpos[f'FHP {s} {f}{seg}']=hj[f'finger{idx}-{seg}']
    for i,f in enumerate(('Thumb1','Index1')):jpos[f'FHP {s} Finger{i}']=jpos[f'FHP {s} {f}']
torso=M['B_Pelvis'][:3,3];k=(M['B_Head'][1,3]-M['B_L_Toe0'][1,3])/(D['FHP Head'][1,3]-D['FHP L Toe0'][1,3])
for b in dnames:
    w=D[b].copy()
    if b=='Scene Root':pass
    elif b in jpos:w[:3,3]=jpos[b]
    elif b in ('XCOM_skirt',) or b.startswith(('xbk','xrt','xfr')):
        # Eight azimuthal chains span the larger MM7 bell from the belt to the petticoat.
        x,y,z=w[:3,3];u=(.178-y)/1.07
        w[:3,3]=[torso[0]+(x-.008)*(1.18+.16*u),1.01-u*.915,.032+(z-.013)*(1.03+.35*u)]
    else:w[:3,3]=W[parent[b]][:3,3]+(D[b][:3,3]-D[parent[b]][:3,3])*k
    for a,c in [('UpperArm','Forearm'),('Forearm','Hand'),('Calf','Foot'),('Foot','Toe0'),('Hand','Finger1')]:
        if b.endswith(' '+a):
            child=b.rsplit(' ',1)[0]+' '+c
            w[:3,:3]=swing(D[child][:3,3]-D[b][:3,3],jpos[child]-w[:3,3])@D[b][:3,:3]
    W[b]=w
for s in 'LR':
    pre=f'FHP {s} '
    for f in names5:
        for i in range(1,4):
            b=pre+f+str(i);pa=pre+('Hand' if i==1 else f+str(i-1));parent[b]=pa;w=np.eye(4)
            # Local X is the hinge across the MPFB finger, Z follows its measured segment.
            source_joint=f'finger{names5.index(f)+1}-{i}'
            next_joint=source_joint+'_tip' if i==3 else source_joint[:-1]+str(i+1)
            forward=hand_data[s][next_joint]-jpos[b]
            across=hand_data[s]['finger2-1']-hand_data[s]['finger5-1']
            axes=basis(forward,across);w[:3,:3]=axes[:,[1,2,0]];w[:3,3]=jpos[b];W[b]=w
    for part in ('Thigh','ForearmTwist','UpperArmTwist','Socket'):
        b=pre+part if part!='Socket' else 'Socket_Palm_'+s
        pa={'Thigh':'FHP Pelvis','ForearmTwist':pre+'Forearm','UpperArmTwist':pre+'UpperArm','Socket':pre+'Hand'}[part]
        parent[b]=pa;W[b]=W[pa].copy();W[b][:3,3]=jpos[b]
        if part=='Socket':W[b][:3,:3]=M[b][:3,:3]
for bn in sorted(M):
    if bn.startswith('Sleeve_'):
        source_node=next(i for i,n in enumerate(old.glb.json['nodes']) if n['name']==bn)
        pname=old.glb.json['nodes'][old.parent[source_node]]['name']
        parent[bn]=mapold.get(pname,pname);mapold[bn]=bn;W[bn]=M[bn].copy()
parent['Veil_End']='FHP Spine3';W['Veil_End']=W['FHP Spine3'].copy()
W['Veil_End'][:3,3]=[torso[0],1.29,-.10]
bones=list(W);index={b:i for i,b in enumerate(bones)}
def top(weights):
    j=np.argsort(weights,axis=1)[:,-4:][:,::-1];w=np.take_along_axis(weights,j,axis=1)
    assert w.sum(1).min()>.3
    return j,w/w.sum(1)[:,None]
def weight_body(d):
    pos=d['POSITION'];n=len(pos);weights=np.zeros((n,len(bones)));oldnames=[old.glb.json['nodes'][i]['name'] for i in old.joints]
    robe=np.zeros(n)
    for i,oldname in enumerate(oldnames):
        v=np.sum((d['JOINTS_0']==i)*d['WEIGHTS_0'],axis=1)
        if 'WEIGHTS_1' in d:v+=np.sum((d['JOINTS_1']==i)*d['WEIGHTS_1'],axis=1)
        if oldname.startswith('Robe_'):robe+=v
        else:weights[:,index[mapold[oldname]]]+=v
    x,y,z=pos.T;angle=np.arctan2(x-torso[0],z-.032)%(np.pi*2)
    angles=np.array([np.arctan2(W[c[-1]][0,3]-torso[0],W[c[-1]][2,3]-.032)%(2*np.pi) for c in SKIRT_CHAINS])
    order=np.argsort(angles)
    for ia,ib in zip(order,np.roll(order,-1)):
        gap=(angles[ib]-angles[ia])%(2*np.pi);u=(angle-angles[ia])%(2*np.pi)/gap;sel=u<1
        for ci,frac in [(ia,1-u),(ib,u)]:
            chain=SKIRT_CHAINS[ci];h=np.array([W[b][1,3] for b in chain]);ii=np.clip(np.searchsorted(-h,-y)-1,0,len(h)-2)
            v=np.clip((h[ii]-y)/(h[ii]-h[ii+1]),0,1)
            ids=np.array([index[b] for b in chain])
            for j,f in [(ii,1-v),(ii+1,v)]:weights[np.flatnonzero(sel),ids[j[sel]]]+=robe[sel]*frac[sel]*f[sel]
    # The joined gown's cuff is cloth. Its old weights include palm and finger influence beside
    # the hanging lining, twisting that fabric around the articulated wrist.
    lab=components(pos,d['idx']);gown=lab==lab[np.argmin(np.abs(pos[:,1]-.65)+np.abs(pos[:,0]))]
    for side in 'LR':
        pre='FHP '+side+' '
        wristids=[index[pre+'Hand']]+[index[pre+finger+str(seg)] for finger in names5 for seg in (1,2,3)]
        rows=np.flatnonzero(gown)
        weights[rows,index[pre+'Forearm']]+=weights[np.ix_(rows,wristids)].sum(1)
        weights[np.ix_(rows,wristids)]=0
    # All panels of a hanging cuff turn about the same wrist. Set an even proximal-to-distal
    # hinge across the original mixed forearm/twist/lining weights on each connected sleeve.
    for side,sign in [('L',1),('R',-1)]:
        pre='FHP '+side+' ';wrist=M['B_'+side+'_Hand'][:3,3]
        sleeveids=[index[n] for n in bones if n.startswith('Sleeve_'+side)]
        armids=[index[pre+n] for n in ('Forearm','ForearmTwist')]
        rows=np.flatnonzero(gown&(sign*x>.17)&(weights[:,sleeveids+armids].sum(1)>.05))
        coverage=weights[np.ix_(rows,sleeveids+armids)].sum(1)
        bend=smooth((wrist[1]+.045-y[rows])/.29)
        weights[np.ix_(rows,sleeveids+armids)]=0
        weights[rows,index[pre+'Forearm']]+=coverage*(1-bend)
        weights[rows,index['Sleeve_'+side+'1_0']]+=coverage*bend
    # The face, scalp and small mouth/eye parts turn together. Carry the hanging hair smoothly over the collar.
    body=d['idx'];lab=components(pos,body)
    for i in np.unique(lab):
        sel=lab==i;p=pos[sel]
        if p[:,1].min()>1.075 and p[:,1].max()>1.45:
            blend=smooth((p[:,1]-1.16)/.23);weights[sel]=0
            weights[sel,index['FHP Head']]=blend
            weights[sel,index['Veil_End'] if p[:,1].min()<1.25 else index['FHP Spine3']]=1-blend
    # A few sole vertices in the uncooked source belonged to the calf. Anchor the whole shoe to
    # the foot and blend its toe from the measured ball. The stocking takes over above the upper.
    for side,sign in [('L',1),('R',-1)]:
        pre='FHP '+side+' ';lv=weights[:,[index[pre+k] for k in ('Thigh','Calf','Foot','Toe0')]].sum(1)>.55
        shoeids=np.unique(lab[(pos[:,0]*sign>0)&(y<.014)])
        sel=np.isin(lab,shoeids);ankle=W[pre+'Foot'][1,3]
        calf=smooth((y[sel]-ankle-.01)/.075);toe=smooth((z[sel]-W[pre+'Toe0'][2,3]+.013)/.055)
        weights[sel]=0;weights[sel,index[pre+'Foot']]=(1-calf)*(1-toe)
        weights[sel,index[pre+'Toe0']]=(1-calf)*toe;weights[sel,index[pre+'Calf']]=calf
    face=(y>1.445)&(np.abs(x)<.18)
    blend=smooth((y[face]-1.445)/.025);weights[face]*=1-blend[:,None];weights[face,index['FHP Head']]+=blend
    return top(weights)
uvs=np.load(P/'work/hand_uv.npz')
for mi,mesh in enumerate(g.j['meshes']):
    d=g.prim(mi,0);prim=mesh['primitives'][0];j,w=weight_body(d);d['JOINTS_0']=j;d['WEIGHTS_0']=w
    from stockings import trim
    trim(d,bones)
    # The long source stocking spans the cut with large triangles. Re-evaluate the new rim's
    # ankle blend in place so every copy of a rim vertex and the cap use the same local shin frame.
    for side,sign in [('L',1),('R',-1)]:
        pre='FHP '+side+' ';legids=[index[pre+k] for k in ('Calf','Foot','Toe0','Thigh')]
        pos=d['POSITION'];sel=((np.isin(d['JOINTS_0'],legids)*d['WEIGHTS_0']).sum(1)>.55)&(sign*pos[:,0]>0)&(pos[:,1]<.301)
        calf=smooth((pos[sel,1]-W[pre+'Foot'][1,3]-.01)/.11);toe=smooth((pos[sel,2]-W[pre+'Toe0'][2,3]+.013)/.055)
        d['JOINTS_0'][sel]=[index[pre+'Foot'],index[pre+'Toe0'],index[pre+'Calf'],0]
        d['WEIGHTS_0'][sel]=np.c_[(1-calf)*(1-toe),(1-calf)*toe,calf,np.zeros(len(toe))]
    lod=mi%4
    if lod<2:
        mask=hands(d['POSITION'],d['idx']);d['idx']=d['idx'][~mask[d['idx'][:,0]]]
        h=np.load(P/f'work/hand{lod}.npz');t=h['tri']
        for s in 'LR':
            hu=uvs[f'lod{lod}{s}'];co,_,rot=hand_fit(h,s,M);norm=h['normal']@rot.T
            wrist=M['B_'+s+'_Hand'][:3,3];axis=unit(M['B_'+s+'_Forearm'][:3,3]-wrist)
            axial=(co-wrist)@axis;radial=co-wrist-axial[:,None]*axis
            blend=smooth(axial/.048)
            co+=blend[:,None]*((np.minimum(axial,.044)-axial)[:,None]*axis-.68*radial)
            hw=np.zeros((len(co),len(bones)));pre=f'FHP {s} '
            for name,col in zip(h['bones'],h['weights'].T):
                n=name.split('.')[0];b='Hand'
                if n.startswith('finger'):
                    f,seg=map(int,n[6:].split('-'));b=names5[f-1]+str(seg)
                if n.startswith('lowerarm'):b='Forearm'
                hw[:,index[pre+b]]+=col
            jj,ww=top(hw);idx=t.ravel()
            values={'POSITION':co[idx],'NORMAL':norm[idx],'TEXCOORD_0':hu.reshape(-1,2),'JOINTS_0':jj[idx],'WEIGHTS_0':ww[idx]}
            base=len(d['POSITION']);ft=np.arange(base,base+len(idx)).reshape(-1,3)
            d['idx']=np.vstack([d['idx'],ft if s=='L' else ft[:,::-1]])
            for attr,val in values.items():d[attr]=np.vstack([d[attr],val])
    else:
        mask=hands(d['POSITION'],d['idx']);h=np.load(P/'work/hand0.npz')
        for side,sign in [('L',1),('R',-1)]:
            pre='FHP '+side+' ';hand,_,_=hand_fit(h,side,M);verts=np.flatnonzero(mask&(d['POSITION'][:,0]*sign>0))
            tri=h['tri'];i,bary=projection(d['POSITION'][verts],hand,tri)
            source_w=np.einsum('tbc,tb->tc',h['weights'][tri[i]],bary)
            weights=np.zeros((len(verts),len(bones)))
            for name,col in zip(h['bones'],source_w.T):
                n=name.split('.')[0];b='Forearm' if n.startswith('lowerarm') else 'Hand'
                if n.startswith('finger'):
                    f,seg=map(int,n[6:].split('-'));b=names5[f-1]+str(seg)
                weights[:,index[pre+b]]+=col
            d['JOINTS_0'][verts],d['WEIGHTS_0'][verts]=top(weights)
    attrs=prim['attributes'];used,inv=np.unique(d['idx'],return_inverse=True)
    attrs.pop('JOINTS_1',None);attrs.pop('WEIGHTS_1',None)
    for key in list(attrs):
        a=g.j['accessors'][attrs[key]]
        attrs[key]=g.add(d[key][used],5123 if key=='JOINTS_0' else a['componentType'],a['type'],34962)
    prim['indices']=g.add(inv,5123,'SCALAR',34963)
# Shadow duplicates use the same positions and skin. Far colour LODs keep their dedicated baked paints.
for i in range(4):
    while len(g.bin)%4:g.bin.append(0)
    data=(P/f'work/hand_atlas{i}.png').read_bytes();off=len(g.bin);g.bin.extend(data)
    g.j['images'][i]['bufferView']=len(g.j['bufferViews']);g.j['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=len(data)))
nodes=[]
for b in bones:
    pa=parent[b];local=np.linalg.inv(W[pa])@W[b] if pa else W[b]
    nodes.append(dict(name=b,translation=local[:3,3].tolist(),rotation=Rotation.from_matrix(local[:3,:3]).as_quat().tolist()))
    if pa:nodes[index[pa]].setdefault('children',[]).append(index[b])
g.j['nodes']=nodes+[dict(name='M372',skin=0,mesh=0)];g.j['scenes']=[dict(nodes=[0,len(nodes)])]
g.j['skins']=[dict(name='PEASANTFEMALE',joints=list(range(len(bones))),inverseBindMatrices=g.add(np.linalg.inv(np.array(list(W.values()))).transpose(0,2,1),5126,'MAT4'))]
g.j['animations']=[];g.compact();g.save(P/'work/rig.glb')
print(len(bones),'joints; color levels',[len(g.prim(i,0)['idx']) for i in range(4)])
