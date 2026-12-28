"""Before/after of the corrections after STOP A, cut from the boards of both states, and of the thumb claw from both GLBs. -> review/claude/fixes/"""
from common import *
from PIL import Image
R=P/'review/claude'; F_=R/'fixes'
def cut(src,box,name,size=None):
    im=Image.open(src).convert('RGB').crop(box); im=im.resize(size,Image.LANCZOS) if size else im; im.save(F_/f'{name}.jpg',quality=86)
for n,d in (('before','stopA'),('after','grey')):
    cut(R/d/'sprite.png',(0,0,748,744),f'armheight_{n}'); cut(R/d/'head_1m.png',(1400,0,2800,724),f'mane2_{n}'); cut(R/d/'head_1m.png',(190,400,510,560),f'teeth_{n}',(960,480))
cut(R/'stopA/Attack_Death.png',(2380,740,2720,1092),'corpsehand_before',(680,704)); cut(R/'stopB/corpse.png',(0,0,1860,664),'corpsehand_after',(1240,443))
import importlib.util; spec=importlib.util.spec_from_file_location('raster_',W/'fast.py'); fast=importlib.util.module_from_spec(spec); spec.loader.exec_module(fast)
for n,f in (('before','before_thumb.glb'),('after','clay.glb')):
    g=G('',W/f); im=[]; t,w=g.world('Standing'); nm=[g.n[i]['name'] for i in g.j['skins'][0]['joints']]; IB=g.acc(g.j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); M=np.stack([w[k][0] for k in nm])@IB; V=[];Fc=[];c=[];m=0
    for p in g.j['meshes'][0]['primitives']:
        a=p['attributes']; v=g.acc(a['POSITION']); j=g.acc(a['JOINTS_0']).astype(int); q=g.acc(a['WEIGHTS_0']); x=np.einsum('nk,nkab,nb->na',q,M[j],np.c_[v,np.ones(len(v))])[:,:3]; f_=g.acc(p['indices']).reshape(-1,3).astype(int); Fc.append(f_+m); m+=len(v); V.append(x); c+=[.2 if g.j['materials'][p['material']]['name']=='Nail' else .56]*len(f_)
    x=np.vstack(V)[:,[0,2,1]]*[1,-1,1]; h=w['B_R_Finger02'][0,:3,3][[0,2,1]]*[1,-1,1]
    pics=[(fast.draw(x,np.vstack(Fc),np.repeat(A(c)[:,None],3,1),az,el,h,.17,420)*255).astype('u1') for az,el in ((0,5),(-60,10),(40,20))]; Image.fromarray(np.hstack(pics)).save(F_/f'thumbclaw_{n}.jpg',quality=88)
