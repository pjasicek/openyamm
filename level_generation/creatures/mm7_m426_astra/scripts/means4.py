"""Compare the embedded pattern across pure, equal-area UV footprints at all levels."""
from sheets4 import *
from texels import sample as texel_map
from scipy import ndimage as nd
def run():
    report={}
    for part,size,b,j,regions in [
        ('body',2048,g,0,dict(skirt='Skirt',bodice='Bodice',lining='Lining',skin='Arm Hand Foot Leg',
                              cloak='Cloak',border='Border Binding',metal='Gold Belt Cuff')),
        ('head',1024,g,1,dict(hair='Hair',face='Face Ear Skin Neck')),
        ('wand',512,h,0,dict(bronze='Wing Bronze Cup Ring Knob',stone='Crystal'))]:
        face,_,inside=texel_map(part,size)
        tags=np.load(work/f'{part}_uv.npz')['tags']
        for k,labels in regions.items():
            support=np.isin(tags,labels.split())[face]&inside
            # Exclude footprints that mix different materials at the coarsest mip.
            n=8 if part=='body' else 4
            pure=support.reshape(len(face)//n,n,face.shape[1]//n,n).all((1,3))
            y,x=np.where(pure)
            assert len(y)>0
            for tier in (range(3) if k in ['skirt','lining','bodice'] else [0]):
                result=[]
                for l in range(4):
                    p=b.json['meshes'][l]['primitives'][j]
                    mat=next(m['material'] for m in p['extensions'][ext]['mappings'] if tier in m['variants'])
                    rgb,mask,ramp,_=maps(b==h,mat)
                    # The rectangular extension holds the local reprojections tested by lookup5.
                    height=rgb.shape[1]*(2 if b==h else 1)
                    rgb=rgb[:height]
                    if mask is not None:mask=mask[:mask.shape[1]]
                    f=height//len(pure)
                    pixels=pure.repeat(f,0).repeat(f,1)
                    c=rgb[pixels].astype('f')/255.
                    if mask is not None:
                        a=mask if mask.shape==rgb.shape else np.asarray(Image.fromarray(mask).resize(rgb.shape[:2],Image.Resampling.BILINEAR))
                        c=tint(c,a[pixels]/255.,ramp)
                    result.append(c.mean(0,dtype=float)*255)
                rgb=np.array(result)
                error=100*np.linalg.norm(rgb[1:]-rgb[0],axis=1)/np.linalg.norm(rgb[0])
                key=k+'abc'[tier] if k in ['skirt','lining','bodice'] else k
                print(key,len(y),rgb[0].round(1),error.round(3),flush=True)
                report[key]=dict(footprints=len(y),means=rgb.round(3).tolist(),error=error.round(4).tolist())
    (r4/'means.json').write_text(json.dumps(report,indent=2))
    assert all(max(a['error'])<=3 for a in report.values())
if __name__=='__main__':run()
