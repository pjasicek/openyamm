"""Frames of a clip as a grey sheet: film.py <out> <clip> <from> <to> <step> <size m> <cy> <cz> <px> <az,az,...> [follow = 1: stride m/s]"""
import sys
q=sys.argv[1:]; sys.argv=sys.argv[:1]
import claude_boards as cb
from claude_boards import *
name,clip=q[:2]; a0,a1,st=map(int,q[2:5]); size,cy,cz,px=map(float,q[5:9]); az=[float(k) for k in q[9].split(',')]
t,w=g.world(clip); n=len(t)-1; fr=list(range(a0,min(a1,n)+1,st)); rows=[]
for a in az: rows+=[((player(skin(w,i),int(px)) if a==999 else draw(skin(w,i),a,3,(0,cy,cz),size,int(px))),f'{clip} {"eye" if a==999 else int(a)}  f{i}  {t[i]:.2f} s') for i in fr]
board(name,rows,len(fr))
print(OUT/(name+'.png'))
