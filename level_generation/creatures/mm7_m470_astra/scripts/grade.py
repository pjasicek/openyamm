"""B3. Regrade only B2 garment albedo on the four frozen atlases."""
import hashlib
import io
from PIL import Image
from common import MODEL, W, OUT, np
from compose import mats, tag, heel_material, thread_path, save, maps, ss
from glblib import Glb
import raster

source=W/'before_b3'/MODEL.name
assert hashlib.sha256(source.read_bytes()).hexdigest()=='81e9bbabe56700a7d6fa0572c59448a6c976cb0607aef66de6a40b60a5d13813'
b2=Glb(source)
luma=np.array([.299,.587,.114])

def original(name):
    image=next(im for im in b2.d['images'] if im['name']==name)
    view=b2.d['bufferViews'][image['bufferView']]
    start=view['byteOffset']
    return np.asarray(Image.open(io.BytesIO(b2.B[start:start+view['byteLength']])))

def regions(level,base):
    if level==0:
        data=raster.load('Body',base.shape[0])
        own=data['part']>=0
        fid=data['part'][own]
        x,z,y=data['pos'][own].T*1000
        z=-z
        mat=mats[fid].copy()
        heel_material(mat,fid,y,z)
        cuff=np.char.endswith(tag[fid],'Cuff')
        suit=(mat=='Leather')&~cuff
        straps=mat=='Strap'
        thread=(mat=='Seam').astype('f4')
    else:
        # The far meshes share one material. Use the baked leather specular
        # and roughness channels to exclude bare skin and painted hardware.
        q=np.load(W/f'lod/lod{level}.npz')
        uv=np.load(W/f'lod/uv{level}.npy')
        ids=np.full(base.shape[:2],-1,'i4')
        pos=np.zeros(base.shape,'f4')
        corners=q['v'][q['f']]
        for i,row,col,b in raster.tri_raster(uv*len(base),*ids.shape,0):
            ids[row,col]=i
            pos[row,col]=b@corners[i]
        own=ids>=0
        role=q['ids'][ids[own]]
        x,y,z=pos[own].T*1000
        spec,rough,_=original(f'Far{level}_orm')[own].T
        leather=(spec>=32)&(spec<=36)&(rough<=204)
        cord=(y>=1100)&(y<=1272)&(base[own]==[57,32,21]).all(1)
        suit=(role=='Skin')&leather&~cord
        cuff=(role=='Cuff')&(spec<=36)
        straps=role=='Bib'
        thread=np.zeros(len(y),'f4')
    idx=np.flatnonzero(suit&(y>91)&(y<985)&(z>5))
    thread[idx]=ss(.22,.80,thread_path(abs(x),y,z,idx)[-1])
    return own,suit,straps,cuff,thread

def grade(level,stem,log):
    base=original(stem+'_basecolor')
    own,suit,straps,cuff,thread=regions(level,base)
    use=suit|straps|(thread>0)
    old=base[own].astype('f4')
    colour=old.copy()
    rgb=old[use]
    light=(rgb@luma)[:,None]
    # Keep the original value pattern and some local hue variation.
    brown=np.array([1.449,1.,1/1.218])
    leather=.88*light*brown/(brown@luma)+.12*rgb
    # At fixed luma and hue this chroma scale gives 2/3 of the HSV saturation.
    gold=light+(rgb-light)*(2*light/(rgb.max(1)[:,None]+2*light))
    colour[use]=leather+thread[use,None]*(gold-leather)
    colour[cuff]=old[cuff]*[.75,.64,.604]
    save(stem,own,{'basecolor':colour})
    result=np.asarray(Image.open(maps/(stem+'_basecolor.png')))
    new=result[own]
    assert np.array_equal(new,np.rint(colour).clip(0,255).astype('u1'))
    # Prove that the only off-surface changes come from the nearest filled texel.
    from scipy.ndimage import distance_transform_edt
    nearest=tuple(distance_transform_edt(~own,return_distances=False,return_indices=True))
    assert np.array_equal(base[nearest],base) and np.array_equal(result[nearest],result)
    assert np.array_equal(new[~(use|cuff)],old[~(use|cuff)])
    assert np.max(abs((new[use]-old[use])@luma))<=.501
    for name,mask in [('suit',suit&(thread==0)),('straps',straps),('cuffs',cuff),('gold',thread==1)]:
        assert mask.any()
        for rev,pix in [('B2',old[mask]),('B3',new[mask])]:
            r,g,b=pix.mean(0,dtype=float)
            sat=100*np.mean(np.ptp(pix,axis=1)/pix.max(1))
            print(level,name,rev,len(pix),*np.round([r,g,b,r/g,g/b,(pix@luma).std(),sat],4),sep='\t',file=log)
    changed=(result!=base).any(2)
    print(stem,'surface',own.sum(),'changed',changed[own].sum(),'gutter',changed[~own].sum(),
          'outside garment 0, nearest fill verified, suit and seam luma delta <= 0.5',flush=True)

if __name__=='__main__':
    with (OUT/'regions.tsv').open('w') as log:
        print('LOD\tregion\tpass\ttexels\tR\tG\tB\tR/G\tG/B\tSD_Y\tHSV_S_percent',file=log)
        for i,name in enumerate(['Body','Far1','Far2','Far3']):
            grade(i,name,log)
