"""export.py <out.glb>: painted near model with three tiers from the frozen geometry, work/claude/maps and the clips of work/claude/frozen/anim.glb. Far levels come last; until then the file holds the near mesh and the four shadow meshes."""
import json,sys
import numpy as np
from write import Doc,W,P
M=W/'maps';VAR='KHR_materials_variants';F=W   # was frozen/ until the final review
def main(out):
    d=Doc(F/'anim.glb');q0=np.load(F/'mesh0.npz');ramps=json.loads((M/'ramps.json').read_text());d.j.update(extensionsUsed=[VAR],extensions={VAR:dict(variants=[dict(name='m430_'+t) for t in 'abc'])});d.j['asset']['generator']='OpenYAMM mm7_m430 claude';mats={};pr=[]
    img=lambda n:d.image(n,(M/f'{n}.png').read_bytes());X={w:[img(f'{w}_{k}') for k in ('basecolor','orm','normal')] for w in ('head','body')};mask=img('body_mask')
    def mat(w,cut,t):
        k=(w,cut,t)
        if k not in mats:
            c,o,n=X[w];m=dict(name=f"{w.title()}{'Cut' if cut else ''}"+(f'_{t}' if t else ''),pbrMetallicRoughness=dict(baseColorTexture=c,metallicRoughnessTexture=o,metallicFactor=0,roughnessFactor=1),normalTexture=n,extras=dict(openyamm_specular=1,openyamm_specular_mask=True))
            if t:m['extras'].update(openyamm_region_mask=mask,openyamm_region_ramps=[ramps[t]])
            if cut:m.update(alphaMode='MASK',alphaCutoff=.5)
            mats[k]=len(d.j['materials']);d.j['materials'].append(m)
        return mats[k]
    tot=0
    for w in ('Head','Body'):
        q=np.load(W/f'geo_{w}.npz');cut=~np.isin(q['map'].astype(str),['','rope','strand']);src=q['src']
        for c in (False,True):
            k=cut==c
            if not k.any():continue
            i=src[k].ravel();n=int(k.sum());tot+=n;uv=(q['uv'][k]*[1,-1]+[0,1]).reshape(-1,2);l=w.lower();p=d.prim(q0['v'][i],q['n'][k].reshape(-1,3),np.arange(3*n).reshape(-1,3),mat(l,c,'' if w=='Head' else 'a'),q0['j'][i],q0['w'][i],uv)
            if w=='Body':p['extensions']={VAR:dict(mappings=[dict(material=mat(l,c,t),variants=[a]) for a,t in enumerate('abc')])}
            pr.append(p)
    far=[l for l in (1,2,3) if (W/f'geo_far{l}.npz').exists() and (M/f'far{l}_basecolor.png').exists()];nf=len(far)
    d.j['meshes'].append(dict(name='Wight',primitives=pr,extras=dict(openyamm_lods=[1+i for i in range(nf)],openyamm_shadow_lods=[nf+1+i for i in range(4)])))
    for l in far:   # own atlas per level, all parts one material; the regions of the head are 0 in the mask
        q=np.load(W/f'geo_far{l}.npz');q1=np.load(W/f'mesh{l}.npz');cut=~np.isin(q['map'].astype(str),['','rope']);n=['basecolor','orm']+['normal']*(l==1);I=[d.image(f'far{l}_{k}',(M/f'far{l}_{k}.png').read_bytes()) for k in n];mk=d.image(f'far{l}_mask',(M/f'far{l}_mask.png').read_bytes());at={}
        for c in (False,True):
            for t in 'abc':
                m=dict(name=f"Far{l}{'Cut' if c else ''}_{t}",pbrMetallicRoughness=dict(baseColorTexture=I[0],metallicRoughnessTexture=I[1],metallicFactor=0,roughnessFactor=1),extras=dict(openyamm_specular=1,openyamm_specular_mask=True,openyamm_region_mask=mk,openyamm_region_ramps=[ramps[t]]))
                if l==1:m['normalTexture']=I[2]
                if c:m.update(alphaMode='MASK',alphaCutoff=.5)
                at[c,t]=len(d.j['materials']);d.j['materials'].append(m)
        pr=[]
        for c in (False,True):
            k=cut==c;i=q['src'][k].ravel();z=int(k.sum());p=d.prim(q1['v'][i],q['n'][k].reshape(-1,3),np.arange(3*z).reshape(-1,3),at[c,'a'],q1['j'][i],q1['w'][i],(q['uv'][k]*[1,-1]+[0,1]).reshape(-1,2));p['extensions']={VAR:dict(mappings=[dict(material=at[c,t],variants=[a]) for a,t in enumerate('abc')])};pr.append(p)
        d.j['meshes'].append(dict(name=f'Wight_LOD{l}',primitives=pr))
    sh=len(d.j['materials']);d.j['materials'].append(dict(name='Shadow'))
    for a,lv in enumerate(range(4,8)):q=np.load(W/f'mesh{lv}.npz');d.j['meshes'].append(dict(name=f'Wight_Shadow_LOD{a}',primitives=[d.prim(q['v'],q['n'],q['f'],sh,q['j'],q['w'])]))
    old=d.old['meshes'];ix={old_i:(0 if old_i<4 else old_i-3+nf) for old_i in range(len(old))}
    for n in d.j['nodes']:
        if 'mesh' in n:n['mesh']=ix[n['mesh']]
    seen=[(i,n['name'],n['mesh']) for i,n in enumerate(d.j['nodes']) if 'mesh' in n];print('mesh nodes',seen);d.save(out);from pathlib import Path;print(out,tot,'triangles',Path(out).stat().st_size)
main(sys.argv[1] if len(sys.argv)>1 else W/'paint.glb')
