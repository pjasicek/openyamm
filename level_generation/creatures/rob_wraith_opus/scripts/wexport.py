"""wexport.py <out.glb>: the three wraiths in one GLB, looks a b c as material variants, from geo_*.npz, work/claude/maps and the clips of anim.glb.
Parts that only some of them wear (hair, collars, crown, eyes) are primitives of their own; for the others they get the material Hidden: BLEND with alpha 0. Not MASK: corpses are drawn depth first, then colour at equal depth, and a masked twin of a visible part (the breasts, much of collars B and C) would paint itself black."""
import sys
from pathlib import Path
import numpy as np
from write import Doc,W
from paint import geo,M
from grey import WEAR
from twins import seen
VAR='KHR_materials_variants';GLOW=dict(b=[.80,.84,1.0],c=[1.0,.02,.01])
class Out(Doc):
    def __init__(s,f):
        super().__init__(f);s.j.update(extensionsUsed=[VAR],extensions={VAR:dict(variants=[dict(name='rob_wraith_'+t) for t in 'abc'])});s.j['asset']['generator']='OpenYAMM rob_wraith';s.im={};s.mt={}
    def tex(s,n):
        if n not in s.im:s.im[n]=s.image(n,(M/f'{n}.png').read_bytes())
        return s.im[n]
    def mat(s,name,base=None,orm=None,normal=None,cut=False,glow=None,mask=None):
        if name not in s.mt:
            if base is None:m=dict(name=name,alphaMode='BLEND',pbrMetallicRoughness=dict(baseColorFactor=[0,0,0,0],metallicFactor=0,roughnessFactor=1))
            else:
                m=dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=s.tex(base),metallicRoughnessTexture=s.tex(orm),metallicFactor=0,roughnessFactor=1),extras=dict(openyamm_specular=1,openyamm_specular_mask=True))
                if normal:m['normalTexture']=s.tex(normal)
                if cut:m.update(alphaMode='MASK',alphaCutoff=.5)
                if glow:m.update(emissiveFactor=glow,emissiveTexture=s.tex(mask))
            s.mt[name]=len(s.j['materials']);s.j['materials'].append(m)
        return s.mt[name]
    def part(s,q,k,mats,v,n,j,w):
        """mats: material per look, None = not worn"""
        i=q['src'][k].ravel();z=int(k.sum());ids=[s.mat('Hidden') if m is None else m for m in mats];uv=(q['uv'][k]*[1,-1]+[0,1]).reshape(-1,2);p=s.prim(v[i],q['n'][k].reshape(-1,3),np.arange(3*z).reshape(-1,3),ids[0],j[i],w[i],uv);p['extensions']={VAR:dict(mappings=[dict(material=x,variants=[a]) for a,x in enumerate(ids)])};return p
SOLID=('','rope','strand')
def addback(q,k):
    o=dict(q)
    for a in ('src','uv','n','m','map','cut','wear'):
        if a in q:x=np.asarray(q[a]);y=x[k];y=y[:,::-1] if a in('src','uv','cut') else -y[:,::-1] if a=='n' else y;o[a]=np.concatenate([x,y])
    return o
def twin(q,S,wear):
    """adds a reversed copy of every face seen from its back"""
    k=seen(S['v'],q['src'],q['m'],q['map'],wear);return addback(q,k),int(k.sum())
def main(out):
    d=Out(W/'anim.glb');N=np.load(W/'near.npz');X=np.load(W/'extra.npz');H,B,E=geo('Head'),geo('Body'),geo('Extra');cnt={t:0 for t in 'abc'};pr=[]
    o=len(N['v']);ff=np.vstack([H['src'],B['src'],E['src']+o]);mm=np.concatenate([H['m'],B['m'],E['m']]).astype(str);k=seen(np.vstack([N['v'],X['v']]),ff,mm,np.concatenate([H['map'],B['map'],E['map']]).astype(str),np.array(['ac' if x in('Hair','Underhair') else next((t for t in ('abc','ab','bc','a','b','c') if all((x in WEAR[u])==(u in t) for u in 'abc')),'abc') if i>=len(H['m'])+len(B['m']) else 'abc' for i,x in enumerate(mm)]));h,b=len(H['m']),len(B['m']);B,E=addback(B,k[h:h+b]),addback(E,k[h+b:]);print('twins near: robe',int(k[h:h+b].sum()),'new parts',{x:int((mm[h+b:][k[h+b:]]==x).sum()) for x in np.unique(mm[h+b:])})
    def add(q,k,mats,S):
        if not k.any():return
        pr.append(d.part(q,k,mats,S['v'],S['n'],S['j'],S['w']))
        for t,m in zip('abc',mats):cnt[t]+=int(k.sum())*(m is not None)
    hair=np.isin(H['m'],['Hair','Underhair']);hm=lambda c,l:d.mat(f"{'Hair' if c else 'Head'}_{l}",f'w_head_{l}','head_orm','head_normal',c);add(H,~hair,[hm(0,'ab'),hm(0,'ab'),hm(0,'c')],N);add(H,hair,[hm(1,'ab'),None,hm(1,'c')],N)
    cut=~np.isin(B['map'],SOLID);bm=lambda c,l:d.mat(f"Body{'Cut' if c else ''}_{l}",f'w_body_{l}','w_body_b_orm' if l=='b' else 'body_orm','body_normal',c)
    for c in (0,1):add(B,cut==c,[bm(c,l) for l in 'abc'],N)
    for t in 'abc':add(E,np.isin(E['m'],WEAR[t]),[d.mat(f'Extra_{t}','w_extra','w_extra_orm','w_extra_normal',glow=GLOW.get(t),mask='w_extra_glow') if u==t else None for u in 'abc'],X)      # all of one wearer in one draw; breast and eyes are in the file twice
    print('near triangles',cnt,'primitives',len(pr));far=[l for l in (1,2,3) if (W/f'geo_far{l}.npz').exists() and (M/f'far{l}_a.png').exists()];nf=len(far);sh=[l for l in (4,5,6,7) if (W/f'wshadow{l}.npz').exists()]
    d.j['meshes'].append(dict(name='Wraith',primitives=pr,extras=dict(({'openyamm_lods':[1+i for i in range(nf)]} if nf else {}),openyamm_shadow_lods=[nf+1+i for i in range(4)])))
    for l in far:
        S=np.load(W/f'wmesh{l}.npz');q=geo(f'far{l}');q,nt=twin(q,S,q['wear']);print('twins',l,nt);wear=q['wear'];cut=~np.isin(q['map'],SOLID);pr=[];c3={t:0 for t in 'abc'}
        for ws,c in (('abc',0),('abc',1),('a',0),('b',0),('c',0)):
            k=(wear==ws)&(cut==c) if ws=='abc' else np.array([ws in x and x!='abc' for x in wear])
            if not k.any():continue
            ey=np.isin(q['m'][k],['Eyes']).any();ms=[d.mat(f"Far{l}{'Cut' if c else ''}{'Eye' if ey else ''}_{t}",f'far{l}_{t}',f'far{l}_orm_b' if t=='b' and l<3 else f'far{l}_orm',f'far{l}_normal' if l==1 else None,c,GLOW.get(t) if ey else None,f'far{l}_glow') if t in ws else None for t in 'abc'];pr.append(d.part(q,k,ms,S['v'],S['n'],S['j'],S['w']))
            for t in ws:c3[t]+=int(k.sum())
        d.j['meshes'].append(dict(name=f'Wraith_LOD{l}',primitives=pr));print('LOD',l,c3,'primitives',len(pr))
    s0=d.mat('Shadow') if 0 else len(d.j['materials']);d.j['materials'].append(dict(name='Shadow'))
    for a,l in enumerate(range(4,8)):
        if l in sh:
            q=np.load(W/f'wshadow{l}.npz');wear=q['wear'].astype(str);pr=[];c3={t:0 for t in 'abc'}
            k=np.isin(q['m'].astype(str),['Hair','Underhair'])|(wear=='abc');pr=[d.prim(q['v'],q['n'],q['f'][k],s0,q['j'],q['w'])];c3={t:int(k.sum()) for t in 'abc'}      # the engine takes only opaque shadow meshes: one shadow for all three, body and hair
            print('shadow',l,c3)
        else:q=np.load(W/f'mesh{l}.npz');pr=[d.prim(q['v'],q['n'],q['f'],s0,q['j'],q['w'])];print('shadow',l,'still the wight\'s')
        d.j['meshes'].append(dict(name=f'Wraith_Shadow_LOD{a}',primitives=pr))
    old=d.old['meshes'];ix={i:(0 if i<4 else i-3+nf) for i in range(len(old))}
    for n in d.j['nodes']:
        if 'mesh' in n:n['mesh']=ix[n['mesh']]
    d.save(out);print(out,Path(out).stat().st_size)
main(sys.argv[1] if len(sys.argv)>1 else W/'rob_wraith.glb')
