"""Source motion, standing scales, alpha bounds and native palette evidence."""
import json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image

P=Path(__file__).resolve().parents[1]
root=P.parents[2]
import os
work=P/'work'
if os.getenv('ASTRA3A'):work=work/'s3a'
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
if __name__=='__main__':
    refs={}
    for name in ('pfem','gua','pman','pmn2'):
        file=P.parent/f'mm6_{name}_astra/export/mm6_{name}_astra.glb' if name!='pmn2' else root/'assets_source/worlds/mm6/models/mm6_pmn2.glb'
        m=Model(Glb(file))
        coords=[];tri=[];offset=0
        for v,f in m.skinned_positions(m.world(m.sample('Standing',0))):
            tri.extend(f+offset)
            coords.extend(v)
            offset+=len(v)
        v=np.array(coords)[:,[0,2,1]]*[1,-1,1]
        print(name,len(tri),v.min(0),v.max(0))
        refs[name]=np.ptp(v[:,2])
        if name=='pmn2':
            staff=Model(Glb(file.with_name('mm6_pmn2_staff.glb')))
            grip=next(i for i,node in enumerate(m.glb.json['nodes']) if node.get('name')=='Staff')
            mat=m.world(m.sample('Standing',0))[grip]
            for pts,faces in staff.skinned_positions(staff.world({})):
                shaft=pts@mat[:3,:3].T+mat[:3,3]
                tri.extend(faces+len(v))
                v=np.vstack((v,shaft[:,[0,2,1]]*[1,-1,1]))
        np.savez(work/(name+'.npz'),v=v,tri=tri)
    table=(root/'assets_dev/worlds/mm6/_legacy/bin_tables/dsft.bin').read_bytes().lower()
    pal={table[i:i+12].split(b'\0')[0].decode():struct.unpack_from('<h',table,i+50)[0]
         for i in range(8,len(table)-60,60) if table[i+12:i+19]==b'pmn2sta'}
    assert list(pal.values())==[801,802,803]
    measure={}
    for master in sorted((P/'references_hd').glob('[01]*.png')):
        im=Image.open(master)
        mask=np.array(im)[:,:,3]>127
        matte=Image.new('RGBA',im.size,(128,128,128,0))
        matte.paste(im.convert('RGB'),mask=Image.fromarray(np.uint8(mask)*255))
        matte.save(work/('matte_'+master.name))
        y,u=np.nonzero(mask)
        h=int(np.ptp(y)+1)
        measure[master.name]=h
        print(master.name,im.size,h,u.min(),u.max(),y.min(),y.max())
    (work/'inputs.json').write_text(json.dumps(dict(occupied_height_px=measure,palettes=pal,reference_height_m=refs),indent=2))
