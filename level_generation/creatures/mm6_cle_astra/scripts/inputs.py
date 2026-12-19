"""Source motion, standing scales, alpha bounds and native palette evidence."""
import json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image

P=Path(__file__).resolve().parents[1]
root=P.parents[2]
work=P/'work'
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
staff=Glb(work/'before_install/mm6_cle_staff.glb')
v=staff.accessor(staff.json['meshes'][0]['primitives'][0]['attributes']['POSITION'])
print('staff',v.min(0),v.max(0))
p=max(v[np.abs(v[:,1]-.397)<1e-5],key=lambda pt:np.linalg.norm(pt))
print('bar end',p,'angle',np.degrees(np.arctan2(-p[2],p[0])))
radius=np.mean([np.linalg.norm(v[np.abs(v[:,1]-y)<1e-5][:,[0,2]],axis=1).max() for y in [-.06,.06]])
print(radius)
assert abs(radius-.0155125)<.000003
if __name__=='__main__':
    refs={}
    for name in ('pfem','gua','pman','cle'):
        file=P.parent/f'mm6_{name}_astra/export/mm6_{name}_astra.glb' if name!='cle' else work/'before_install/mm6_cle.glb'
        m=Model(Glb(file))
        coords=[];tri=[];offset=0
        for v,f in m.skinned_positions(m.world(m.sample('Standing',0))):
            tri.extend(f+offset)
            coords.extend(v)
            offset+=len(v)
        v=np.array(coords)[:,[0,2,1]]*[1,-1,1]
        print(name,len(tri),v.min(0),v.max(0))
        refs[name]=np.ptp(v[:,2])
        np.savez(work/(name+'.npz'),v=v,tri=tri)
    table=(root/'assets_dev/worlds/mm6/_legacy/bin_tables/dsft.bin').read_bytes().lower()
    pal={table[i:i+12].split(b'\0')[0].decode():struct.unpack_from('<h',table,i+50)[0]
         for i in range(8,len(table)-60,60) if table[i+12:i+18]==b'clesta'}
    assert list(pal.values())==[674,675,676]
    measure={}
    for master in sorted((P/'references_hd').glob('*.png')):
        im=Image.open(master)
        mask=np.array(im)[:,:,3]>127
        y,u=np.nonzero(mask)
        h=int(np.ptp(y)+1)
        measure[master.name]=h
        print(master.name,im.size,h,u.min(),u.max(),y.min(),y.max())
    (work/'inputs.json').write_text(json.dumps(dict(occupied_height_px=measure,palettes=pal,reference_height_m=refs),indent=2))
