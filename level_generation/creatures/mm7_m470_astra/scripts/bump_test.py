"""Does relief stand out or in? One known bump and one known dent go through the bake of bake.py and into a grey copy of the model, to be looked at in the game under light from above.
bump_test.py surface  -> work/claude/bump/detail_surface.npz (dome on his left thigh and the belly, dent on his right thigh)
bump_test.py glb      -> work/claude/bump/near.glb (reviewed model, grey body, baked test normals) and the numbers"""
import sys,json,struct,io
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]; W=P/'work/claude'; B=W/'bump'; B.mkdir(exist_ok=True); A=np.array; OLD=P/'work/before_final1'
SPOTS=[('dome, left thigh',(95,800),7.),('dome, belly',(0,965),7.),('dent, right thigh',(-95,800),-7.)]; RADIUS=34.
if sys.argv[1]=='surface':
    d=dict(np.load(OLD/'detail_surface.npz')); v=d['v'].astype(float)*1000; f=d['f']; body=np.zeros(len(v),bool); body[np.unique(f[np.isin(d['kind'],['Leather','Skin'])])]=True
    for name,(x,y),h in SPOTS:
        r=np.hypot(v[:,0]-x,v[:,1]-y); m=body&(r<RADIUS)&(v[:,2]>0); v[m,2]+=h*np.cos(r[m]/RADIUS*np.pi/2)**2; print(name,m.sum(),'points')
    d['v']=(v*.001).astype('f4'); np.savez(B/'detail_surface.npz',**d)
else:
    b=(OLD/'mm7_m470.glb').read_bytes(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); buf=b[20+n+8:]
    nm=Image.open(B/'Body_normal.png').convert('RGB'); raw=A(nm.resize((1024,1024),Image.Resampling.LANCZOS)); parts=[]
    old={im['bufferView']:im['name'] for im in j['images']}; out=bytearray()
    for i,bv in enumerate(j['bufferViews']):
        data=buf[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
        if old.get(i)=='Body_normal': s=io.BytesIO(); Image.fromarray(raw).save(s,'PNG'); data=s.getvalue()
        if old.get(i)=='Body_basecolor': s=io.BytesIO(); Image.new('RGB',(1024,1024),(150,150,150)).save(s,'PNG'); data=s.getvalue()
        out.extend(bytes(-len(out)%4)); bv['byteOffset']=len(out); bv['byteLength']=len(data); out.extend(data)
    out.extend(bytes(-len(out)%4)); j['buffers']=[dict(byteLength=len(out))]; js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
    (B/'near.glb').write_bytes(struct.pack('<III',0x46546C67,2,28+len(js)+len(out))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x4E4942)+out)
    # numbers: on the upper half of a dome the surface looks up; decode the way fs_model.sc does it (u along +u, green against v of the file)
    q=np.load(W/'geo_Body.npz'); tv,uv=q['v'][q['f']]*[1,1,1],q['uv']*[1,-1]+[0,1]; N0=q['n']
    for name,(x,y),h in SPOTS:
        got=[]
        for k in np.flatnonzero((np.hypot(tv.mean(1)[:,0]*1000-x,tv.mean(1)[:,2]*1000-y)<RADIUS*1.6)&(tv.mean(1)[:,1]<0)):
            e1,e2=tv[k,1]-tv[k,0],tv[k,2]-tv[k,0]; d1,d2=uv[k,1]-uv[k,0],uv[k,2]-uv[k,0]; det=d1[0]*d2[1]-d1[1]*d2[0]
            T=(e1*d2[1]-e2*d1[1])/det; V=(e2*d1[0]-e1*d2[0])/det; T/=np.linalg.norm(T); V/=np.linalg.norm(V)
            for a in np.linspace(.04,.92,14):
                for c in np.linspace(.04,.92,14):
                    if a+c>1: continue
                    p=tv[k,0]+a*e1+c*e2; r=np.hypot(p[0]*1000-x,p[2]*1000-y)
                    if not RADIUS*.25<r<RADIUS*.8: continue
                    t=uv[k,0]+a*d1+c*d2; m=raw[min(1023,int(t[1]*1024)),min(1023,int(t[0]*1024))]/127.5-1; n0=N0[k].mean(0); n0/=np.linalg.norm(n0)
                    for s in (1,-1): got.append((s,(p[2]*1000-y)/r*(-(T*m[0]-s*V*m[1]))[2]*-1))
        got=A(got); print(name,'| slope outwards from the middle, + = stands out: green against v (glTF, game)',got[got[:,0]==1,1].mean().round(3),'| green along v',got[got[:,0]==-1,1].mean().round(3))
