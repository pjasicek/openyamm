"""painted pictures of the near model: figure, details, openings, attack sheet and film, corpse"""
import sys,subprocess; O='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/review/claude/stopB/'; W=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/scripts')
import look2 as L; import numpy as np; from PIL import Image,ImageDraw
M=L.matrices; S=L.scene; st=S(M('Standing')[0]); MG=(1,0,1)
if 'fig' in W:
    L.save([[L.shot(st,az,0,(0,-.05,.88),1.9,1000,tier=0)[:,250:750] for az in(0,45,90,180,-90)],[L.shot(st,az,0,(0,-.05,.88),1.9,1000,tier=t)[:,250:750] for t,az in((1,0),(1,45),(1,180),(2,0),(2,45))]],O+'painted_figure_three_tiers.png')
    hd=(0,-.02,1.56); L.save([[L.shot(st,az,e,hd,.36,800) for az,e in((0,0),(35,5),(90,0))],[L.shot(st,az,e,hd,.36,800) for az,e in((180,0),(-45,-20),(0,35))]],O+'painted_head.png')
    s=lambda *a,**k:L.shot(st,*a,**{**dict(res=700),**k}); L.save([[s(0,5,(-.17,-.2,.80),.3),s(0,5,(.05,-.2,.88),.3),s(-60,0,(-.33,-.05,.8),.3)],[s(90,0,(.33,-.05,.8),.3),s(20,10,(0,-.1,.15),.5),s(-90,0,(0,-.05,.65),.75)]],O+'painted_details.png')
if 'open' in W:
    R=[]
    def J(m,k): return m[L.ids.index('B_'+k),:3,3]*.001
    def ang(d): d=d/np.linalg.norm(d); return np.degrees(np.arctan2(d[0],-d[1])),np.degrees(np.arcsin(d[2]))
    for role,i in(('Standing',0),('Attack',11),('Attack',17),('Death',20)):
        m=M(role)[i]; w=S(m)
        for b in 'RL':
            ax=J(m,b+'_Hand')-J(m,b+'_Forearm'); ax/=np.linalg.norm(ax); s=np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [0,1.,0]); s/=np.linalg.norm(s); az,el=ang(ax*.8+s*.6); R.append((L.shot(w,az,el,J(m,b+'_Hand'),.26,400,bg=MG,cull=MG),f'cuff {b} {role} {i}'))
        up=m[L.ids.index('B_Spine2'),:3,2]; f=-m[L.ids.index('B_Spine2'),:3,1]; az,el=ang(up*.8+f*.6); R.append((L.shot(w,az,el,J(m,'Neck'),.42,400,bg=MG,cull=MG),f'neck {role} {i}')); az,el=ang(up*.8-f*.6); R.append((L.shot(w,az,el,J(m,'Neck'),.42,400,bg=MG,cull=MG),f'neck behind {role} {i}')); az,el=ang(up*.75-f*.66); R.append((L.shot(w,az,el,J(m,'Pelvis'),.7,400,bg=MG,cull=MG),f'belt {role} {i}')); az,el=ang(-up*.85+f*.5); R.append((L.shot(w,az,el,J(m,'Pelvis')-up*.35,1.1,400,bg=MG,cull=MG),f'hem {role} {i}'))
    n=6; o=Image.new('RGB',(n*400,(len(R)+n-1)//n*400))
    for k,(a,t) in enumerate(R): im=Image.fromarray((a*255).astype('u1')); ImageDraw.Draw(im).text((5,4),t,fill='white'); o.paste(im,(k%n*400,k//n*400))
    o.save(O+'openings_magenta.png')
if 'attack' in W:
    A=M('Attack'); F=[]
    for i,m in enumerate(A):
        w=S(m); F.append(np.concatenate([L.shot(w,az,0,(0,-.17,1.),2.35,480,ss=1) for az in(0,-45,-90)],1)); 
    q=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1440x480','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',O+'attack_painted.mp4'],stdin=subprocess.PIPE)
    for i in list(range(len(A)))*2+[i for i in range(len(A)) for _ in range(4)]: q.stdin.write((F[i]*255).astype('u1').tobytes())
    q.stdin.close(); q.wait(); L.save([[F[i][:,:480] for i in(0,6,9,12,14)],[F[i][:,:480] for i in(16,17,19,24,32)],[F[i][:,960:] for i in(6,12,14,17,19)]],O+'attack_painted.jpg')
if 'corpse' in W:
    w=S(M('Dead')[0]); D=M('Death'); L.save([[L.shot(w,az,el,(0,0,.2),2.3,700) for az,el in((0,35),(90,20),(180,35),(0,75))],[L.shot(S(D[i]),30,8,(0,0,.8),2.3,700) for i in(8,16,22,30)]],O+'corpse_painted.jpg')
