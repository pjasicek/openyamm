"""Every frame of a clip from the player's eye (1.48 m, 2.15 m ahead), three-quarter and side. blow_film.py <clip> <first> <last> <name> [step]"""
import sys
ARGS_=sys.argv[1:]; sys.argv=sys.argv[:1]
from claude_boards import *
c,i0,i1,name=ARGS_[0],int(ARGS_[1]),int(ARGS_[2]),ARGS_[3]; st=int(ARGS_[4]) if len(ARGS_)>4 else 1
DZ=-.55 if c in ('Death','Dead') else 0; t,w=g.world(c); fr=list(range(i0,min(i1,len(t)-1)+1,st)); n=9
rows=[]
for k in range(0,len(fr),n):
    part=fr[k:k+n]
    for fn,lab in ((lambda x:player(x,330),'eye'),(lambda x:draw(x,-50,8,(0,1.0+.6*DZ,.3+DZ*1.6),2.3-DZ*.5,330),'3/4'),(lambda x:draw(x,-90,2,(0,1.0+.6*DZ,.35+DZ*1.6),2.4-DZ*.5,330),'side')):
        q=[(fn(skin(w,i)),f'{lab} f{i} {t[i]:.2f}') for i in part]; rows+=q+[(Image.new('RGB',(330,330)),'')]*(n-len(q))
board(name,rows,n)
