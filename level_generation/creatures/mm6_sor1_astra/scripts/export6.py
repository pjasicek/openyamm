"""Add the fitted under-robe to the approved S5 colour and shadow meshes."""
from panel6 import *
from runtime import append_accessor,compact
from paint3 import touched
from copy import deepcopy

def fabric(g):
    # Rotate a continuous trouser swatch into unused space at the top of the atlas.
    d=g.json
    base=d['materials'][0]['pbrMetallicRoughness']['baseColorTexture']
    rgb=read(g,base)
    assert not touched('body',2048)[0:123,1780:2026].any()
    patch=rgb[302:386,1243:1443].copy()
    y,x=np.mgrid[:84,:200]
    shade=.45+.028*x/199+.019*np.sin(.32*y+.008*x)
    rgb[18:102,1803:2003]=np.clip(np.rint(patch*shade[:,:,None]),[15,15,26],[17,17,29]).astype('u1')
    im=d['images'][d['textures'][base['index']]['source']]
    stream=io.BytesIO()
    Image.fromarray(rgb).save(stream,format='PNG',compress_level=4)
    blob=stream.getvalue()
    g.bin.extend(bytes(-len(g.bin)%4))
    im['bufferView']=len(d['bufferViews'])
    d['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(blob)))
    g.bin.extend(blob)
    mats=[]
    for i,letter in enumerate('abc'):
        mats.append(dict(material=len(d['materials']),variants=[i]))
        d['materials'].append(dict(name='sor1_'+letter+'_underrobe',doubleSided=True,
            pbrMetallicRoughness=dict(baseColorTexture=base,metallicFactor=0,roughnessFactor=1),
            extras=dict(openyamm_specular=0.0)))
    return mats

def skin(w):
    j=np.argsort(-w,1)[:,:4]
    a=np.take_along_axis(w,j,1)
    assert np.allclose(a.sum(1),1) and a.min()>=0
    return j,a

def store(g,k,a):
    kind='VEC'+str(a.shape[1]) if a.ndim==2 else 'SCALAR'
    if k in ('JOINTS_0','indices'):
        assert a.min()>=0 and a.max()<65536
        return append_accessor(g.json,g.bin,dict(count=len(a),type=kind,componentType=5123),a.astype('<u2').tobytes())
    return g.append_accessor(a,kind)

def cut_calf(g,pr,idx,f):
    # LOD3 joins the back of the knee directly to the heel. Clip the hidden tips at 29 cm,
    # interpolating the original corners so the visible part of each ankle triangle survives.
    attrs={k:g.accessor(v) for k,v in pr['attributes'].items()}
    keep=idx.tolist()
    for corner in [[2641,2783,2680],[2641,2675,2783]]:
        i,=np.flatnonzero((np.sort(f,axis=1)==sorted(corner)).all(1))
        a,b,c=np.roll(idx[i],-list(f[i]).index(2641))
        assert list(np.roll(f[i],-list(f[i]).index(2641)))==corner
        z=V[corner,2]
        r=((290-z[0])/(z[1:]-z[0]))[:,None]
        j,w=skin(weights[2641]+r*(weights[corner[1:]]-weights[2641]))
        start=len(attrs['POSITION'])
        for k,arr in attrs.items():
            val=arr[a]+r*(arr[[b,c]]-arr[a])
            if k=='NORMAL':val=unit3(val)
            if k=='JOINTS_0':val=j
            if k=='WEIGHTS_0':val=w
            attrs[k]=np.vstack([arr,val])
        keep[i]=[start,b,c]
        keep.append([start,c,start+1])
    pr['attributes']={k:store(g,k,v) for k,v in attrs.items()}
    return np.array(keep)

def build():
    g=Glb(run/'before.glb')
    d=g.json
    maps=fabric(g)
    for l,cap in enumerate((12000,5200,2400,1250)):
        x,w,t=panel(l)
        j,v=skin(w)
        a,b,c=x[t].transpose(1,0,2)
        normals=np.zeros_like(x)
        normal=unit3(np.cross(b-a,c-a))
        for column in t.T:np.add.at(normals,column,normal)
        n=unit3(normals)
        assert np.min(np.einsum('ij,ij->i',normal,n[t].mean(1)))>0
        # The sewn column follows the inner lip exactly on every retained row.
        lip=inner[rows[l]][:,[-1,0]].ravel()
        seam=(np.arange(len(rows[l]))[:,None]*6+[1,4]).ravel()
        assert np.allclose(V[lip],x[seam]) and np.allclose(w[seam],weights[lip])
        uv=np.c_[1816+(1128-x[:,2])*.167,60+np.tile([-29,-15,-7,7,15,29],len(rows[l]))]/2048
        data=dict(POSITION=x@C*.001,NORMAL=n@C,TEXCOORD_0=uv,JOINTS_0=j,WEIGHTS_0=v)
        sheet=dict(attributes={k:store(g,k,val) for k,val in data.items()},indices=store(g,'indices',t.ravel()),
                   material=maps[0]['material'],extensions={ext:dict(mappings=maps)})
        f=source(l)
        mask=hidden(f)
        for k in (l,l+4):
            primitives=d['meshes'][k]['primitives']
            pr=primitives[0]
            idx=g.accessor(pr['indices']).reshape(-1,3).astype(int)
            if k>=4:
                # The merged shadow triangles keep the colour order, followed by the head.
                ref=Glb(work/'pre4b/reduced.glb')
                p0=ref.json['meshes'][l]['primitives'][0]
                v0=ref.accessor(p0['attributes']['POSITION'])
                ids=cKDTree(V).query(v0@C.T*1000)[1]
                assert np.array_equal(ids[idx[:len(f)][mask]],f[mask])
            keep=idx[~np.r_[mask,np.zeros(len(idx)-len(mask),bool)]]
            if l==3:keep=cut_calf(g,pr,keep,f[~mask])
            pr['indices']=store(g,'indices',keep.ravel())
            primitives.append(deepcopy(sheet))
            count=sum(d['accessors'][p['indices']]['count']//3 for p in primitives)
            print(k,count,'faces',mask.sum(),'concealed')
            assert count<=cap
    g.bin=compact(d,g.bin)
    d['buffers'][0]['byteLength']=len(g.bin)
    g.write(run/'candidate.glb')
if __name__=='__main__':build()
