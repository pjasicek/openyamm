"""Measure the shipped texture format and verify the source against v5."""
from paint5d import *

def measure(g,h):
    assert h.pr['extensions']['KHR_materials_variants']['mappings']==[dict(material=h.pr['material'],variants=[0,1,2])]
    scale=g.json['materials'][h.pr['material']]['normalTexture'].get('scale',1.)
    mask=joins(h)
    e,i,t=stations(h,32,mask)
    f=h.f[mask]
    light=linear(h.rgb.astype(float)/255)
    def angle(a,b):return np.degrees(2*np.arcsin(np.clip(norm(a-b,axis=-1)*.5,0,1))).max()
    vertex=angle(h.n[h.e[:,0]],h.n[h.e[:,1]])
    colour=normal=0.
    for block in np.array_split(np.arange(len(i)),1+len(i)//65536):
        j=i[block]
        def interp(attr):
            pair=attr[e[j]]
            return pair[:,:,0]+t[block,None,None]*(pair[:,:,1]-pair[:,:,0])
        coords=interp(h.uv).reshape(-1,2)/h.side
        zeros=np.zeros(len(coords))
        c=srgb(sample([light],coords,zeros)).reshape(-1,2,3)
        colour=max(colour,100*abs(c[:,0]-c[:,1]).max())
        n=unit(interp(h.n).reshape(-1,3))
        xy=sample([h.nm],coords,zeros)[:,:2]/127.5-1
        face=h.it[f[j].ravel()]
        mapped=mapped_normal(h.xyz[face],h.uv[face],n,xy,scale).reshape(-1,2,3)
        normal=max(normal,angle(mapped[:,0],mapped[:,1]))
    return dict(uv_edges=int(h.cut().sum()),edges_checked=len(e),samples=len(t),
                peak_channel_pct=round(float(colour),5),vertex_degrees=round(float(vertex),5),
                mapped_degrees=round(float(normal),5))

def detail(h):
    idx,i,(x,y,z,u,v)=texels(h,False)
    take=h.hair[h.it[i]].all(1)&~h.bridge[i]&(u>.4)&(u<9.5)
    lum=h.rgb@[.2126,.7152,.0722]
    high=(lum-nd.gaussian_filter(lum,1))[idx]
    bands={}
    for side,sign in [('right',-1),('left',1)]:
        upper,lower=[float(high[take&(sign*x>0)&(z>lo)&(z<lo+130)].std()) for lo in (1430,1300)]
        bands[side]=dict(upper=round(upper,3),lower=round(lower,3),change_pct=round((lower/upper-1)*100,3))
    return bands

def paint_check(before,after):
    # Reconstruct the permitted area independently of the fitted colours.
    rgb,nm=before.rgb.copy(),before.nm.copy()
    mask=colours(before)
    side=256 if before.l==2 else before.side
    e,i,t=stations(before,5)
    uv=before.uv[e[i]]
    q=uv[:,:,0]+t[:,None,None]*(uv[:,:,1]-uv[:,:,0])
    ids,_=footprints(q.reshape(-1,2)*(side/before.side),side)
    cuts=np.zeros((side,side),bool)
    cuts.ravel()[ids]=True
    def spread(b,n):return b.repeat(n,0).repeat(n,1)
    pigment=mask|(spread(cuts.reshape(128,2,128,2).any((1,3)),3) if side!=before.side else cuts)
    cuts=normal_border(before,cuts)
    normals=mask|(nd.distance_transform_edt(~cuts)<4)
    changed=(rgb!=after.rgb).any(2)
    assert not (changed&~pigment).any()
    assert np.array_equal(nm[~normals],after.nm[~normals])
    return dict(changed_texels=int(changed.sum()),border_only=int((changed&~mask).sum()),outside=0)

def source_check():
    a,b=Glb(v5),Glb(result)
    assert a.json.keys()==b.json.keys()
    for k in a.json.keys()-{'buffers','bufferViews','accessors'}:assert a.json[k]==b.json[k],k
    permitted=set()
    rows=[]
    for l in range(4):
        h=Head(a,v5,l)
        now=Head(b,result,l)
        def view(p,key):
            return a.json['accessors'][p['attributes'][key]]['bufferView']
        permitted.add(view(h.pr,'NORMAL'))
        for slot in material_maps(a,h.pr)[::2]:
            permitted.add(a.json['images'][a.json['textures'][slot]['source']]['bufferView'])
        if l==0:
            shadow,old,st=raw(a,4,0)
            permitted.update([view(h.pr,'POSITION'),view(shadow,'POSITION')])
            delta=now.xyz-h.xyz
            moved=np.unique(h.ids[(delta!=0).any(1)])-offset
            assert np.array_equal(moved,[17,18,30,31,32,45,46,47,1067,1068,1080,1081,1094,1095])
            assert not np.isin(moved,pt[pg!='Face']).any()
            peak=norm(delta,axis=1).max()
            assert peak<1
            _,updated,_=raw(b,4,0)
            sd=updated['POSITION']-old['POSITION']
            assert not sd[st[:-len(h.it)]].any()
            assert np.array_equal(sd[st[-len(h.it):]],(now.a['POSITION']-h.a['POSITION'])[h.it])
        _,body,_=raw(b,l,0)
        dist,j=cKDTree(body['POSITION']).query(now.a['POSITION'])
        ring=dist==0
        assert np.array_equal(np.unique(now.ids[ring]),np.arange(1518,1534))
        for key in ('NORMAL','WEIGHTS_0','JOINTS_0'):
            assert np.array_equal(now.a[key][ring],body[key][j[ring]]),key
        rows.append(dict(level=l,shared_ring=16,paint=paint_check(h,now)))
    for p,q in zip(a.json['accessors'],b.json['accessors'],strict=True):
        if p!=q:
            assert p['bufferView'] in permitted
            assert all(p[k]==q[k] for k in p.keys()-{'min','max'})
    def data(g,d):
        j=d.get('byteOffset',0)
        return g.bin[j:j+d['byteLength']]
    for k,(p,q) in enumerate(zip(a.json['bufferViews'],b.json['bufferViews'],strict=True)):
        if k not in permitted:assert data(a,p)==data(b,q),k
    return dict(levels=rows,forehead_points=moved.tolist(),max_mm=round(float(peak),5),
                frozen_buffer_views=len(a.json['bufferViews'])-len(permitted),identical_clips=len(b.json['animations']))

def flat_runs():
    # Supplement the visual review with a scan across the original horizontal cuts.
    sheet=np.asarray(Image.open(review/'light_0.png'))[:,:,:3]@[.2126,.7152,.0722]
    def longest(a):
        step=a[2:]-a[:-2]
        x=np.arange(step.shape[1])+1
        def length(delta):
            reset=np.where(delta>3,0,x)
            return int((x-np.maximum.accumulate(reset,1)).max())
        return max(length(step),length(-step))/2.5
    runs={}
    for model,left in [('old',20),('new',823)]:
        a=sheet[127:1107,left:left+800]
        runs[model]=dict(chin_right=longest(a[466:501,141:282]),chin_left=longest(a[466:501,514:677]),
                         torc_right=longest(a[618:743,106:253]),torc_left=longest(a[618:743,475:608]),
                         forehead=longest(a[178:226,280:498]),forehead_sides=longest(a[178:226,280:498].T),
                         throat=longest(a[518:560,315:471]),inner_brow=longest(a[208:248,365:416]))
    assert runs['old']['throat']>8 and max(runs['new'].values())<=8
    return runs

def verify():
    assert sha(target)==sha(v5)==original
    report=dict(input_sha256=original,sha256=sha(result),source=source_check(),flat_runs_mm=flat_runs(),tiers=['A','B','C'])
    for key,source in [('old',v5),('new',result)]:
        path=desktop(key)
        assert sha(stage/key/'source/worlds/mm6/models/mm6_dru1.glb')==sha(source)
        g=Glb(path)
        rows=[]
        for l in range(4):
            h=Head(g,path,l)
            row=measure(g,h)
            row.update(level=l,side=h.side,detail=detail(h))
            print(key,row,flush=True)
            if key=='new':
                assert max(row[k] for k in ('peak_channel_pct','vertex_degrees','mapped_degrees'))<=3
                assert all(abs(q['change_pct'])<=15 for q in row['detail'].values())
            rows.append(row)
        report[key]=rows
    assert 'PASSED' in (review/'gait.txt').read_text()
    assert 'inverted closed parts: 0' in (review/'winding.txt').read_text()
    (review/'measurements.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':verify()
