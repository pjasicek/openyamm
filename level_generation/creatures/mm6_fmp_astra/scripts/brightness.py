"""Estimate the game exposure on matte cloth from the lead's three crops and both runtime meshes."""
import io,json,sys
import numpy as np
from PIL import Image
from inputs import Glb,Model,P
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply,LUMA

from inputs import paths
def old_cloth():
    g=Glb(paths[1])
    doc=g.json
    model=Model(g)
    (v,f),=model.skinned_positions(model.world(model.sample('Standing',0)))
    prim=next(m for m in doc['meshes'] if len(m['primitives'])==1)['primitives'][0]
    uv=g.accessor(prim['attributes']['TEXCOORD_0'])[f]
    def image(ref):
        item=doc['images'][doc['textures'][ref['index']]['source']]
        view=doc['bufferViews'][item['bufferView']]
        k=view.get('byteOffset',0)
        return np.array(Image.open(io.BytesIO(g.bin[k:k+view['byteLength']])).convert('RGB'))
    result={}
    for name,x0,x1,y0,y1 in [('apron',-.063,.063,.52,.94),('bodice',-.067,.067,1.12,1.235),('sleeve',-.215,-.16,1.08,1.25)]:
        y,x=np.mgrid[y0:y1:100j,x0:x1:60j]
        grid=np.stack([x,y],-1)
        depth=np.full(x.shape,-np.inf)
        q=np.zeros((*x.shape,2))
        t=v[f]
        sel=(t[:,:,:2].min(1)<=grid.max((0,1))).all(1)&(t[:,:,:2].max(1)>=grid.min((0,1))).all(1)
        for t,u in zip(t[sel],uv[sel]):
            ab=(grid-t[0,:2])@np.linalg.inv(t[1:,:2]-t[0,:2])
            z=t[0,2]+ab@(t[1:,2]-t[0,2])
            take=(ab>=0).all(-1)&(ab.sum(-1)<=1)&(z>depth)
            q[take]=u[0]+ab[take]@(u[1:]-u[0])
            depth[take]=z[take]
        assert np.isfinite(depth).mean()>.65
        q=q[np.isfinite(depth)]
        def rgb(ref):
            im=image(ref)
            return im[tuple((q[:,::-1]*im.shape[:2]).astype(int).T)]/255.
        values=[]
        for mat in doc['materials'][:3]:
            base=rgb(mat['pbrMetallicRoughness']['baseColorTexture'])
            ex=mat['extras']
            mask=rgb(ex['openyamm_region_mask'])
            paint=255*apply(base[:,None],mask[:,None],ex['openyamm_region_ramps'])
            values.append(paint.mean((0,1)))
        result[name]=np.array(values)
    return result
def stats(rgb):
    mean=np.asarray(rgb).reshape(-1,3).mean(0)
    return dict(rgb=mean.round(2).tolist(),Y=round(mean@LUMA,2),S=round(float(1-mean.min()/mean.max()),4))

def patches(actor):
    p=P.parent/f'mm6_{actor}_astra'
    tex=p/'textures'
    config=json.loads((tex/f'{actor}_ramps.json').read_text())
    out={n:{} for n in 'ABC'}
    for part,size in [('head',1024),('body',2048)]:
        if actor=='fmp':
            from texels import sample
            sample(part,size)
        data=np.load(p/f'work/{part}_{size}_samples.npz')
        ok=data['inside']
        a=np.load(p/f'work/{part}_uv.npz')
        tags=a['tags']
        f=data['face'][ok]
        x,y,z=data['xyz'][ok].T
        x=abs(x)
        stem=actor+('_head' if part=='head' else '')
        rgb=np.array(Image.open(tex/f'{stem}_basecolor.png'))[ok,:3]
        if part=='head':
            lo={'pman':1580,'pfem':1490,'fmp':1480}[actor]
            zones={'cheek':(tags[f]=='Face')&(x>22)&(x<47)&(y<(-70 if actor=='pfem' else -76))&(z>lo)&(z<lo+30),
                   'hair':(tags[f]=='Hair')}
        else:
            zones=dict(neck=tags[f]=='Neck',hand=tags[f]=='Hand',sleeve=tags[f]=='Sleeve',
                       bodice=(tags[f]==('Tunic' if actor=='pman' else 'Bodice'))&(y<0)&(x<74))
            if actor=='fmp':zones['apron']=(tags[f]=='Apron')&(x<72)&(z>520)&(z<940)
        if part=='body' or actor=='fmp':
            mask=np.array(Image.open(tex/f'{stem}_region_mask.png').resize((size,size),Image.Resampling.BILINEAR))[ok]/255.
            ramps=config['materials'][int(part=='head')]['ramps']
        else:mask=None
        for key,m in zones.items():
            assert m.any(),(actor,key)
            for letter,name in zip('ABC',config['variants']):
                col=rgb[m]
                if mask is not None and mask[m].any():
                    col=255*apply(col[:,None]/255.,mask[m,None],ramps[name])
                out[letter][key]=stats(col)
    return out

def report():
    table={k:patches(k) for k in ('pfem','pman','fmp')}
    for k,data in table.items():
        print(k,{z:[data[m][z]['Y'] for m in 'ABC'] for z in data['A']},data['A']['cheek'])
    old=old_cloth()
    game=dict(apron=[127,139,98],bodice=[83,78,70],sleeve=[161,150,125])
    pfem=np.array(Image.open(P.parent/'mm6_pfem_astra/review/ingame/natural/01-near.png').convert('RGB'))
    # A at right, B centred, C at left. Small inset patches at the only available near distance.
    crops=[[(1049,405,1054,409),(1050,419,1060,425),(1051,386,1063,391),(1044,447,1067,461),(1025,438,1033,451)],
           [(793,405,798,409),(796,418,804,425),(794,386,806,391),(789,455,811,465),(769,438,777,451)],
           [(544,397,549,401),(541,412,551,419),(536,378,548,383),(530,440,554,454),(510,431,518,442)]]
    pman=np.array(Image.open(P.parent/'mm6_pman_astra/review/ingame/after2/01-close.png').convert('RGB'))
    man=[[(1252,460,1263,467),(1247,486,1270,492),(1250,426,1274,433),(1238,530,1278,582),(1188,519,1206,541)],
         [(786,460,796,467),(790,488,811,495),(788,426,812,433),(780,530,820,582),(738,518,750,539)],
         [(334,445,346,452),(330,474,350,480),(328,412,352,419),(312,516,352,568),(278,503,290,526)]]
    table['after2']={}
    table['natural']={}
    table['prediction']={}
    for i,m in enumerate('ABC'):
        table['natural'][m]={k:dict(stats(pfem[y:b,x:r]),crop=[x,y,r,b]) for k,(x,y,r,b) in zip(['cheek','neck','hair','bodice','sleeve'],crops[i])}
        table['after2'][m]={k:dict(stats(pman[y:b,x:r]),crop=[x,y,r,b]) for k,(x,y,r,b) in zip(['cheek','neck','hair','bodice','sleeve'],man[i])}
        pred=table['prediction'][m]={}
        for k,g in dict(cheek=[165,166.1,87],neck=[130.5,113.7,99.2],hair=[78.91,77.03,59.78],**game).items():
            ref=old[k][i]@LUMA if k in game else table['pman'][m][k]['Y']
            pred[k]=round(table['fmp'][m][k]['Y']*g[i]/ref,2)
        pred['S']=round(table['fmp'][m]['cheek']['S']*[.4,.4,.36][i]/table['pman'][m]['cheek']['S'],4)
        print(m,pred,'pfem near',[row['Y'] for row in table['natural'][m].values()])
    skin=table['fmp']['A']
    assert np.max(abs(np.subtract(skin['hand']['rgb'],skin['cheek']['rgb'])))<=8
    for m in 'AB':
        assert 163<=table['prediction'][m]['cheek']<=168
        assert .38<=table['prediction'][m]['S']<=.42
    for i,m in enumerate('ABC'):
        assert abs(table['prediction'][m]['bodice']/game['bodice'][i]-1)<.1
        assert abs(table['prediction'][m]['apron']-[145,139,110][i])<4
    assert abs(table['fmp']['C']['apron']['Y']-skin['sleeve']['Y'])>=15
    table['prior']={k:v.tolist() for k,v in old.items()}
    (P/'review/s3b/brightness.json').write_text(json.dumps(table,indent=2))
if __name__=='__main__': report()
