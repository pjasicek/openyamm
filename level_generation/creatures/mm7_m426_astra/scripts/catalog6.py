"""Cache attributes for the potential triangles once, without exporting unused patches."""
from sequence6 import *
from export4 import transfer
from daylight import tint,textures,LUMA,Image

def catalog(l):
    lib=np.load(work/f'library{l}.npz')
    faces,reg=lib['faces'],lib['regions']
    uv=np.zeros((*faces.shape,2),'f')
    normal=np.zeros((*faces.shape,3),'f')
    atlases=[]
    y=0
    for key in ('body','head','wand'):
        active=~np.isin(reg,['wand','head']) if key=='body' else reg==key
        a=np.load(work/f'{key}_uv.npz')
        v,t,n=(wand['v'],wand['tri'],wand['normals']) if key=='wand' else (bind,T[a['which']],N[a['which']].copy())
        missing=np.linalg.norm(n,axis=-1)<.01
        if missing.any():
            b,c,e=v[t].transpose(1,0,2)
            n[missing]=unit(np.cross(c-b,e-b))[np.where(missing)[0]]
        normal[active]=transfer(v,t,a['uv']*[1,-1]+[0,1],n,faces[active])[1]
        m=np.load(work/f'{key}{l}_library.npz')
        base=m['basecolor']
        color=base.astype('f')/255
        if key=='body':color=tint(color,m['region_mask'].astype('f')/255,textures(key,'a')[2])
        nt=m['normal'] if 'normal' in m else np.full_like(base,[128,128,255])
        atlas=np.empty((*color.shape[:2],4),'f')
        atlas[:,:,0]=color@LUMA*255.
        atlas[:,:,1:]=nt.astype('f')/127.5-1
        atlases.append(atlas)
        uv[active]=m['uv']*base.shape[1::-1]+[0,y]
        y+=base.shape[0]
        print(key,l,len(t),active.sum(),y,flush=True)
    faces[reg=='wand']+=len(bind)
    np.savez(work/f'catalog{l}.npz',uv=uv,normal=normal,atlas=np.vstack(atlases),faces=faces)

if __name__=='__main__':
    for l in [2,3]:catalog(l)
