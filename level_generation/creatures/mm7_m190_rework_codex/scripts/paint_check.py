"""Surface-matched comparison of the source and repacked MM7 paint, excluding the two new hand shells."""
from common import *
from transfer_textures import image,sample,material_maps

def check():
    before,after=Glb(OLD),Glb(OUT);rng=np.random.default_rng(190);results={}
    for lod in range(4):
        data=np.load(P/f'work/mesh{lod}.npz');fi=data['tri'];pos=data['pos'][fi]
        weights=np.linalg.norm(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]),axis=1)
        weights[data['hand']]=0
        faces=rng.choice(len(fi),size=32768,p=weights/weights.sum())
        r=rng.random((len(faces),2));r=np.where((r.sum(1)>1)[:,None],1-r,r);bary=np.c_[1-r.sum(1),r]
        orig_uv=data['uv'][fi];prim,_,tri=primitive(after,lod)
        new_uv=after.accessor(prim['attributes']['TEXCOORD_0'])[tri]
        samples=[np.einsum('nk,nkd->nd',bary,uv[faces]) for uv in (orig_uv,new_uv)]
        report={}
        for kind in ('basecolor','mask'):
            colors=[]
            for g,uv in zip((before,after),samples):
                mat=g.json['materials'][g.json['meshes'][lod]['primitives'][0]['material']]
                picture=image(g.json,g.bin,material_maps(mat)[kind])
                colors.append(sample(picture,uv,nearest=kind=='mask'))
            if kind=='basecolor':
                err=abs(colors[0]-colors[1]).mean(1)
                report.update(rgb_mean_absolute_8bit=round(float(err.mean()),2),rgb_p95_absolute_8bit=round(float(np.percentile(err,95)),2))
            else:report['cloth_membership_agreement_pct']=round(100*float(np.mean((colors[0][:,0]>100)==(colors[1][:,0]>100))),2)
        results[lod]=report
    save(MET/'paint-transfer.json',dict(samples_per_level=32768,levels=results))
if __name__=='__main__':check()
