"""Reproduce the geometry and clip corrections on the backed-up first pilot."""
from review_mesh import *
from review_motion import correct_motion
import yaml
sys.path.insert(0,str(C/'claude_shared/postprocess'))
import stride_audit

def main():
    before=hashlib.sha256(BODY.read_bytes()).hexdigest()
    assert before=='5a9c959c53860b5fac229cedcc93ed5348c8434c9e5b1deab22ec610577bb964'
    g=Glb(BODY)
    props()
    lods=body_lods(g)
    correct_motion(g)
    from hand_clearance import fit_contacts
    fit_contacts(g,review=True)
    from arrow_fit import mount_arrows,FLANK
    mount_arrows(g)
    from plate_lods import fit_mount_surfaces
    fit_mount_surfaces(g)
    pack(g,EXPORT/BODY.name)
    m=Model(Glb(EXPORT/BODY.name))
    rows=yaml.safe_load((BODY.parent/'actors_entries.yml').read_text())
    for row in rows:
        row['attachments'].append(dict(model='worlds/mm7/models/'+FLANK,node='ArrowsFlank'))
    for name,key in [('Walking','stride_length'),('Jog','run_stride_length'),('Sprint','sprint_stride_length')]:
        stride,_=stride_audit.measure(m,name)
        for row in rows: row['animation'][key]=round(stride,4)
    (P/'actors_entries.yml').write_text(yaml.safe_dump(rows,sort_keys=False))
    files={p.name:{'source':str(src.relative_to(ROOT)),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'export_sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p,src in [(EXPORT/BODY.name,BODY),*[(EXPORT/n,SOURCE/n) for n in PROPS],(EXPORT/FLANK,SOURCE/PROPS[1])]}
    print('BODY LOD counts (level, other, hand)',lods,flush=True)
    (P/'review/metrics/review1-exports.json').write_text(json.dumps(files,indent=2)+'\n')

if __name__=='__main__': main()
