"""Render matched per-alarm mesh geometry at the measured frame and LOD, using the same camera for both bodies."""
from revision_common import *
from PIL import Image,ImageDraw
from collections import defaultdict
models=[Model(Glb(x)) for x in (PARENT,EXPORT)]
rows=json.loads((V/'failure-reconciliation.json').read_text())['entries'];groups=defaultdict(list)
for row in rows:
    a=row['revision']
    if a['status'] in ('FAIL','UNVERIFIED'):groups[(a['gate'],a['clip'],a['region'])].append(a)
width=560;height=188;sheet=Image.new('RGB',(width*2,height*((len(groups)+1)//2)),(28,32,36));draw=ImageDraw.Draw(sheet)
for i,(props,group) in enumerate(sorted(groups.items())):
    gate,clip,reg=props;known=[r for r in group if r['worst'] is not None]
    row=(min if group[0]['comparison']=='>=' else max)(known,key=lambda x:x['worst']) if known else group[0]
    t=row['time_s'] or 0;l=row['lod'].split('/')[-1];l=(4 if l.startswith('shadow') else 0)+int(l[-1]) if l[-1].isdigit() else 0
    side=reg if reg in ('L','R') else ('R' if 'R_' in reg or reg.startswith('R') else 'L')
    isarm=any(k in gate for k in ('arm','elbow','palm','wrist','angular','rotation_step'))
    focus='Hand' if isarm else 'Calf';clip='Standing' if clip=='static' else clip
    direction=unit(np.array([.65 if side=='L' else -.65,.28 if isarm else .12,1.]));right=unit(np.cross([0,1,0],direction));up=np.cross(direction,right)
    basis=np.stack([right,-up,direction]);parts=[]
    for m in models:
        g=m.glb;nid={n['name']:j for j,n in enumerate(g.json['nodes'])};w=m.world(m.sample(clip,t))
        pr=g.json['meshes'][l]['primitives'][0];a=pr['attributes'];pos=g.accessor(a['POSITION']);js=g.accessor(a['JOINTS_0']).astype(int);ws=g.accessor(a['WEIGHTS_0']);ws/=ws.sum(1,keepdims=True)
        tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        skin=np.einsum('nk,nkij->nij',ws,(w[m.joints]@m.inverse_binds)[js]);v=np.einsum('nij,nj->ni',skin,np.column_stack([pos,np.ones(len(pos))]))[:,:3]
        center=w[nid[f'B_{side}_{focus}'],:3,3].copy();center[1]-=.18 if isarm else .19
        dom=np.array([g.json['nodes'][j]['name'] for j in m.joints])[js[np.arange(len(v)),ws.argmax(1)]]
        highlight=np.array([n.startswith(f'B_{side}_') and any(z in n for z in (('Hand','Finger','Forearm','UpperArm') if isarm else ('Thigh','Calf','Toe','Foot'))) for n in dom]);parts.append((center,v,tri,highlight))
    center=(parts[0][0]+parts[1][0])*.5
    x=i%2*width;y=i//2*height
    draw.text((x+4,y+1),f'{gate}  {clip}  {reg}   {t:.4f}s  {row["lod"]}',fill='white')
    for j,(_,v,tri,highlight) in enumerate(parts):
        px=(v-center)@basis.T;pix=px[:,:2]*135+[139,82]
        img=Image.new('RGB',(width//2-2,147),(43,49,54));d=ImageDraw.Draw(img)
        normal=unit(np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]]))
        shade=.38+.62*np.maximum(0,normal@unit(np.array([-.22,.74,.62])))
        cols=np.where(highlight[tri].mean(1)[:,None]>.4,[224,186,100],[143,151,154])*shade[:,None]
        for f in np.argsort(px[tri,2].mean(1)):
            a=pix[tri[f]]
            if a[:,0].max()<0 or a[:,1].max()<0 or a[:,0].min()>280 or a[:,1].min()>147:continue
            d.polygon([tuple(pt) for pt in a],fill=tuple(cols[f].astype(int)))
        sheet.paste(img,(x+j*280,y+17));draw.text((x+j*280+4,y+165),('Archived parent','Revision')[j],fill='white')
sheet.save(V/'gate-poses.jpg',quality=90)
