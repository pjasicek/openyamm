"""seen.py <out.png>: where no painted picture saw the surface (red) or only badly (yellow), on the finished model; and per material the share of the VISIBLE texels (48 directions, rest pose) without a picture."""
import sys
from other import *
from PIL import ImageDraw
m=natf('work/lod').load('Standing'); base={}; bst={}
for g,ws in ((m.g,('Body','Head')),(m.props['LeafShield'],('Gear',)),(m.props['ForearmBlade'],('Gear',))):
    for w in ws:
        z=np.load(P/f'work/repaint/paint_{w}.npz'); b=np.load(P/f'work/bake_{w}.npz')['mask']; e=z['best']; S=e.shape[0]; bst[w]=(e,z['mat'],[str(x) for x in z['names']],b)
        im=np.zeros((S,S,3),'u1'); im[...]=(120,125,130); im[(e<.30)]=(230,200,40); im[(e<.10)]=(230,30,30)
        for mt in g.d['materials']:
            if mt['name'].startswith('natf_'+w.lower()): i=mt['pbrMetallicRoughness']['baseColorTexture']['index']; m.image(g,i); m.cache[(id(g),i)]=im; mt.get('extras',{}).pop('openyamm_region_mask',None)
I=[]; L=[]
sh=m.s.point('B_R_UpperArm',0); fa=(m.s.point('B_R_Forearm',0)+m.s.point('B_R_Hand',0))/2
for t,a,e,at,s in (('front',0,0,(0,0,.9),2.),('right',-60,0,(0,0,.9),2.),('back',180,0,(0,0,.9),2.),('left',90,0,(0,0,.9),2.),
  ('cape',-70,8,tuple(sh),.45),('cape front',-10,8,tuple(sh),.45),('cape back',170,8,tuple(sh),.45),('cape above',-60,50,tuple(sh),.45),
  ('cuff',-90,5,tuple(fa),.35),('cuff front',0,5,tuple(fa),.35),('cuff back',180,5,tuple(fa),.35),('cuff in',90,5,tuple(fa),.35),
  ('pelt',0,0,(0,-.1,.88),.5),('pelt R',-80,0,(0,-.1,.88),.5),('pelt back',180,0,(0,0,.88),.5),('pelt L',70,0,(0,0,.88),.5),
  ('chest',0,5,(0,-.1,1.3),.45),('chest R',-50,5,(0,-.1,1.3),.45),('band L',100,0,(0,0,1.28),.45),('thigh',-60,0,(-.15,0,.8),.4)): I.append(m.render(0,a,e,at,s,460,1,2,0,1,flat=False)); L.append(t)
o=Image.new('RGB',(4*460+460,4*460)); d=ImageDraw.Draw(o)
for k,(i,t) in enumerate(zip(I,L)): x,y=k%5*460,k//5*460; o.paste(i,(x,y)); d.text((x+5,y+5),t,fill=(255,255,255))
o.save(sys.argv[1])
