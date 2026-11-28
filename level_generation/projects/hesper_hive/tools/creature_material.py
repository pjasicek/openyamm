"""Attach the Hesper creature's frozen PBR maps to its geometry without touching joints, animations or UVs."""
import argparse
from pathlib import Path
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("project",type=Path)
parser.add_argument("part",choices=("body","crucible"))
parser.add_argument("geometry",type=Path)
parser.add_argument("output",type=Path)
args=parser.parse_args()
repo=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(repo/"tools"))
from build_actor_lods import read_glb,write_glb
from link_static_model_lods import link
from split_attachment import add_view

doc,raw=read_glb(args.geometry)
binary=bytearray(raw)
tex=args.project/"textures"
part=args.part
doc["textures"]=[]
doc["images"]=[]
doc["samplers"]=[{"magFilter":9729,"minFilter":9987,"wrapS":10497,"wrapT":10497}]
def image(label):
    name=f"{part}_{label}"
    view=add_view(doc,binary,(tex/f"{name}.png").read_bytes())
    index=len(doc["images"])
    doc["images"].append({"name":name,"bufferView":view,"mimeType":"image/png"})
    doc["textures"].append({"sampler":0,"source":index})
    return {"index":index}

base,normal,orm=(image(label) for label in ("base","normal","orm"))
mat={"name":"Body" if part=="body" else "Crucible",
     "pbrMetallicRoughness":{"baseColorTexture":base,"metallicRoughnessTexture":orm,
                             "metallicFactor":0 if part=="body" else 1,"roughnessFactor":1},
     "normalTexture":normal}
if part=="crucible":
    report=link(doc)
    print("Crucible LOD triangles",report)
    mat.update(emissiveTexture=image("emission"),emissiveFactor=[.96,.39,.045],
               extras={"openyamm_bloom":True,"openyamm_pulse":[.17,2.35]})
doc["materials"]=[mat]
for mesh in doc["meshes"]:
    for prim in mesh["primitives"]:
        prim["material"]=0
doc["buffers"][0]["byteLength"]=len(binary)
write_glb(args.output,doc,binary)
