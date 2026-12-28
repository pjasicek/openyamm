"""Compute shaft contact in right wrist coordinates before writing the clips."""
from motion import *
from near import Tree
import rast
right=(lab=='R_Palm')
local=V-pos['R_Hand']
for close in [0,1]:
    jt={k:(pos[k]-pos['R_Hand'],I) for k in ['R_Hand','R_ForearmTwist','R_ForearmMid','R_ForearmRoll']}
    fingers(jt,'R_',close,0)
    matrix=np.zeros((len(names),4,4))
    for k,(p,m) in jt.items():
        matrix[names.index(k),:3]=np.column_stack([m,p-m @ pos[k]])
    w=skin(matrix)
    club=B@X(90).T+[37.87,0,-65.72]      # as in blow.py: the longer fingers hold it 10 mm further out
    f=F[right[F].all(1)]
    if close:
        d=Tree(club*.001,D).signed(w*.001)*1000
        for key in ['Hand','Thumb','Finger0','Finger1','Finger2','Finger3']:
            mask=right&np.char.startswith(np.array(names)[J[np.arange(len(V)),np.argmax(W,1)]],'R_'+key)
            print(key,'contact',round(min(d[mask]),2),'distal',np.round([d[mask&(local[:,2]<z)].min(initial=99) for z in [-72,-105,-132]],1))
        owner=np.array(names)[J[np.arange(len(V)),np.argmax(W,1)]]
        for finger in ('R_Finger0','R_Finger1'):
            sel=np.char.startswith(owner,finger)
            touch=Tree(w*.001,F[sel[F].all(1)]).signed(w[owner=='R_Thumb2']*.001)
            print('Thumb on',finger,touch.min()*1000)
    v0=np.vstack([w,club]) if close else w
    f0=np.vstack([f,len(w)+D]) if close else f
    images=[rast.view(v0*.001,f0,az=a,res=359,ss=2,el=-12,size=.273,at=(.020,0,-.076)) for a in [-82,85,0,180]]
    if close:images=first+images
    else:first=images
rast.sheet(images,4,P/'work/tmp/grip.jpg')
