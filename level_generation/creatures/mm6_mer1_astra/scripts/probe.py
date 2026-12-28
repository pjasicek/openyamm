from play import *
from near import Tree
import sys
la=np.r_[lab,np.repeat('Club',len(B))]
arm={b:np.array([k.startswith(b) and 'Boot' not in k for k in lab]) for b in ('L_','R_')}
# Start at the sleeve's 40% section, below the sewn-in shoulder.
distal=np.ones(len(lab),bool)
for b in arm:distal[np.where(lab==b+'Sleeve')[0][:5*14]]=False
sleeve=np.char.endswith(lab,'Sleeve')
hands=(arm['R_']|arm['L_'])&~sleeve
fore=hands|(sleeve&(v[:,2]<1120))
head=np.isin(lab,['Face','Cap','Crop','LEar','REar','Mouth'])
boot=np.char.endswith(lab,'Boot')
def faces(mask):return F[mask[F].all(1)]
def gap(w,t,mask):
    p=w[:len(v)][mask]
    points=p*.001
    distances=t.signed(points)
    # A vertex on the far side of the folded skin of an ear can have a negative
    # projection onto that vertex normal. Resolve negative samples by ray parity.
    ids=np.flatnonzero(distances<0)
    if len(ids):distances[ids[~t.inside(points[ids])]]*=-1
    return np.min(distances)*1000
def dist(w,mask):return Tree(w*.001,faces(mask))
def metrics(m,w):
    body=dist(w,lab=='Doublet')
    joined=dist(w,(lab=='Doublet')|sleeve)
    headmesh=dist(w,head)
    k=w[len(v):]
    club=Tree(k*.001,D)
    out={}
    for b in arm:
        out[b+'arm']=gap(w,body,arm[b]&distal)
        out[b+'fore']=gap(w,body,arm[b]&fore)
        out[b+'palm']=gap(w,body,arm[b]&hands)
        out[b+'head']=gap(w,headmesh,arm[b]&fore)
        out[b+'shaft']=gap(w,club,arm[b]&hands)
        out[b+'cuff']=gap(w,club,arm[b]&sleeve)
        out[b+'floor']=w[:len(v)][arm[b]&hands,2].min()
        sh,el=[joint(m,b+k) for k in ['UpperArm','Forearm']]
        out[b+'drop']=sh[2]-el[2]
        out[b+'out']=(el-sh)@m[ids.index('B_Spine2'),:3,0]*(1 if b=='L_' else -1)
    out['keeper']=gap(w,dist(w,lab=='Belt'),arm['R_']&distal)
    out['belt']=gap(w,dist(w,np.isin(lab,['Belt','Tail','Buckle'])),hands)
    # Resolve the sign against the closed garment. The isolated trunk has open armholes.
    trunk=body.near(k*.001)[0]
    inside=joined.inside(k*.001)
    out['trunk']=np.where(inside,-trunk,trunk).min()*1000
    out['skirt']=dist(w,lab=='Robe').signed(k*.001).min()*1000
    out['legs']=gap(w,club,boot)
    out['head']=gap(w,club,head)
    out['purse']=gap(w,club,np.isin(lab,['Purse','Latch','Flap','Tab1','Tab-1']))
    out['club']=k[:,2].min()
    out['feet']=w[:len(v)][boot,2].min()
    out['floor']=w[:len(v)][~boot,2].min()
    return out
def spins(M,k):
    rs=M[:,ids.index(name(k)),:3,:3]
    return np.rad2deg(Rot.from_matrix(rs[1:]@rs[:-1].transpose(0,2,1)).magnitude())
if __name__=='__main__':
    for role in sys.argv[1:] or roles:
        M=matrices(role)
        rows=[metrics(m,scene(m)) for m in M]
        cols=list(rows[0])
        arr=np.array([list(r.values()) for r in rows])
        np.savetxt(A/(role+'.tsv'),np.c_[np.arange(len(arr)),arr],header='frame\t'+'\t'.join(cols),fmt='%.3f',delimiter='\t')
        print(role,*[f'{k} {min(x):.1f}@{x.argmin()}' for k,x in zip(cols,arr.T) if min(x)<10 or k.endswith(('arm','fore'))])
        for k in ['Pelvis','Spine2','R_UpperArm','R_Forearm','R_ForearmTwist','R_Hand','L_Hand','Club']:
            x=spins(M,k)
            if x.max()>22 or role=='Attack':print(k,round(max(x),1),x.argmax()+1,end=' | ')
        print()
        if role=='Death':
            w=scene(M[-1])
            print('corpse',[(l,round(w[la==l,2].min())) for l in np.unique(la) if w[la==l,2].min()<130])
        if role=='Attack':
            w=scene(M[23])
            club=Tree(w[len(v):]*.001,D)
            owner=np.array(names)[J[np.arange(len(v)),np.argmax(W,1)]]
            labels=['Hand','Thumb','Finger0','Finger1','Finger2','Finger3']
            masks={l:np.char.startswith(owner,"R_"+l) for l in labels}
            for i in range(5,56):
                w=scene(M[i])
                club=Tree(w[len(v):]*.001,D)
                print('grip',i,*[f'{l} {gap(w,club,masks[l]):.3f}' for l in labels])
