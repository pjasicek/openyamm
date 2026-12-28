"""lessons.py: places the 25 lessons of BATCH7_NOTES ask to look into, on magenta, painted candidate"""
import sys; sys.path[:0]=['/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/scripts/claude/tex']
from stop_b import *
import stop_b as SB
MG=np.array([255.,0,255.]); g=cand(); s=(520,460); r=[]
def at(clip,k,n,t,h,a,e,lab): M=g.at(clip,k/30); p=M[n][:3,3]+np.array(t); return label(g.shot(clip,k/30,cam(a,e,p,h,1.),s,bg=MG),f'{lab} {clip} k{k}')
r.append([at('Attack',20,'B_R_Hand',(0,.0,0),.30,-60,20,'R cuff'),at('Attack',10,'B_R_Hand',(0,0,0),.30,-120,-20,'R hand'),at('Attack',20,'B_L_Hand',(0,0,0),.34,90,30,'L cuff'),at('Attack',8,'B_R_UpperArm',(0,0,0),.42,-90,-35,'R armpit'),at('Attack',14,'B_R_UpperArm',(0,0,0),.42,-30,-20,'R armhole')])
r.append([at('Attack',20,'B_L_UpperArm',(0,0,0),.42,60,-25,'L armhole'),at('Hit',5,'B_L_UpperArm',(0,0,0),.42,60,-30,'L armhole'),at('Attack',20,'B_Head',(0,-.1,0),.42,180,35,'neck'),at('Hit',5,'B_Head',(0,-.1,0),.42,150,25,'nape'),at('Hit',5,'B_Head',(0,-.1,0),.42,-60,-20,'under beard')])
r.append([at('Attack',17,'B_L_Calf',(0,0,0),.42,30,45,'boot top'),at('Death',18,'B_L_Calf',(0,0,0),.45,30,30,'boot top'),at('Hit',5,'B_Pelvis',(0,.05,0),.42,20,-25,'hem'),at('Death',18,'B_Pelvis',(0,.05,0),.45,160,-10,'hem back'),at('Walking',12,'B_R_Foot',(0,.05,0),.34,180,10,'sole')])
r.append([at('Dead',0,'B_Spine2',(0,0,0),1.5,0,80,'corpse'),at('Dead',0,'B_Head',(0,0,0),.60,-60,40,'corpse head'),at('Dead',0,'B_Spine2',(0,0,0),.7,90,35,'corpse chest'),at('Dead',0,'B_Pelvis',(0,0,0),.8,180,25,'corpse legs'),at('Dead',0,'B_Head',(0,0,0),.60,180,30,'corpse cap')])
sheet(r,P/'review/claude'/__import__('os').environ.get('BOARDS','stop_b2')/'openings.jpg')
