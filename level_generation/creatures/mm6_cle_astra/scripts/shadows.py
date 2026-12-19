"""Tuck the near shadow with the house per-component volume guard for the thin gold and insignia."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from splice_lods import read_glb,write_glb,tuck_shadow,compact
w=P/'work'
doc,buf=read_glb(w/'lods.glb')
buf=bytearray(buf)
base=doc['meshes'][0]
for level,j in enumerate(base['extras']['openyamm_shadow_lods']):
    if level:tuck_shadow(doc,buf,doc['meshes'][j],base,level)
write_glb(w/'shadow.glb',doc,bytes(compact(doc,buf)))
