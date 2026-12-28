"""Evaluate the installed Wight and its own attachment for the five-view comparison."""
from io import BytesIO
from pose import G,C,P,np,Image,fast

def standing():
    root=P.parents[2]/'assets_source/worlds/mm7/models'
    g=G('',root/'mm7_m430.glb')
    _,w=g.world('Standing',np.array([0.]))
    skin=g.j['skins'][0]
    ib=g.acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    bones=np.stack([w[g.n[j]['name']][0] for j in skin['joints']])@ib
    v=[];f=[];rgb=[];start=0
    for model in (g,G('',root/'mm7_m430_dagger.glb')):
        for prim in model.j['meshes'][0]['primitives']:
            a=prim['attributes']
            x=model.acc(a['POSITION']);x=np.c_[x,np.ones(len(x))]
            if model is g:
                joints=bones[model.acc(a['JOINTS_0'])]
                x=np.einsum('nk,nkij,nj->ni',model.acc(a['WEIGHTS_0']),joints,x)
            else:x=x@w['Dagger'][0].T
            v.append(x[:,:3]@C.T)
            tri=model.acc(prim['indices']).astype(int).reshape(-1,3)
            f.append(tri+start);start+=len(x)
            props=model.j['materials'][prim['material']]['pbrMetallicRoughness']
            tex=model.j['textures'][props['baseColorTexture']['index']]
            view=model.j['bufferViews'][model.j['images'][tex['source']]['bufferView']]
            offset=view.get('byteOffset',0)
            im=np.array(Image.open(BytesIO(model.b[offset:offset+view['byteLength']])).convert('RGB'))
            # A common light on both models. Approximate the existing albedo by face samples.
            uv=model.acc(a['TEXCOORD_0'])[tri]
            uv=np.einsum('jk,nki->nji',np.eye(3)*.65+.35/3,uv)
            u,r=np.moveaxis(((uv%1)*im.shape[1::-1]).astype(int),-1,0)
            rgb.append(((im[r,u]/255.)**2.2).mean(1))
    v,f,rgb=map(np.vstack,(v,f,rgb))
    def frame(a,h):
        r,u,d=fast.view_axes(a,0)
        at=r*(np.min(v@r)+np.max(v@r))/2+u*(np.min(v@u)+np.max(v@u))/2
        img=fast.draw(v,f,rgb,a,0,at,np.ptp(v@u),res=h,ss=2,cull=False)
        return Image.fromarray((img*255).astype('u1'))
    return frame
