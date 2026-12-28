"""Audit the seven reductions with the same skinning, contacts and gait tools as LOD0."""
from posed import *
import posed, check as ck
from glblib import Glb
from scipy.spatial import cKDTree
import subprocess

def tips(v):
    mask=(v[:,1]>1.50)&(v[:,1]<1.68)
    return [int(np.argmax(np.where(mask,s*v[:,0],0))) for s in (-1,1)]

def audit(level,log,details):
    stem=('shadow' if level>=4 else 'lod')+str(level%4)
    mesh=g.j['meshes'][level]
    pr,=mesh['primitives']
    a=pr['attributes']
    v,j,w=[g.acc(a[k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0')]
    f=g.acc(pr['indices']).reshape(-1,3).astype(int)
    q=np.load(W/f'lod/{stem}.npz')
    assert np.allclose(v[f],q['v'][q['f']])
    posed.M=csr_matrix((w.ravel(),(np.arange(len(v)).repeat(4),j.ravel())),shape=(len(v),len(names)))
    posed.H=np.c_[v,np.ones(len(v))]
    # Name the vertices of the unbroken skin from their nearest point on the matching base.
    tags=np.empty(len(v),'<U10')
    tags[f.ravel()]=q['ids'].repeat(3)
    ix=tree.query(v)[1]
    ck.part=A(ck.shape.labels)[ix].astype('<U12')
    for key,label in [('Hair','Mane'),('Bib','Bib'),('Teeth','Teeth')]:
        ck.part[tags==key]=label
    sel=ck.select
    head=sel('Skull','Ear','Teeth')|(v[:,1]>1.45)&(tags=='Skin')
    hair=sel('Mane')
    chest=sel('Chest','Suit','Bib')
    arms=sel('LArm','RArm')|(tags=='Cuff')
    hands=sel('RPalm','RDigits','LPalm','LDigits')|(tags=='Claws')
    legs=sel('RLeg','LLeg','RFoot','LFoot','RToes','LToes','LHeel','RHeel')|(tags=='Toes')
    pairs={'mane':(hair,arms|sel('Bib','Ear','Suit')|(sel('Chest')&(v[:,1]<1.42))),
           'look':(head,arms|hands|sel('Bib','Suit'))}
    for side,s in SIDES:
        own=s*v[:,0]>0
        shoulder=ck.shape.joints['B_'+side+'_UpperArm']
        axis=unit(ck.shape.joints['B_'+side+'_Forearm']-shoulder)
        pairs[side+'hand']=hands&own,legs|chest|head|hair|((arms|hands)&~own)|sel(side+'Arm')
        pairs[side+'arm']=arms&own&(((v*1000-shoulder)@axis)>90),chest|head|hair|legs
        if 'Claws' in tags:pairs[side+'claws']=(tags=='Claws')&own,arms&own
    ck.prepared.clear()
    for pair in pairs.values():
        for mask in pair:
            faces=f[mask[f].all(1)]
            assert len(faces)>0,(stem,len(faces),ck.part[mask])
            ck.prepared[id(mask)]=(faces,fast.edges(faces),np.flatnonzero(mask))
    tip=tips(v)
    print(stem,len(f),'tris, spread',round(np.ptp(v[tip,0])*1000,3),'mm',flush=True)
    for clip,(ticks,motion) in actions.items():
        floor=[]
        errors=[]
        hits=0
        for k in range(len(ticks)):
            for y,p in ck.options(35,15) if clip not in ('Dead','Death') else [(0,0)]:
                x=skin(motion,k,y,p)
                if not y:floor.append(1000*x[:,1].min())
                errors.append(np.linalg.norm(x[tip]-ref[clip,k,y,p],axis=1).max()*1000)
                for key,(a,b) in pairs.items():
                    if y and key not in ('look','mane'):continue
                    c=ck.collision(x,a,b)
                    if c:
                        print(stem,clip,k,y,p,key,round(c[0],3),*c[1:],file=details)
                        hits+=1
        print(stem,clip,len(floor),len(errors),hits,*np.round([min(floor),max(floor),max(errors)],4),file=log,flush=True)
        if hits:print(clip,hits,'intersections')
    assert np.allclose(v[tip],V[tips(V)])

def gait(i):
    # The shared checks read mesh zero. Swap only the active mesh in a disposable copy.
    file=Glb(MODEL)
    m=file.d['meshes'][i]
    m['name']='Ghoul'
    file.d['meshes']=[m]
    tmp=W/'tmp'/f'gate{i}'
    tmp.mkdir(exist_ok=True)
    path=tmp/MODEL.name
    file.write(path)
    tool=C/'claude_shared'
    with (OUT/f'gait_mesh{i}.txt').open('w') as stream:
        for args in [[tool/'gait_gate.py',path],[tool/'postprocess/gait_gate.py','--candidate',path,'--world','mm7','--model',path.name,
                 '--set','stride_length=1.55','--set','run_stride_length=2.21','--set','sprint_stride_length=3.919']]:
            result=subprocess.run([sys.executable,*args],stdout=stream,stderr=subprocess.STDOUT)
            print('exit',result.returncode,file=stream,flush=True)
            print('mesh',i,args[0].parent.name,'gait',result.returncode,flush=True)
    path.unlink()

if __name__=='__main__':
    if len(sys.argv)>1:
        gait(int(sys.argv[1]))
        sys.exit()
    tree=cKDTree(ck.shape.verts[:len(ck.shape.v)+len(ck.shape.split)]*.001)
    actions={c:g.world(c) for c in roles}
    ref={}
    base=tips(V)
    posed.M=posed.M[base]
    posed.H=posed.H[base]
    for c,(times,motion) in actions.items():
        for k in range(len(times)):
            for y,p in ck.options(35,15) if c not in ('Dead','Death') else [(0,0)]:
                ref[c,k,y,p]=skin(motion,k,y,p)
    with (OUT/'far_check.tsv').open('w') as log,(OUT/'far_contacts.tsv').open('w') as details:
        print('mesh clip keys poses crossings floor_min_mm floor_max_mm tip_max_mm',file=log)
        print('mesh clip frame yaw pitch pair depth_mm part obstacle',file=details)
        for i in range(1,8):audit(i,log,details)
    assert len(ref)==1854
