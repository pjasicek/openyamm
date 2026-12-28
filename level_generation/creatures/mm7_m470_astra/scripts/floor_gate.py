"""Lowest point per body part over the floor, not of the whole figure (third review, R2-10). floor_gate.py [glb]  -> prints Death from f16 on and Dead, writes review/claude/$STOP/floor.tsv
Parts by the strongest bone of a point. Gate for Dead and the last frame of Death: head or hair, upper back, pelvis and both heels 0 to 6 mm, hands 0 to 8 mm, nothing below -0.5 mm."""
import sys
if len(sys.argv)>1: import os; os.environ['MODEL']=sys.argv[1]
sys.argv=sys.argv[:1]
from common import *
g=G('',MODEL); PARTS=dict(head=('B_Head','EarRest'),hair=('Hair','HairPress'),back=('B_Spine2','B_Spine1','B_L_Clavicle','B_R_Clavicle'),loin=('B_Spine',),pelvis=('B_Pelvis',),heel_R=('B_R_Foot','B_R_Toe0'),heel_L=('B_L_Foot','B_L_Toe0'),
    thigh_R=('B_R_Thigh',),thigh_L=('B_L_Thigh',),calf_R=('B_R_Calf',),calf_L=('B_L_Calf',),arm_R=('B_R_UpperArm','B_R_Forearm'),arm_L=('B_L_UpperArm','B_L_Forearm'),hand_R=('B_R_Hand','B_R_Finger'),hand_L=('B_L_Hand','B_L_Finger'))
def load(g):
    """points, joints, weights of the near mesh"""
    sk=g.j['skins'][0]; jn=[g.n[k]['name'] for k in sk['joints']]; ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); node=next(n for n in g.n if n.get('mesh')==0); v=[];j=[];w=[]
    for p in g.j['meshes'][node['mesh']]['primitives']: a=p['attributes']; v.append(g.acc(a['POSITION'])); j.append(g.acc(a['JOINTS_0'])); w.append(g.acc(a['WEIGHTS_0']))
    return jn,ib,np.vstack(v).astype(float),np.vstack(j).astype(int),np.vstack(w).astype(float)
def heights(g,clip,data=None):
    jn,ib,v,j,w=data or load(g); a=next(a for a in g.j['animations'] if a['name']==clip); T=np.unique(np.concatenate([g.acc(s['input']).ravel() for s in a['samplers']])); world=g.world(clip)[1]; M=np.stack([world[n] for n in jn],1)@ib; y=np.zeros((len(M),len(v)))
    for k in range(4): m=M[:,j[:,k],1]; y+=w[:,k]*((m[...,:3]*v).sum(2)+m[...,3])
    top=A(jn)[j[np.arange(len(j)),w.argmax(1)]]; return {n:y[:,np.any([(top==b) if b.startswith('B_') and 'Finger' not in b else np.char.startswith(top,b) for b in q],axis=0)].min(1)*1000 for n,q in PARTS.items()}
if __name__=='__main__':
    data=load(g); lines=['Clip\tframe\t'+'\t'.join(PARTS)]; bad=[]
    for c in ('Death','Dead'):
        h=heights(g,c,data)
        for i in range(16 if c=='Death' else 0,len(h['head'])): lines.append(f'{c}\t{i}\t'+'\t'.join(f'{h[n][i]:.1f}' for n in PARTS))
        bad+=[f'{c} {i} below the floor {min(h[n][i] for n in PARTS):.1f}' for i in range(len(h['head'])) if min(h[n][i] for n in PARTS)<-.5]
        for i in ([-1] if c=='Death' else range(len(h['head']))):
            low=min(h[n][i] for n in PARTS)
            if low<-.5: bad.append(f'{c} {i} below the floor {low:.1f}')
            if min(h['head'][i],h['hair'][i])>6: bad.append(f'{c} {i} head')
            bad+=[f'{c} {i} {n} {h[n][i]:.1f}' for n in ('back','pelvis','heel_R','heel_L') if h[n][i]>6]+[f'{c} {i} {n} {h[n][i]:.1f}' for n in ('hand_R','hand_L') if h[n][i]>8]
    OUT.mkdir(parents=True,exist_ok=True); (OUT/'floor.tsv').write_text('\n'.join(lines)+'\n'); print('\n'.join(l for l in lines if l.split('\t')[0]!='Dead' or l.split('\t')[1] in ('frame','0','30')).expandtabs(9)); print('FLOOR GATE','FAILED '+'; '.join(bad[:8]) if bad else 'PASSED')
