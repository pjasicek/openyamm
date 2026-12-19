"""Flat semantic masks and a 24 texel checker on the frozen A-pose."""
from review import *
folder=out/'s3a'
colors={'skin':'f5b98b','hair':'683e32','eyes':'78c4f7','scales':'9a68c2','red leather':'bd342a',
        'gold':'fbd03a','studs':'f48029','cloak outside':'258b54','cloak lining':'143949','hood':'72cc79','sole':'625667'}
labels={'skin':['Skin','Neck','Leg','Face','Arm','Hand','Lip','Nail'],'hair':['Hair','Brow'],
        'eyes':['Eye','Iris','Pupil','Limbus','Lash'],'scales':['Bodice','Leather edge','Panel','Panel back'],
        'red leather':['Bracer','Belt','Cuff','Boot'],'gold':['Gold','Armlet','Scroll'],'studs':['Stud'],
        'cloak outside':['Cloak','Rim'],'cloak lining':['Lining','Hood lining'],'hood':['Hood','Roll'],'sole':['Sole','Heel']}
region={tag:key for key,tags in labels.items() for tag in tags}
assert set(region)==set(G)
names=np.array([region[tag] for tag in G])
# The raised belt bosses share the gold material with the bands.
v=V[T].mean(1)
names[(G=='Gold') & (v[:,2]>1.048) & (v[:,2]<1.092) & (abs(v[:,0])<.13) & (abs(v[:,0])>.035)]='studs'
names[(G=='Rim')&(v[:,2]>1.382)]='hood'
uv=np.zeros((*T.shape,2))
sizes=np.zeros(len(T))
details={}
for part,size in [('head',1024),('body',2048)]:
    layout=np.load(w/f'{part}_uv.npz')
    ids=layout['which']
    assert not sizes[ids].any()
    sizes[ids]=size
    uv[ids]=layout['uv']
    image=Image.new('RGB',(size,size))
    drawmap=ImageDraw.Draw(image)
    for i in ids:
        q=uv[i]*[size,-size]+[0,size]
        drawmap.polygon(q.ravel().tolist(),fill='#'+colors[names[i]])
    image.save(folder/f'{part}_regions.png')
    data=json.loads((P/'requests'/f'{part}_retexture.json').read_text())
    for path in [data['model_url'],*data['multiview_image_urls']]:
        f=P/path.removeprefix('@file:')
        assert f.is_file() and f.stat().st_size>0
        if f.suffix=='.png':
            with Image.open(f) as reference:reference.verify()
    points=V[T[ids]]
    a,b,c=points.transpose(1,0,2)
    area3=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    area2=abs(np.linalg.det(uv[ids,1:]-uv[ids,:1]))*size**2
    details[part]={}
    for zone in np.unique(layout['zone']):
        mask=layout['zone']==zone
        details[part][zone]=round(float(np.sqrt(area2[mask].sum()/area3[mask].sum())),2)
assert (sizes>0).all()
for key,factor in [('digits',1.5),('leather',1.25),('lining',.5)]:
    assert abs(details['body'][key]/details['body']['base']-factor)<.02
print(details)
(folder/'regions.json').write_text(json.dumps(dict(palette=colors,px_m=details,triangles=names.tolist()),indent=2))
key=Image.new('RGB',(880,144),(29,35,42))
d=ImageDraw.Draw(key)
for i,(label,color) in enumerate(colors.items()):
    x,y=18+i%4*214,14+i//4*44
    d.rectangle((x,y,x+22,y+22),fill='#'+color)
    d.text((x+34,y),label,font=ImageFont.truetype('DejaVuSans.ttf',18),fill='white')
key.save(folder/'legend.png')
checker=uv*sizes[:,None,None]/24
mosaic([view(a,(0,0,.845),1.81,(520,850),checker=checker) for a in (0,81,180)],3,'s3a/checker')
close=[(0,(0,-.045,1.499),.44),(44,(0,-.045,1.499),.44),
       ([1,-.28,.4],(.397,-.018,.866),.263),([-1,-.28,.4],(-.397,-.018,.866),.263)]
for kind,kw in [('clay',dict(grey=np.full(len(G),.42))),('checker_detail',dict(checker=checker))]:
    mosaic([view(a,c,z,(570,520),**kw) for a,c,z in close],2,'s3a/'+kind)
