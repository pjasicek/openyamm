"""Stage 1 evidence, calculated on the reopened Blender surfaces in the reference cameras."""
from details import *
from outline import greave,samples
from landmarks import points,landmarks,height
from scipy.spatial import cKDTree
import hashlib

def contour(mask):
    y=np.where(mask.any(1))[0]
    return np.vstack([np.column_stack([y,col]) for col in
                      [mask[y].argmax(1),mask.shape[1]-1-mask[y,::-1].argmax(1)]])

def shoulder(a,b,top,h):
    p,q=map(contour,(a,b))
    z=(1-(p[:,0]-top)/h)*1700
    return cKDTree(q).query(p[(z>=1300)&(z<=1460)])[0].max()*100/h

def features(clay,master,marks):
    canvas=background(clay)
    g=np.array(background(master).convert('L').filter(ImageFilter.GaussianBlur(2)),float)
    mag=np.hypot(*np.gradient(g))
    mask=Image.fromarray(np.uint8(np.clip((mag-3)*20,0,180)))
    canvas.paste((248,176,81),(0,0,*canvas.size),mask)
    draw=ImageDraw.Draw(canvas)
    for m in marks.values():
        u,v=m['reference']
        x,y=m['projection']
        draw.line((x,y,u,v),fill='#c0d0e0')
        draw.ellipse((x-5,y-5,x+5,y+5),outline='#32e6bc',width=2)
        draw.line((u-5,v,u+5,v),fill='#ff5669',width=2)
        draw.line((u,v-5,u,v+5),fill='#ff5669',width=2)
    return canvas

def profiles():
    # Slice the actual skin triangles, discarding the neck, moustache, eyes and hair.
    t=surface['tri'][np.isin(surface['tags'],['Face','Lip'])]
    v=surface['v'][t]
    widths={}
    for dz in [-20,0,15,25,35,45,55,61]:
        z=stats['landmarks']['nose'][2]-dz
        segments=v[(v[:,:,2].min(1)<=z)&(v[:,:,2].max(1)>z)]
        a=segments.reshape(-1,3)
        b=np.roll(segments,1,1).reshape(-1,3)
        m=(a[:,2]>z)!=(b[:,2]>z)
        a,b=a[m],b[m]
        x=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
        lo=x[:,1].min()
        widths[dz]={'z':round(z,2),'front':round(float(lo),2)}
        a,b=x[::2],x[1::2]
        for depth in [40,55,70]:
            d=lo+depth
            m=(a[:,1]>d)!=(b[:,1]>d)
            xs=a[m,0]+(b[m,0]-a[m,0])*(d-a[m,1])/(b[m,1]-a[m,1])
            widths[dz][depth]=round(float(np.max(abs(xs))),2) if len(xs) else None
        widths[dz]['maximum']=round(float(abs(x[:,0]).max()),2)
    return widths

def comparisons():
    pairs=[]
    for i in [0,1,2,3,4,6,7,8,9,10]:
        ref,clay,pr,name,a,b=capture(i)
        def iou(end):
            return round(float((a&b)[:end].sum()/(a|b)[:end].sum()),6)
        result=dict(whole=iou(None))
        if i in (1,2,3,4):
            y=np.where(a.any(1))[0]
            args=(y[0],np.ptp(y)+1)
            if i in samples:result['greave']=greave(i,pr,args[1])
            result['shoulder_pct']=round(float(max(shoulder(a,b,*args),shoulder(b,a,*args))),3)
        if i>=6:
            end=bust[i][3]+height.get(i,663)
            result.update(head=iou(end),end_row=end)
            grey=ref.convert('L').convert('RGBA')
            grey.putalpha(ref.getchannel('A'))
            pairs.extend(background(im).resize((432,432),Image.Resampling.LANCZOS) for im in [grey,clay])
        if i in points:
            rows=landmarks(i,b,pr)
            result.update(count=len(rows),max_pct=max(x['error_pct'] for x in rows.values()))
            stats['observations'][i]=rows
            features(clay,ref,rows).save(R/('features_'+name+'.png'))
        stats['silhouettes'][i]=result
        print(name,{k:v for k,v in result.items() if k!="greave"},flush=True)
        a,b=map(background,(ref,clay))
        size=(512,768) if i<6 else (680,680)
        for im,prefix in [(b,'clay'),(Image.blend(a,b,.5),'overlay')]:
            im.resize(size,Image.Resampling.LANCZOS).save(R/(prefix+'_'+name+'.png'))
    sheet(pairs,2).save(R/'head_pairs.png')

def check():
    stats.update(silhouettes={},observations={},skin_half_widths_mm=profiles(),binding_scale=109.874099)
    for k in ('Face','Hair','Neck'):
        tris=surface['tri'][surface['tags']==k]
        edges=np.sort(np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),axis=1)
        n=np.unique(edges,axis=0,return_counts=True)[1]
        assert stats['dihedrals'][k]['edges']==int((n==2).sum())
    print(stats['skin_half_widths_mm'],flush=True)
    stats['trials']=json.loads((W/'trial.json').read_text())
    stats['sword']=json.loads((W/'sword.json').read_text())
    for name,obj in [('nobl_astra',stats),('nobl_sword_astra',stats['sword'])]:
        obj['blend_sha256']=hashlib.sha256((W/(name+'.blend')).read_bytes()).hexdigest()
    male=np.array([70.8,75.8,83.8,79.6,65.2])
    lengths=np.array(stats['trials']['lengths']).reshape(2,5)
    ratios=lengths/lengths[:,2:3]
    stats['digit_ratios']=ratios.round(4).tolist()
    stats['male_ratios']=(male/male[2]).round(4).tolist()
    rope=surface['v'][s['rope']]
    width=np.linalg.norm(rope[:,:,None]-rope[:,None],axis=-1).max((1,2))
    stats['cord_mm']=dict(sections=len(width),minimum=float(width.min()),maximum=float(width.max()))
    assert 17<=width.min()<=width.max()<=19
    hem=surface['v'][s['cape'][-1]]
    stats['hem_mm']=dict(span=float(np.ptp(hem[:,0])),arc=float(np.linalg.norm(np.diff(hem,axis=0),axis=1).sum()))
    assert 1000<=stats['hem_mm']['span']<=1100
    assert max(map(max,stats['trials']['grip']['lateral_gaps_mm']))<=1.5
    assert stats['trials']['grip']['vertex_surface_gaps_mm']['palm']<=.5
    comparisons()
    (R/'gate.json').write_text(json.dumps(stats,indent=2))
    assert stats['height_m']==1.7 and stats['floor_m']==0 and stats['triangles']<=12000
    assert stats['sword']['triangles']<=700 and stats['sword']['max_error_mm']<=.5
    for ob in (stats,stats['sword']):
        assert min(ob['component_volumes_m3'])>0
        assert not any(ob[k] for k in ('inside_faces','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                      'loose','zero_area','self_intersections','inconsistent'))
    assert all(v['maximum_deg']<=35 for v in stats['dihedrals'].values())
    assert np.abs(ratios-male/male[2]).max()<.05
    assert not any(r['intersections'] for r in stats['trials'].values() if isinstance(r,dict) and 'intersections' in r)
    for i in (1,2,3,4):
        assert stats['silhouettes'][i]['whole']>=.90 and stats['silhouettes'][i]['shoulder_pct']<=1.5
    for i in samples:
        g=stats['silhouettes'][i]['greave']
        assert g['max_pct']<=1.5 and g['rms_pct']<=1.
    for i in points:
        r=stats['silhouettes'][i]
        assert r['head']>=.93 and r['count']>=30 and r['max_pct']<=2.5
    print('Stage 1 checks passed.')

if __name__=='__main__':check()
