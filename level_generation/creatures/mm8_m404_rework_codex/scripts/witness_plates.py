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
    d.text((12,39),'Cyan pairs join each claw group to the shaft. Red marks the deepest sampled intrusion. Same camera and scale per column.',font=f,fill='white')
    for col,s in enumerate(versions):
        q=np.load(wk/f'{s}-{key}.npz');hilt=q['sword'];hand=q['hand'];pairs=q['pairs'];info=data[s][key];x=col*360
        # The shaft axis is vertical. Both opposed views keep the grasping claw centered.
        center=np.load(wk/f'revised-{key}.npz')['center']
        for j,sgn in enumerate([1,-1]):
            ray=unit(np.array([.60,-.80,.14])*sgn);right=unit(np.cross([0,0,1],ray));up=np.cross(ray,right)
            camera=np.stack([right,-up,ray]).T
            shapes=np.concatenate((hand,hilt));proj=(shapes-center)@camera
            tile=Image.new('RGB',(355,217),'#303b42');td=ImageDraw.Draw(tile)
            colors=np.concatenate([np.tile([100,154,166],(len(hand),1)),np.tile([210,178,109],(len(hilt),1))])
            norm=unit(np.cross(shapes[:,1]-shapes[:,0],shapes[:,2]-shapes[:,0]))
            light=.52+.45*abs(norm@unit(ray+np.array([.0,.2,.6])))
            pen=proj[:,:,:2]*870+[177,114]
            for i in np.argsort(proj[:,:,2].mean(1)):
                if pen[i,:,0].max()<0 or pen[i,:,0].min()>355 or pen[i,:,1].max()<0 or pen[i,:,1].min()>217:continue
                td.polygon([tuple(pt) for pt in pen[i]],fill=tuple((colors[i]*light[i]).astype(int)))
            for i,pair in enumerate(pairs):
                a,b=(pair-center)@camera[:,:2]*870+[177,114];color='#ff5a47' if i==5 else '#65fff0'
                td.line([tuple(a),tuple(b)],fill=color,width=2);td.ellipse((a[0]-2,a[1]-2,a[0]+2,a[1]+2),outline=color)
            td.text((6,4),'outside' if j==0 else 'inside',font=f,fill='white',stroke_width=1,stroke_fill='black')
            img.paste(tile,(x,85+220*j))
        d.text((x+5,61),s.capitalize(),font=f,fill='white')
        gr=info['gap_mm'];d.text((x+5,528),'Palm / thumb / index / middle / outer (mm)',font=f,fill='#cddadd')
        d.text((x+5,548),'   '.join(f'{v:.2f}' for v in gr.values()),font=f,fill='#80ffee')
        d.text((x+5,570),f"Claw in sword {info['claw_into_sword_mm']:.2f}   Sword in claw {info['sword_into_claw_mm']:.2f} mm",font=f,fill='#ffb7a3')
    img.save(rv/(key+'.jpg'),quality=88)
keys=list(data['revised'])
page='''<!doctype html><meta charset="utf-8"><title>Warrior contact witnesses</title><style>body{background:#172026;color:#eef6f5;font:17px system-ui;max-width:1080px;margin:2em auto}img{width:100%;height:auto}select{font:inherit;margin:0 12px 12px 4px}a{color:#80ffee}</style><h1>Warrior contact witnesses</h1><p>Each panel uses the triangles and socket transform from its source file. Markers are visible through the mesh. The release views include separation after each hand leaves the hilt.</p>'''
for title,items in [('Surface',list(dict.fromkeys(k.split('-')[0] for k in keys))),('Hand',['L','R']),('Pose',list(dict.fromkeys(k.split('-',2)[2] for k in keys)))]:
    page+='<label>'+title+'<select>'+''.join('<option>'+escape(i)+'</option>' for i in items)+'</select></label>'
page+='''<img id="w" alt="Contact surfaces, inside and outside"><p><a href="../viewer/">Animation viewer</a> · <a href="witness-live.json">Installed measurements</a> · <a href="witness-previous.json">Previous measurements</a> · <a href="witness-revised.json">Revised measurements</a></p><script>const s=[...document.querySelectorAll('select')];function show(){w.src=s.map(o=>o.value).join('-')+'.jpg'}s.forEach(o=>o.onchange=show);show()</script>'''
(rv/'index.html').write_text(page)
