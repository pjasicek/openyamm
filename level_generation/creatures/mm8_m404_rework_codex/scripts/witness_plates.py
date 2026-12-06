"""Draw the exact tested faces, paired nearest points and cutaway depth for each synchronized witness."""
from common import *
from PIL import Image,ImageDraw,ImageFont
from html import escape
rv=ROOT/'review/correction1';wk=ROOT/'work/correction1'
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
big=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21)
versions=['live','previous','revised']
data={s:json.loads((rv/f'witness-{s}.json').read_text())['rows'] for s in versions}
for key,r in data['revised'].items():
    lod,side,tag=key.split('-',2);img=Image.new('RGB',(1080,601),'#172026');d=ImageDraw.Draw(img)
    title=f'{lod}   {side} claw   {r["clip"]}   {r["time_s"]:.4f} s'
    d.text((12,8),title,font=big,fill='white')
    d.text((12,39),'Cyan · nearest shaft contact for each group     Red · claw inside sword     Gold · sword inside claw     Same scale and cameras',font=f,fill='white')
    captures={v:np.load(wk/f'{v}-{key}.npz') for v in versions}
    support=[]
    for q in captures.values():
        support.append(q['hand'].reshape(-1,3))
        pts=q['pairs'].reshape(-1,3);support.append(pts[np.isfinite(pts).all(1)])
    support=np.concatenate(support)
    cameras=[];centers=[];scale=1100.
    for sign in (1,-1):
        ray=unit(np.array([.60,-.80,.14])*sign);right=unit(np.cross([0,0,1],ray));up=np.cross(ray,right)
        camera=np.stack([right,-up,ray]).T;xy=support@camera[:,:2]
        cameras.append(camera);centers.append((xy.min(0)+xy.max(0))/2)
        scale=min(scale,320/max(np.ptp(xy[:,0]),.001),166/max(np.ptp(xy[:,1]),.001))
    for col,s in enumerate(versions):
        q=captures[s];hilt=q['sword'];hand=q['hand'];pairs=q['pairs'];info=data[s][key];x=col*360
        for j,(camera,center) in enumerate(zip(cameras,centers)):
            ray=camera[:,2]
            shapes=np.concatenate((hand,hilt));proj=shapes@camera
            tile=Image.new('RGB',(355,217),'#303b42');td=ImageDraw.Draw(tile)
            colors=np.concatenate([np.tile([100,154,166],(len(hand),1)),np.tile([210,178,109],(len(hilt),1))])
            norm=unit(np.cross(shapes[:,1]-shapes[:,0],shapes[:,2]-shapes[:,0]))
            light=.52+.45*abs(norm@unit(ray+np.array([.0,.2,.6])))
            pen=(proj[:,:,:2]-center)*scale+[177,108]
            for i in np.argsort(proj[:,:,2].mean(1)):
                if pen[i,:,0].max()<0 or pen[i,:,0].min()>355 or pen[i,:,1].max()<0 or pen[i,:,1].min()>217:continue
                td.polygon([tuple(pt) for pt in pen[i]],fill=tuple((colors[i]*light[i]).astype(int)))
            for i,pair in enumerate(pairs):
                if not np.isfinite(pair).all():continue
                a,b=(pair@camera[:,:2]-center)*scale+[177,108];color=('#ff5a47' if i==5 else '#ffcf58') if i>=5 else '#65fff0'
                td.line([tuple(a),tuple(b)],fill=color,width=2);td.ellipse((a[0]-2,a[1]-2,a[0]+2,a[1]+2),outline=color)
            bar=50 if scale>430 else 100
            td.line((340-bar*scale/1000,202,340,202),fill='white',width=2);td.text((282,179),f'{bar} mm',font=f,fill='white')
            td.text((6,4),'outside' if j==0 else 'inside',font=f,fill='white',stroke_width=1,stroke_fill='black')
            img.paste(tile,(x,85+220*j))
        d.text((x+5,61),s.capitalize(),font=f,fill='white')
        gr=info['gap_mm'];d.text((x+5,528),'Palm / thumb / index / middle / outer (mm)',font=f,fill='#cddadd')
        d.text((x+5,548),'   '.join(f'{v:.2f}' for v in gr.values()),font=f,fill='#80ffee')
        d.text((x+5,570),f"Claw in sword {info['claw_into_sword_mm']:.2f}   Sword in claw {info['sword_into_claw_mm']:.2f} mm",font=f,fill='#ffb7a3')
    img.save(rv/(key+'.jpg'),quality=88)
    for s,q in captures.items():q.close();(wk/f'{s}-{key}.npz').unlink()
keys=list(data['revised'])
page='''<!doctype html><meta charset="utf-8"><title>Warrior contact witnesses</title><style>body{background:#172026;color:#eef6f5;font:17px system-ui;max-width:1080px;margin:2em auto}img{width:100%;height:auto}select{font:inherit;margin:0 12px 12px 4px}a{color:#80ffee}</style><h1>Warrior contact witnesses</h1><p>Each panel uses the triangles and socket transform from its source file. Markers are visible through the mesh. The release views include separation after each hand leaves the hilt.</p>'''
for title,items in [('Surface',list(dict.fromkeys(k.split('-')[0] for k in keys))),('Hand',['L','R']),('Pose',list(dict.fromkeys(k.split('-',2)[2] for k in keys)))]:
    page+='<label>'+title+'<select>'+''.join('<option>'+escape(i)+'</option>' for i in items)+'</select></label>'
page+='''<img id="w" alt="Contact surfaces, inside and outside"><p><a href="../viewer/">Animation viewer</a> · <a href="witness-live.json">Installed measurements</a> · <a href="witness-previous.json">Previous measurements</a> · <a href="witness-revised.json">Revised measurements</a></p><script>const s=[...document.querySelectorAll('select')];function show(){w.src=s.map(o=>o.value).join('-')+'.jpg'}s.forEach(o=>o.onchange=show);show()</script>'''
(rv/'index.html').write_text(page)

cloth=json.loads((rv/'cloth-contacts.json').read_text());plate=Image.new('RGB',(1080,6*238+30),'#1b252b');d=ImageDraw.Draw(plate)
for col,s in enumerate(versions):d.text((col*360+8,4),s.capitalize(),font=big,fill='white')
for n,(level,role) in enumerate((l,r) for l in (0,3) for r in ('Attack','Jog','Death')):
    key=f'colour{level}-{role}';label=cloth['revised'][key];orient=unit(np.array([.78,-.55,.29] if role!='Death' else [.28,-.38,.88]))
    right=unit(np.cross([0,0,1],orient));up=np.cross(orient,right);basis=np.stack((right,-up,orient)).T
    anchor=np.load(wk/f'cloth-revised-{key}.npz')['garment'].reshape(-1,3)@basis
    center=(anchor.min(0)+anchor.max(0))/2;scale=min(290/max(np.ptp(anchor[:,0]),.15),148/max(np.ptp(anchor[:,1]),.15))
    for col,s in enumerate(versions):
        file=wk/f'cloth-{s}-{key}.npz';q=np.load(file);marks=q['hit'].astype(int)
        tri=np.concatenate((q['garment'],q['limbs']));colors=np.tile([112,145,152],(len(tri),1));colors[:len(q['garment'])]=[185,157,94];colors[marks]=[240,98,57]
        pts=(tri@basis-center);pixels=pts[:,:,:2]*scale+[180,99];tile=Image.new('RGB',(354,184),'#303b42');td=ImageDraw.Draw(tile)
        normal=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]));light=.56+.43*abs(normal@orient)
        for i in np.argsort(pts[:,:,2].mean(1)):td.polygon(list(map(tuple,pixels[i])),fill=tuple((colors[i]*light[i]).astype(int)))
        x=col*360;y=30+n*238;plate.paste(tile,(x,y));d.text((x+4,y+189),f"{role} {label['seconds']:.3f}s · LOD{level} · {cloth[s][key]['triangle_pairs']} pairs",font=f,fill='white')
        file.unlink()
plate.save(rv/'cloth.jpg',quality=90)
