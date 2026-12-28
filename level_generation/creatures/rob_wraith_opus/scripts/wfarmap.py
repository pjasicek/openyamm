"""wfarmap.py [levels]: colour of the three looks, material and glow (and normals for LOD1) of the far levels from the near model's finished maps -> maps/far<l>_{a,b,c,orm,orm_b,normal,glow}.png. A texel takes the near model's texels of the same part that lie near and face the same way; the outline comes from the cut maps."""
import sys
import paint
from paint import *
from far import basis,rast
from gutter_fill import pad,coverage
from grey import WEAR
SIZE={1:1024,2:512,3:256};SRC={1:2048,2:1024,3:512};NB={1:6,2:8,3:8}
FACE=('Skull','Ear','Socket','Nose','Mouth')
LIKE={'Skull':FACE,'LDigit':('LDigit','LNail'),'RDigit':('RDigit','RNail'),'Crown':('Crown','Stud'),'Hair':('Hair','Underhair'),'LCuff':('LCuff','LFray'),'RCuff':('RCuff','RFray')}
FILE=dict(Head=dict(a='w_head_ab',b='w_head_ab',c='w_head_c',orm='head_orm',ormb='head_orm',normal='head_normal'),Body=dict(a='w_body_a',b='w_body_b',c='w_body_c',orm='body_orm',ormb='w_body_b_orm',normal='body_normal'),Extra=dict(a='w_extra',b='w_extra',c='w_extra',orm='w_extra_orm',ormb='w_extra_orm',normal='w_extra_normal'))
def source(S,l):
    o={k:[] for k in ('p','n','a','b','c','orm','ormb','x','L')}
    for w in ('Head','Body','Extra'):
        r,q=raster(w),geo(w);st=N//S;f0=r['face'][st//2::st,st//2::st]
        im=lambda k:np.asarray(Image.open(M/f'{FILE[w][k]}.png').convert('RGB').resize((S,S),Image.BOX),'f4')/255
        g=(f0>=0)&((np.asarray(Image.open(M/'w_head_ab.png').convert('RGBA').resize((S,S),Image.BOX))[...,3]>200) if w=='Head' else True);f=f0[g];n=r['nor'][st//2::st,st//2::st][g];nb=im('normal')[g]*2-1;tu,bv,nn=basis(q,f,n);o['p'].append(r['pos'][st//2::st,st//2::st][g]);o['n'].append(n);o['x'].append(unit(tu*nb[:,:1]+bv*nb[:,1:2]+nn*nb[:,2:3]));o['L'].append(q['m'][f])
        for k in ('a','b','c','orm','ormb'):o[k].append(im(k)[g])
    return {k:np.concatenate(x) for k,x in o.items()}
def level(l):
    S=SIZE[l];K=S*2;q=dict(np.load(W/f'geo_far{l}.npz'));q['m']=q['m'].astype(str);q['map']=q['map'].astype(str);fa,o,pos,nor,cut=rast(q,K);lab=q['m'][fa[o]];s_=source(SRC[l],l);wn=.012*l;A={k:np.zeros((o.sum(),3)) for k in ('a','b','c','orm','ormb','x')}
    for m in np.unique(lab):
        t=lab==m;s=np.isin(s_['L'],LIKE.get(m,(m,)));assert s.sum()>20,m;d,i=cKDTree(np.c_[s_['p'][s],s_['n'][s]*wn]).query(np.c_[pos[t],nor[t]*wn],k=NB[l],workers=6);w=1/(d+.0012*l)**2;w/=w.sum(1,keepdims=True)
        for k in A:A[k][t]=(s_[k][s][i]*w[...,None]).sum(1)
    ex=lab=='Eyes';tu,bv,nn=basis(q,fa[o],nor);y=unit(A['x']);nb=unit(np.stack([(y*tu).sum(1),(y*bv).sum(1),np.maximum((y*nn).sum(1),.2)],1));cov=coverage(q['uv']*[1,-1]+[0,1],S,S);ix=tuple(ndimage.distance_transform_edt(~o,return_distances=False,return_indices=True))
    def put(a,name,size=S):
        g=np.zeros((K,K,a.shape[1]),'f4');g[o]=a;g=g[ix];g=np.stack([np.asarray(Image.fromarray(g[...,j]).resize((S,S),Image.BOX)) for j in range(g.shape[2])],-1);g=pad((np.clip(g,0,1)*255+.5).astype('u1'),cov);h=[Image.fromarray(g[...,j]).resize((size,size),Image.BOX) for j in range(g.shape[2])];Image.merge({3:'RGB',4:'RGBA'}[len(h)],h).save(M/f'far{l}_{name}.png')
    for t in 'abc':put(np.c_[A[t],cut_at(q['map'][fa[o]],cut,'c' if t=='c' else 'a')[0]],t)
    put(A['orm'],'orm',S//2);put(np.repeat(ex[:,None].astype(float),3,1),'glow',S//2)
    if l<3:put(A['ormb'],'orm_b',S//2)
    if l==1:put(nb*.5+.5,'normal')
    print('far',l,S,'covered',round(float(o.mean()),3),{t:(A[t].mean(0)*255).round().tolist() for t in 'abc'})
if __name__=='__main__':
    for l in map(int,sys.argv[1:] or '123'):level(l)
