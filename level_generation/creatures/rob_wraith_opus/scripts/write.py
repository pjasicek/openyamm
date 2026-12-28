"""write.py <out.glb>: grey model with cut maps. Skeleton, binds and clips are copied with their bytes from work/claude/anim.glb (clipset.py)."""
import json,struct,sys
from copy import deepcopy
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1];W=P/'work/claude';C=np.array([[1,0,0],[0,0,1],[0,-1,0.]])
class Doc:
    """the animated part of a GLB, ready for new meshes"""
    def __init__(s,path):
        d=Path(path).read_bytes();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);b=d[28+n:]
        s.j=deepcopy(j);s.j['accessors']=[];s.j['bufferViews']=[];s.blob=bytearray();new={};size={'SCALAR':4,'VEC3':12,'VEC4':16,'MAT4':64}
        def keep(i):
            if i not in new:   # tracks and binds move over with their bytes; what no clip uses any more stays behind
                q=dict(j['accessors'][i]);w=j['bufferViews'][q['bufferView']];assert q['componentType']==5126 and 'byteStride' not in w;o=w.get('byteOffset',0)+q.pop('byteOffset',0);q['bufferView']=s.view(b[o:o+q['count']*size[q['type']]]);s.j['accessors'].append(q);new[i]=len(s.j['accessors'])-1
            return new[i]
        for k in s.j['skins']:k['inverseBindMatrices']=keep(k['inverseBindMatrices'])
        for g in s.j['animations']:
            for k in g['samplers']:k['input'],k['output']=keep(k['input']),keep(k['output'])
        for k in ('images','textures','materials','meshes','samplers'):s.j[k]=[]
        s.j.pop('extensions',None);s.j.pop('extensionsUsed',None);s.old=j
    def view(s,raw):
        s.blob.extend(bytes(-len(s.blob)%4));s.j['bufferViews'].append(dict(buffer=0,byteOffset=len(s.blob),byteLength=len(raw)));s.blob.extend(raw);return len(s.j['bufferViews'])-1
    def acc(s,x,typ,fmt='f4',bounds=False):
        a=np.ascontiguousarray(x,dtype=fmt);assert np.isfinite(a).all();d=dict(type=typ,componentType={'u1':5121,'u2':5123,'f4':5126}[fmt],bufferView=s.view(a.tobytes()),count=len(a))
        if bounds:d.update(min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist())
        s.j['accessors'].append(d);return len(s.j['accessors'])-1
    def image(s,name,raw,wrap=False):
        s.j['images'].append(dict(name=name,mimeType='image/png',bufferView=s.view(raw)));t=dict(source=len(s.j['images'])-1)
        if wrap:s.j['samplers']=[dict(wrapS=10497,wrapT=33071)];t['sampler']=0
        s.j['textures'].append(t);return dict(index=len(s.j['textures'])-1)
    def prim(s,v,n,f,mat,j=None,w=None,uv=None):
        cols=[v,n]+([j,w] if j is not None else [])+([uv] if uv is not None else []);row=np.hstack([c.reshape(len(v),-1) for c in cols]).astype('f4')
        c=row[f.ravel()];_,i,inv=np.unique(c,axis=0,return_index=True,return_inverse=True);u=f.ravel()[i];at=dict(POSITION=s.acc(v[u]@C.T,'VEC3',bounds=True),NORMAL=s.acc(n[u]@C.T,'VEC3'))
        if j is not None:at.update(JOINTS_0=s.acc(j[u],'VEC4','u1'),WEIGHTS_0=s.acc(w[u]/w[u].astype('f4').sum(1,keepdims=True),'VEC4'))
        if uv is not None:at['TEXCOORD_0']=s.acc(uv[u],'VEC2')
        assert len(u)<65536;return dict(attributes=at,indices=s.acc(inv.ravel(),'SCALAR','u2'),material=mat)
    def save(s,out):
        for k in ('images','textures','samplers'):
            if not s.j[k]:del s.j[k]
        s.blob.extend(bytes(-len(s.blob)%4));s.j['buffers']=[dict(byteLength=len(s.blob))];t=json.dumps(s.j,separators=(',',':'),allow_nan=False).encode();t+=b' '*(-len(t)%4)
        Path(out).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(t)+len(s.blob),len(t),b'JSON')+t+struct.pack('<I4s',len(s.blob),b'BIN\0')+s.blob)
def clay(out):
    d=Doc(W/'anim.glb');mats={};tex={}
    def mat(l,mp):
        if (l,mp) not in mats:
            m=dict(name=l,pbrMetallicRoughness=dict(baseColorFactor=[.42,.42,.42,1] if l not in ('Lining','Underhair','LInside','RInside','Socket','Nose','Mouth') else [.26,.26,.26,1] if l not in ('Socket','Nose','Mouth') else [.05,.05,.05,1],metallicFactor=0,roughnessFactor=.89))
            if mp and mp not in ('rope','strand'):
                if mp not in tex:tex[mp]=d.image('cut_'+mp,(P/f'claude/out/cut_{mp}.png').read_bytes(),True)
                m['pbrMetallicRoughness']['baseColorTexture']=tex[mp];m.update(alphaMode='MASK',alphaCutoff=.5)
            mats[l,mp]=len(d.j['materials']);d.j['materials'].append(m)
        return mats[l,mp]
    for lv in range(8):
        q=np.load(W/f'mesh{lv}.npz');v,f,m,mp=q['v'],q['f'],q['m'],q['map'];pr=[]
        if lv<4:
            for l in np.unique(m):
                for k in np.unique(mp[m==l]):pr.append(d.prim(v,q['n'],f[(m==l)&(mp==k)],mat(l,k),q['j'],q['w'],q['uv']))
        else:pr=[d.prim(v,q['n'],f,mat('Shadow',''),q['j'],q['w'])]
        me=dict(name=d.old['meshes'][lv]['name'],primitives=pr)
        if 'extras' in d.old['meshes'][lv]:me['extras']=d.old['meshes'][lv]['extras']
        d.j['meshes'].append(me)
    d.save(out);print(out,Path(out).stat().st_size)
if __name__=='__main__':clay(sys.argv[1] if len(sys.argv)>1 else W/'clay.glb')
