"""outline.py <out.jpg>: outline of the grey model laid over the sprite at equal height, front, three-quarter and side. White = whole figure, yellow = head and neck, cyan = hair, red = knife, orange = hands."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from posed import *
from bvh import Tree
S=Image.open(P/'review/lead_native/stand.png').convert('RGB');p=Pose(0);t,get=p.clip('Standing');v=get(0);kv=p.knife(0);F=np.vstack([p.f,p.kf+len(v)]);V=np.vstack([v,kv]);L=np.r_[p.m,np.full(len(p.kf),'Dagger')].astype('U12');tr=Tree(V,F);top=v[:,2].max()
G=np.zeros(len(L),int);G[np.isin(L,'Skull Teeth Ear Nose Mouth Socket Throat Ribs Tendon'.split())]=2;G[np.char.find(L,'air')>=0]=3;G[L=='Dagger']=4;G[np.isin(L,'LWrist RWrist LPalm RPalm LDigit RDigit LNail RNail'.split())]=5
cut={k:np.asarray(Image.open(P/f'claude/out/cut_{k}.png'))[...,3]>127 for k in np.unique(p.map) if (P/f'claude/out/cut_{k}.png').exists()}
def first(o,e):
    """first surface the game draws: front faces, through the holes of the cut maps"""
    o=o.copy();out=np.full(len(o),-1);go=np.arange(len(o))
    for _ in range(14):
        t_,h=tr.ray(o[go],np.tile(e,(len(go),1)),9.)[:2];ok=h>=0;go,t_,h=go[ok],t_[ok],h[ok]
        if not len(go):break
        q=o[go]+t_[:,None]*e;a,b,c=(V[F[h,k]] for k in range(3));n=np.cross(b-a,c-a);nn=(n*n).sum(1)+1e-30;w0=(np.cross(c-b,q-b)*n).sum(1)/nn;w1=(np.cross(a-c,q-c)*n).sum(1)/nn;w=np.c_[w0,w1,1-w0-w1];solid=n@e<0
        for k,m in cut.items():
            s=np.flatnonzero((h<len(p.f))&(p.map[np.minimum(h,len(p.f)-1)]==k))
            if len(s):u=np.einsum('nk,nkj->nj',w[s],p.uv[p.f[h[s]]]);solid[s]&=m[np.clip((u[:,1]*m.shape[0]).astype(int),0,m.shape[0]-1),(u[:,0]*m.shape[1]).astype(int)%m.shape[1]]
        out[go[solid]]=h[solid];o[go]=q+e*2e-5;go=go[~solid]
    return out
H=1500;W=860;out=Image.new('RGB',(W*3,H+60),(96,104,112));d=ImageDraw.Draw(out);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
for i,(k,az,name) in enumerate([(0,0,'front'),(1,-45,'three-quarter'),(2,-90,'side')]):
    c=S.crop((432*k,0,432*k+432,814));A=np.asarray(c).astype(int);m=np.abs(A-A[400,2]).sum(2)>40;m[:22]=False;ys=np.flatnonzero(m.sum(1)>2);y0,y1=ys[0],ys[-1];s=H/(y1-y0);mm=top/H
    a=np.radians(az);r=np.array([np.cos(a),np.sin(a),0]);e=np.array([-np.sin(a),np.cos(a),0]);X,Y=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H+20)+.5);o=(X.ravel()*mm)[:,None]*r+(top-Y.ravel()*mm)[:,None]*[0,0,1]-4*e;h=first(o,e);g=np.where(h>=0,np.where(G[np.maximum(h,0)]>0,G[np.maximum(h,0)],1),0).reshape(H+20,W)
    # shift sideways: skirt between 250 and 600 mm lies on skirt
    ms=np.asarray(Image.fromarray(m[y0:y1+1]).resize((round(432*s),H),0));row=[y for y in range(H) if 250<(1-y/H)*top*1000<560];cs=np.median([np.flatnonzero(ms[y]).mean() for y in row]);cm=np.median([np.flatnonzero(np.isin(g[y],[1])).mean() for y in row]);c=c.resize((round(c.width*s),round(c.height*s)),Image.LANCZOS);cell=Image.new('RGB',(W,H+60),(96,104,112));cell.paste(c,(round(cm-cs),30-round(y0*s)));q=np.asarray(cell).copy()
    for z,col in ((None,(255,255,255)),(2,(255,235,60)),(3,(70,230,255)),(5,(255,160,60)),(4,(255,60,60))):
        b=(g>0) if z is None else g==z;b=np.pad(b,1);ed=b[1:-1,1:-1]&~(b[:-2,1:-1]&b[2:,1:-1]&b[1:-1,:-2]&b[1:-1,2:]);ed[:-1]|=ed[1:].copy();ed[:,:-1]|=ed[:,1:].copy();q[30:30+H+20][ed]=col
    out.paste(Image.fromarray(q),(W*i,0));d.text((W*i+8,4),f'{name}: sprite with the outline of the model, equal height',fill=(255,240,150),font=f)
    if len(sys.argv)>2:pass
out.save(sys.argv[1],quality=90);print(sys.argv[1],out.size)
