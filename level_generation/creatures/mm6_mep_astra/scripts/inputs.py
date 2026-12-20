from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
work=P/'work'
out=P/'review'
root=P.parents[2]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
def model(name):
    world=6 if name in ('pman','pmn2','mep_staff','mep') else 9
    return Model(Glb(root/f'assets_source/worlds/mm{world}/models/mm{world}_{name}.glb'))
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
def geo(m,w):
    v=[];t=[]
    for a,b in m.skinned_positions(w):
        t.extend(b+len(v))
        v.extend(a@C.T)
    return np.array(v),np.array(t)
def font(size):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size)
if __name__=='__main__':
    for r in json.loads((P/'creature_3d_progress.json').read_text())['references_hd']:
        path=P/r['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
        im=Image.open(path)
        print(path.name,im.mode,im.getchannel('A').point(lambda i:255*(i>127)).getbbox())
    native=P.parent/'mm6_mep'
    rows=[list((native/'native').glob('mep'+k+'*.png')) for k in ['att','sta','dyi','fid','win']]
    rows+=[list((native/'native_variants').glob('mepsta0*.png'))]
    pan=Image.new('RGB',(1490,6*267),'#343a42')
    for j,row in enumerate(rows):
        for i,path in enumerate(sorted(row)):
            a=Image.open(path).convert('RGBA')
            pan.paste(a,(248*i+(248-a.width)//2,(j+1)*267-a.height),a)
            ImageDraw.Draw(pan).text((248*i+3,267*j),path.stem,font=font(14))
    pan.save(out/'native.png')
    for name in ['mep_staff','pman','pmn2','guard','lichking','evilsorcerer','dookmilitia']:
        m=model(name)
        if name in ['mep_staff','pman','pmn2']:
            v,t=geo(m,m.world({} if name=='mep_staff' else m.sample('Standing',0)))
            np.savez(work/(name+'.npz'),v=v,tri=t)
            print(name,len(t),v.min(0),v.max(0))
            if name=='mep_staff':
                print(v[abs(v[:,2])<.07].round(5)[:20])
        else:
            print(name,[a['name'] for a in m.glb.json['animations']])
            print([n.get('name') for n in m.glb.json['nodes'] if any(s in n.get('name','') for s in ['Hand','Staff','Weapon','Finger','Spear','Socket'])])
