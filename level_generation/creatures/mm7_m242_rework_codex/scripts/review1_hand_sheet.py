"""Show the four flagged LOD0 poses with measured endpoints on the below-waist shroud."""
from common import *
from PIL import Image,ImageDraw,ImageFont
palm=json.loads((MET/'review1-palms.json').read_text())
g=Glb(OUT);m=Model(g);pr=m.primitives[0];f=pr['triangles']
names=np.array([g.json['nodes'][i]['name'] for i in m.joints]);dom=names[pr['joints'][np.arange(len(pr['positions'])),pr['weights'].argmax(1)]]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
canvas=Image.new('RGB',(1260,490),'#20252a')
for col,row in enumerate(r for r in palm['rows'] if r['lod'].endswith('colour0')):
    w=m.world(m.sample(row['clip'],row['time_s']));xyz=m.skinned_positions(w)[0][0]
    side=row['region'];data=row['palm_to_lower_shroud'];center=xyz.mean(0)
    angle=np.deg2rad(28*(1 if side=='L' else -1));cam=np.array([np.sin(angle),.10,np.cos(angle)]);cam/=np.linalg.norm(cam)
    right=np.array([np.cos(angle),0,-np.sin(angle)]);up=np.cross(cam,right)
    def screen(v):
        return np.stack([col*315+157+(v-center)@right*178,245-(v-center)@up*178],axis=-1)
    xy=screen(xyz);v=xyz[f];n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-14)
    draw=ImageDraw.Draw(canvas)
    hand=np.char.startswith(dom[f[:,0]],'B_'+side+'_Hand')|np.char.startswith(dom[f[:,0]],'B_'+side+'_Finger')
    for i in np.argsort(v.mean(1)@cam):
        if n[i]@cam<=0:continue
        color=np.array((242,187,94) if hand[i] else (153,162,165))
        rgb=tuple((color*(.49+.51*max(0,n[i]@np.array([.22,.55,.80])))).astype(int))
        draw.polygon([tuple(z) for z in xy[f[i]]],fill=rgb)
    pa,pb=[tuple(screen(np.array(data[k]))) for k in ('probe_point_m','target_point_m')]
    draw.line([pa,pb],fill='#7cffff',width=2)
    for x,y in (pa,pb):draw.ellipse((x-3,y-3,x+3,y+3),fill='#7cffff')
    idx=next(i for i,node in enumerate(g.json['nodes']) if node['name']==f'B_{side}_Thigh')
    x,y=screen(w[idx,:3,3]);draw.line([(x-5,y-5),(x+5,y+5)],fill='#ff7e91',width=2);draw.line([(x+5,y-5),(x-5,y+5)],fill='#ff7e91',width=2)
    draw.text((col*315+12,12),f"{row['clip']} {side}   {row['time_s']:.4f} s",fill='white',font=font)
    draw.text((col*315+12,411),f"Palm to shroud   {abs(data['signed_mm']):.1f} mm",fill='#7cffff',font=font)
ImageDraw.Draw(canvas).text((12,457),'Gold: measured hand     Cyan: shortest palm–lower shroud segment     Pink cross: unweighted thigh joint',fill='white',font=font)
canvas.save(P/'review/palm-surfaces.jpg',quality=92)
