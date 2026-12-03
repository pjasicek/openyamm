from revision_common import *
g=Glb(W/'arms.glb');eye=Glb(W/'eyes.glb')
for l in range(4):
    mat=g.json['materials'][g.json['meshes'][l]['primitives'][0]['material']]
    ix=g.json['textures'][mat['extras']['openyamm_region_mask']['index']]['source']
    v=eye.json['bufferViews'][eye.json['images'][ix]['bufferView']];data=eye.bin[v['byteOffset']:v['byteOffset']+v['byteLength']]
    g.bin+=b'\0'*(-len(g.bin)%4);g.json['images'][ix]['bufferView']=len(g.json['bufferViews']);g.json['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(data)));g.bin+=data
write_glb(g,EXPORT)
