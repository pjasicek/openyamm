from common import *
from PIL import Image,ImageDraw
from convert_abc_model import read_abc
for path in (OLD,DONOR):
    g=Glb(path)
    m=Model(g)
    w=m.world({})
    print(path, m.clips,[(x['name'],len(x['primitives'])) for x in g.json['meshes']])
    for i in m.order:
        print(i, g.json['nodes'][i]['name'],m.parent[i],w[i,:3,3].round(3))
    print({k:round(m.clip_times(k)[-1],4) for k in m.clips})
for name in ['GHOST','BANSHEE']:
    abc=read_abc(REPO/f'mm9/extracted/MODELS/MODELS/{name}.abc')
    print(name, [(a.name,a.keyframes[-1].time_ms,[(k.time_ms,k.event) for k in a.keyframes if k.event]) for a in abc.animations])
native=C/'mm7_m242/native'
files=sorted(native.glob('*'));print([x.name for x in files[:12]])
hd=Image.open(C/'mm7_m242_claude/references_hd/selected_views_review.png')
hd.thumbnail((1000,400))
hd.convert('RGB').save(P/'review/hd.jpg')
print(json.loads((C/'mm7_m242/manifest.json').read_text()).keys())
canvas=Image.new('RGB',(960,690),(45,45,46));draw=ImageDraw.Draw(canvas)
for j,(group,view) in enumerate([('s',0),('w',2),('a',1),('n',0),('f',0),('d',0),('x',0)]):
    for i,f in enumerate(sorted(native.glob(f'm242{group}?{view}.png'))):
        img=Image.open(f).convert('RGBA');img=img.crop(img.getbbox());img.thumbnail((114,79));x=i*119+5;y=98*j
        canvas.paste(img,(x,y),img);draw.text((x,y+78),f.stem,fill='white')
canvas.save(P/'review/native.jpg')
for path in [OLD,DONOR]:
    m=Model(Glb(path)); tids={n['name']:i for i,n in enumerate(m.glb.json['nodes'])}
    for clip in m.clips:
        if clip in ('ghoststatic','tauntair','awareair'): continue
        js=['XCENTER','Xhead','Zhand01','Zhand'] if path==DONOR else ['B_Pelvis','B_Head','B_R_Hand','B_L_Hand']
        print(clip,'bounds and paths')
        w=np.array([m.world(m.sample(clip,t)) for t in np.linspace(0,m.clip_times(clip)[-1],5)])
        print(np.round(w[:,:,:,3][:,[tids[j] for j in js],:3].reshape(5,-1),2))
