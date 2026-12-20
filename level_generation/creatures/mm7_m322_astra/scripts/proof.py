"""Read back the maps and KHR mappings, then render under the same diffuse light at every tier."""
from textured import *
from palette import names,targets,boxes,proof,baseline,game,previous

def embedded():
    g=Glb(W/'lod0.glb')
    art=[]
    ramps=[[] for name in names]
    for i,prim in enumerate(g.json['meshes'][0]['primitives']):
        assert abs(uv[layers==i]-corners(g,prim,'TEXCOORD_0')).max()<1.e-6
        for j,mapping in enumerate(prim['extensions']['KHR_materials_variants']['mappings']):
            m=g.json['materials'][mapping['material']]
            pbr=m['pbrMetallicRoughness']
            e=m['extras']
            assert e['openyamm_specular_mask'] and pbr['metallicFactor']==0
            ramps[j].append(e['openyamm_region_ramps'])
            if j==0:
                art.append([image(g,pbr['baseColorTexture']),image(g,e['openyamm_region_mask'])])
                orm=image(g,pbr['metallicRoughnessTexture'])
                assert orm[:,:,2].max()==0 and orm[:,:,0].max()==255
                assert (art[i][1][:,:,1-i:2-i]==0).all()
    return art+[[stick]],ramps

def measure(art,ramps):
    render=proof()
    stats={}
    for i,name in enumerate(names):
        im=render(art,ramps[i])
        rgb=np.array([np.array(im.crop(box)).mean((0,1)) for box in boxes])
        lum=rgb@tt.LUMA
        saturation=1-rgb.min(1)/rgb.max(1)
        error=lum[:2]/targets[:,i]-1
        print(name,lum.round(1),saturation.round(3),(100*error).round(1))
        stats[name]=dict(rgb=rgb.round(2).tolist(),luma=lum.round(2).tolist(),saturation=saturation.round(3).tolist(),
                         predicted_game=(game[:,i]*lum[:2]/baseline[:,i]).round(2).tolist(),
                         error_pct=(error*100).round(2).tolist())
        assert np.max(abs(lum[2:]-previous[name]['luma'][2:]))<1
    (S/'brightness.json').write_text(json.dumps(stats,indent=1))
    for variant in stats.values():
        assert max(map(abs,variant['error_pct']))<=1
        assert 140<=variant['luma'][2]<=160 and 120<=variant['luma'][3]<=131
        assert all(.33<=q<=.39 for q in variant['saturation'][2:])

def tiers(art,ramps):
    cameras=[posed(a,[58,-46,864] if a<0 else [0,0,875],.413,390,814,4400,2,k,f) for a,k,f in
             [(0,'Standing',0),(180,'Standing',0),(-39,'Walking',10)]]
    for j,g in enumerate('abc'):
        views=[]
        for i,k in enumerate(names[j*3:j*3+3],j*3):
            for label,cam in zip(['front','back','walk'],cameras):
                views.append((f'{k}    ·    {323+i}    /    {label}',cam(art,ramps[i])))
        sheet('s4/'+g,3,views)
def portraits(art,r):
    views=[]
    for i,az in [(6,0),(7,-25),(10,-84)]:
        m=master(i)
        im=Image.new('RGB',m.size,'#2b333d')
        im.paste(m,mask=m.getchannel('A'))
        views.append((f'{i:02}    /    HD',im.resize((428,428),Image.Resampling.LANCZOS)))
    for a in (0,-25,-84):
        views.append((f'1 m    /    {a}°',posed(a,[0,4,1580],1.22,428,428,1000,3)(art,r)))
    sheet('s4/portrait',3,views)
    views=[]
    for i,(yaw,pitch) in enumerate([(a,b) for u,l in [(45,25),(60,35)] for a in (-u,0,u)
                                   for b in (-l,0,l) if a or b]):
        if not yaw:continue
        az=0 if not pitch else -np.sign(yaw)*29
        views.append((f'{yaw:+}° yaw    {pitch:+}° pitch',
            posed(az,[0,0,1530],1.04,338,515,1000,0,'Look',i)(art,r)))
    sheet('s4/turns',4,views)

def detail(art,r):
    specs=[('front',0,[0,-121,1210],1.35),('vest back',148,[0,42,1260],1.22),
           ('panel',90,[142,-19,922],1.28),('knee',77,[160,-6,538],1.24),
           ('grip',65,[278,-210,1043],1.38),('free hand',-58,[-242,30,836],1.52),
           ('boots',-35,[-41,-50,118],.94),('neck',-40,[0,0,1500],1.39)]
    views=[]
    for name,a,at,scale in specs:
        if name in ('panel','knee'):
            # Remove the nearer arm in the open-pose panel detail.
            keep=(V[T,2].mean(1)<1125)&(V[T,0].mean(1)<275)
            cam=view(V,T[keep],N[keep],basis(a),at,scale,444,454,0,uv[:len(T)][keep],layers[:len(T)][keep])
        else:cam=posed(a,at,scale,444,454,1600)
        views.append((name,cam(art,r)))
    sheet('s4/details',4,views)

def comparison(art,r):
    raw=maps('raw')
    views=[]
    for a,at,scale in [(0,[0,-45,1625],2.08),(-64,[0,0,1600],1.82),(180,[0,100,1485],1.2)]:
        cam=open_view(a,at,scale,498,660)
        for k,maps0,rs in [('Meshy',raw,None),('corrected',art,r)]:
            views.append((f'{a}°   /   {k}',cam(maps0,rs)))
    sheet('s4/head',2,views)
    views=[]
    for a,at,scale in [(0,[0,0,881],.52),(0,[0,-60,1270],2.02),(90,[0,0,748],1.24)]:
        cam=open_view(a,at,scale,475,930)
        for k,maps0,rs in [('Meshy',raw,None),('corrected',art,r)]:
            views.append((f'{a}°   /   {k}',cam(maps0,rs)))
    sheet('s4/body',2,views)
    cam=open_view(0,[0,0,1614],70/216,114,106,1000,ss=4)
    master06=master(6)
    im=Image.new('RGB',master06.size,'#2b333d')
    im.paste(master06,mask=master06.getchannel('A'))
    sheet('s4/small',3,[('06',im.crop((-17,-8,1272,1190)).resize((114,106),Image.Resampling.LANCZOS)),
                        ('Meshy',cam(raw)),('A1',cam(art,r))])

def lineup(art,r,previous=None):
    views=[]
    ctr=[0,0,875]
    for name in ('mm6_pfem','mm7_m322','mm6_dru1'):
        if name=='mm7_m322':
            cam=posed(0,ctr,.385,413,748,4000)
            if previous:views.append(('mm7_m322    /    Installed',cam(previous,r)))
            im=cam(art,r)
        else:
            g=Glb(R/f'assets_source/worlds/mm6/models/{name}.glb')
            m=Model(g)
            world=m.world(m.sample('Standing',0))
            v,t=mesh(m,world)
            sets,groups,textures,ramps=[],[],[],[]
            for i,prim in enumerate(g.json['meshes'][0]['primitives']):
                mat=g.json['materials'][prim['material']]
                tex=[image(g,mat['pbrMetallicRoughness']['baseColorTexture'])]
                e=mat['extras']
                if 'openyamm_region_mask' in e:tex.append(image(g,e['openyamm_region_mask']))
                textures.append(tex)
                ramps.append(e.get('openyamm_region_ramps'))
                sets.append(corners(g,prim,'TEXCOORD_0'))
                groups.append(np.full(len(sets[-1]),i))
            cam=view(v*1000,t,normals(v,t),basis(0),ctr,.385,413,748,4000,np.vstack(sets),np.concatenate(groups))
            im=cam(textures,ramps)
        views.append((name+'    /    Standing at 4 m',im))
    sheet('s5/lineup' if previous else 's4/lineup',len(views),views)
if __name__=='__main__':
    art,ramps=embedded()
    measure(art,ramps)
    if 'measure' in sys.argv:sys.exit(0)
    lineup(art,ramps[0])
    detail(art,ramps[0])
    portraits(art,ramps[0])
    comparison(art,ramps[0])
    tiers(art,ramps)
