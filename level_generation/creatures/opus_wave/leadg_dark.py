import sys,io,numpy as np
from pygltflib import GLTF2
from PIL import Image
def lin(c): c=c/255.; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
for f in sys.argv[1:]:
    g=GLTF2().load(f); b=g.binary_blob()
    def acc(i):
        a=g.accessors[i]; v=g.bufferViews[a.bufferView]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a.type]; t={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a.componentType]
        o=(v.byteOffset or 0)+(a.byteOffset or 0); s=v.byteStride or n*np.dtype(t).itemsize
        r=np.frombuffer(b,np.uint8,offset=o,count=s*(a.count-1)+n*np.dtype(t).itemsize); r=np.concatenate([r,np.zeros(s-n*np.dtype(t).itemsize,np.uint8)]).reshape(a.count,s)[:,:n*np.dtype(t).itemsize]
        return np.frombuffer(r.tobytes(),t).reshape(a.count,n)
    def img(ti):
        i=g.images[g.textures[ti].source]; v=g.bufferViews[i.bufferView]; return Image.open(io.BytesIO(b[v.byteOffset or 0:(v.byteOffset or 0)+v.byteLength])).convert('RGB')
    print('\n'+'/'.join(f.split('/')[-3:]))
    m=g.meshes[0]
    for p in m.primitives:
        mt=g.materials[p.material]; pb=mt.pbrMetallicRoughness
        if not pb.baseColorTexture: print(mt.name,'no basecolor'); continue
        bc=np.asarray(img(pb.baseColorTexture.index)).astype(float); h,w,_=bc.shape
        uv=acc(p.attributes.TEXCOORD_0); idx=acc(p.indices).reshape(-1,3); P=acc(p.attributes.POSITION)
        t=P[idx]; ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
        rng=np.random.default_rng(1); k=rng.choice(len(idx),60000,p=ar/ar.sum()); r=np.sort(rng.random((60000,2)),1); w3=np.stack([r[:,0],r[:,1]-r[:,0],1-r[:,1]],1)
        q=(uv[idx[k]]*w3[...,None]).sum(1)%1; x=(q[:,0]*w).astype(int)%w; y=(q[:,1]*h).astype(int)%h
        s=bc[y,x]; mx=s.max(1); ao=''
        if mt.occlusionTexture:
            o=np.asarray(img(mt.occlusionTexture.index).resize((w,h))).astype(float)[y,x,0]; ao=f'AO p1/p5/p25/med {np.percentile(o,[1,5,25,50]).round()} strength {mt.occlusionTexture.strength}'
        print(f'{mt.name:26s} {w}px  brightest channel p1/p5/p10 {np.percentile(mx,[1,5,10]).round()}  share <16: {100*(mx<16).mean():.1f}%  <32: {100*(mx<32).mean():.1f}%  {ao}')
