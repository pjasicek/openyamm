import numpy as np, sys
from PIL import Image,ImageDraw,ImageFont
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/'; d=np.load(P+'work/face_base.npz'); co=d['co']; body=set(d['body'].tolist()); F=[f for f in d['faces'] if all(i in body for i in f)]
top=co[d['body'],2].max(); F=np.array(F); c=co[F].mean(1); n=np.cross(co[F[:,2]]-co[F[:,0]],co[F[:,3]]-co[F[:,1]]); n/=np.linalg.norm(n,axis=1)[:,None]
def pic(name,ax,sel,lim,flip=1,fs=5):
    S=1900/max(lim[1]-lim[0],lim[3]-lim[2]); im=Image.new('RGB',(int((lim[1]-lim[0])*S),int((lim[3]-lim[2])*S)),'white'); g=ImageDraw.Draw(im); ft=ImageFont.load_default(fs*2); vs=set()
    X=lambda p:((p[0]*flip-lim[0])*S,(lim[3]-p[1])*S)
    for f in F[sel]:
        q=[X(v) for v in co[f][:,ax]]; g.line(q+q[:1],fill=(190,190,190)); vs|=set(f.tolist())
    for i in vs:
        g.text(X(co[i][ax]),str(i),font=ft,fill='black',anchor='mm')
    im.save(P+'review/inputs/'+name)
e=co[d['body']]; print('top',top)
nose=e[np.abs(e[:,0])<1e-3]; nt=nose[nose[:,2]>top-.2]; nt=nt[nt[:,1].argmin()]; print('nose',nt)
z=nt[2]
pic('lab_eye.png',[0,2],(n[:,1]<-.1)&(c[:,0]>-.002)&(c[:,2]>top-.25),(0,.075,z-.01,z+.065),fs=8)
pic('lab_mouth.png',[0,2],(n[:,1]<-.1)&(c[:,0]>-.002)&(c[:,2]>top-.25),(0,.075,z-.075,z+.0),fs=8)
pic('lab_side.png',[1,2],(n[:,0]>.0)&(c[:,0]>-.002)&(c[:,2]>top-.32),(nt[1]-.01,nt[1]+.24,z-.13,z+.12),fs=6)
