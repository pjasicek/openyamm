"""Fit donor centre lines to the ogre limb lengths. Compare the unsolved swings before IK."""
from pathlib import Path
from PIL import Image,ImageDraw
from fk import G, np, json
from scipy.interpolate import PchipInterpolator
P=Path(__file__).resolve().parents[1]
R=P.parents[2]
roles=['Standing','Walking','Running','Attack','Cross','Hit','Death','Fidget']
def unit(v):
    return v / np.maximum(1e-8,np.linalg.norm(v,axis=-1,keepdims=True))
def extract():
    d={}
    for key,(path,*clips) in json.loads((P/'work/sources.json').read_text()).items():
        g=G('',R/'anim_library/rigs'/(path+'.glb'))
        for role,clip in zip(roles,clips):
            t,W=g.world(clip)
            def pos(k):return W['Bip01 '+k][:,:3,3]
            hip=(pos('L Thigh')+pos('R Thigh'))/2
            chest=(pos('L UpperArm')+pos('R UpperArm'))/2
            pts=[hip,chest,pos('Head')]
            for side in 'RL':
                pts.extend(pos(side+' '+k) for k in ['UpperArm','Forearm','Hand','Thigh','Calf','Foot'])
            d[key+role]=PchipInterpolator(t/t[-1],np.stack(pts,1))(np.linspace(0,1,121))
            d[key+role+'Dur']=t[-1]
    np.savez(P/'work/motion.npz',**d)
def proxy(q):
    h,c,b=q[:3]
    H=np.array([0,.718,0])+[.7, .72,.7]*(h-[0,.91,-.06])
    C=H+unit(c-h)*.51
    head=C+unit(b-c)*.205
    line=[(H,C,.48),(C,head,.285),(head,head+[0,.085,0],.26)]
    for i in [3,9]:
        s,e,w,l,k,a=q[i:i+6]
        S=C+.269*unit(s-c)
        E=S+.314*unit(e-s)
        W=E+.288*unit(w-e)
        L=H+.135*unit(l-h)
        K=L+.377*unit(k-l)
        A=K+.347*unit(a-k)
        line.extend([(C,S,.22),(S,E,.202),(E,W,.165),(W,W+unit(w-e)*.096,.15),
                     (L,K,.236),(K,A,.173),(A,A+[0,-.074,.211],.11)])
        if i==3:
            d=unit(w-e)
            direction=unit(np.cross(d,[1.,0,0])+.28*d+[.13,0,0])
            grip=W+.09*d
            line.extend([(grip-.13*direction,grip+.77*direction,.05),
                         (grip+.51*direction,grip+.77*direction,.145)])
    return line
if __name__=='__main__':
    extract()
    d=np.load(P/'work/motion.npz')
    # One row for every source, over identical front and side cameras.
    for role in roles:
        board=Image.new('RGB',(1400,6*182),'#222732')
        dr=ImageDraw.Draw(board)
        for i,k in enumerate('OTB'):
            for j,q in enumerate(d[k+role][::15]):
                for side in range(2):
                    x=110+150*j
                    y=(2*i+side)*182
                    dr.text((4,y+12),k+' '+('side' if side else 'front'),fill='white')
                    def pt(p):return (x+50*p[side*2],y+128-50*p[1])
                    for l,(a,b,r) in enumerate(proxy(q)):
                        color=['#ab8c75','#cfaa80','#b8ceda'][l] if l<3 else ('#f2ba56' if l in (9,10) else '#a7b3c4' if l<9 else '#788899')
                        w=int(r*50)
                        dr.line([pt(a),pt(b)],color,w)
                        for u,v in [pt(a),pt(b)]:dr.ellipse((u-w/2,v-w/2,u+w/2,v+w/2),color)
        board.save(P/f'work/{role}.png')
