"""Run the standard three views of both private source LOD chains and package the editable near rig."""
from pathlib import Path
import runpy,sys,os,struct,hashlib,json
p=Path(__file__).resolve().parents[1]
os.environ['LOD_RENDER_CULL']='1'
def chunks(f):
    b=f.read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[20+n:]
provenance={}
for version in ('before','revised'):
    root=p/'review/levels'/version
    assert (root/'mm7_m372/lod3.glb').is_file()
    original=p/('work/before_rework/mm7_m372.glb' if version=='before' else 'export/mm7_m372.glb')
    src,blob=chunks(original);provenance[version]=hashlib.sha256(original.read_bytes()).hexdigest()
    for i in range(4):
        doc,content=chunks(root/f'mm7_m372/lod{i}.glb')
        assert content==blob and doc['meshes']==src['meshes'] and any(n.get('mesh')==i for n in doc['nodes'])
    sys.argv=['blender','--',str(root),'mm7_m372']
    runpy.run_path(str(p/'scripts/lod_render.py'),run_name='__main__')
runpy.run_path(str(p/'scripts/editable.py'),run_name='__main__')

(p/'review/gates/blender-inputs.json').write_text(json.dumps(provenance,indent=2))
