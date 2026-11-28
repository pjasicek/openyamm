"""Build the standard review viewer with the actual Hesper tier colours and socket attachments."""
import argparse
import copy
import hashlib
import io
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image

arg=argparse.ArgumentParser(description=__doc__)
arg.add_argument("project",type=Path)
p=arg.parse_args().project.resolve();repo=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(repo/"tools"),str(p.parent/"claude_shared")]
from build_actor_lods import read_glb, write_glb
from split_attachment import add_view
from region_variants import srgb_to_linear
view=p/"review/viewer";view.mkdir(exist_ok=True)
template=p.parent/"mm9_ram_claude/review/viewer"
title="Cinderling and Crucible Mother" if "cinderling" in p.name else "Pyre-Gog and High Pyre"
imp="cinderling" in p.name
family=p.name.removesuffix("_claude")
page=(template/"index.html").read_text()
page=re.sub(r"<title>.*?</title>",f"<title>{title}</title>",page)
page=re.sub(r"<header>.*?</header>",f"<header><h1>{title}</h1></header>",page,flags=re.S)
page=page.replace("48 fps","30 fps").replace('"48"','"30"').replace("192 fps","120 fps").replace('"192"','"120"')
page=page.replace("Native source poses","Animation markers").replace("Native reference view","Appearance reference")
page=page.replace("Original sprite at the nearest source pose","HD character design reference").replace('data-view="rear">Below','data-view="rear">¾ back')
(view/"index.html").write_text(page)
script=(template/"review.js").read_text().replace("MM9 Ram",title).replace("mm9:lobber",family)
script=script.replace("mm6-natm-claude",family).replace("mm9_lobber_claude",family).replace("barbarian_",family+"_")
script=script.replace("[48,192]","[30,120]").replace("rear:[-0.5,-0.75,0.9]","rear:[-0.5,0.22,-1]")
camera={"body":[0,.73 if imp else .88,0,3.15 if imp else 3.7],
        "head":[0,.66 if imp else 1.25,.33 if imp else .49,.94 if imp else 1.39],
        "arms":[0,.65 if imp else .91,.18,2.4],"shoulders":[0,.87 if imp else 1.23,0,2.3],
        "skirt":[0,.53 if imp else .74,.21,2],"feet":[0,.16,.06,1.65]}
script=re.sub(r"const focuses = .*?;", "const focuses = "+json.dumps(camera)+";",script,count=1)
script=script.replace("['Front','¾ front','Right profile','¾ back','Back']","['Front','¾ front','Left profile','Right profile','Back']")
script=script.replace("let loadSerial = 0;", "let loadSerial = 0;\nconst animatedMaterials = new Set();")
script=script.replace("model=gltf.scene;","""model=gltf.scene;
  animatedMaterials.clear();
  model.traverse(object => {
    for (const material of [].concat(object.material || [])) {
      if (material.userData.openyamm_uv_scroll || material.userData.openyamm_pulse) animatedMaterials.add(material);
    }
  });""")
script=script.replace("model.updateMatrixWorld(true);", """for (const material of animatedMaterials) {
    const scroll = material.userData.openyamm_uv_scroll, pulse = material.userData.openyamm_pulse;
    if (scroll) {
      for (const map of [material.map, material.emissiveMap]) if (map) map.offset.set(time * scroll[0], time * scroll[1]);
    }
    if (pulse) material.emissiveIntensity = 1 + pulse[0] * Math.sin(2 * Math.PI * time / pulse[1]);
  }
  model.updateMatrixWorld(true);""")
(view/"review.js").write_text(script)
feedback=view/"feedback/user_feedback.json";feedback.parent.mkdir(exist_ok=True)
if not feedback.exists() or json.loads(feedback.read_text())=={"feedback":[]}:
    feedback.write_text('{"findings":[]}\n')
cfg=json.loads((p/"textures/body_ramps.json").read_text())
aliases=cfg["variants"];entry=cfg["materials"][0]
norm=lambda x:np.where(x<=.0031308,12.92*x,1.055*np.maximum(x,0)**(1/2.4)-.055)
base=np.asarray(Image.open(p/"textures/body_base.png").convert("RGB"),np.float32)/255
base=srgb_to_linear(base).astype(np.float32);lum=base@np.array([.2126,.7152,.0722],np.float32)
mask = Image.open(p/"textures/body_region_mask.png").convert("RGBA")
# The fourth channel is a region weight. Resampling it as opacity would erase flesh and heat where it is zero.
weights = np.stack([np.asarray(band.resize((base.shape[1],base.shape[0]), Image.Resampling.BILINEAR),
                               dtype=np.float32) for band in mask.split()], axis=-1) / 255
labels=(["Cinderling","Ember Imp","Crucible Imp","Crucible Mother"] if "cinderling" in p.name
        else ["Pyre-Gog","Pyre-Magog","Pyre Zealot","The High Pyre"])
silvers=([.89,.19,.023],[.92,.63,.05],[.91,.83,.54],[.98,.87,.55])


def append_map(d,b,data,name):
    index=len(d.setdefault("images",[]));d["images"].append({"name":name,"mimeType":"image/png","bufferView":add_view(d,b,data)})
    d.setdefault("textures",[]).append({"source":index})
    return {"index":len(d["textures"])-1}


def append_static(d,b,path,socket,skin):
    prop,raw=read_glb(path);source=prop["meshes"][0]
    offset={}
    for name in ["bufferViews","accessors","samplers","images","textures","materials"]:
        offset[name]=len(d.setdefault(name,[]))
    for v in prop["bufferViews"]:
        start=v.get("byteOffset",0)
        add_view(d,b,raw[start:start+v["byteLength"]],v.get("target"))
    for a in copy.deepcopy(prop["accessors"]):
        a["bufferView"]+=offset["bufferViews"];d["accessors"].append(a)
    for im in copy.deepcopy(prop.get("images",[])):
        im["bufferView"]+=offset["bufferViews"];d["images"].append(im)
    d["samplers"].extend(copy.deepcopy(prop.get("samplers",[])))
    for t in copy.deepcopy(prop.get("textures",[])):
        t["source"]+=offset["images"]
        if "sampler" in t:t["sampler"]+=offset["samplers"]
        d["textures"].append(t)
    for m in copy.deepcopy(prop.get("materials",[])):
        for container in (m,m.get("pbrMetallicRoughness",{})):
            for key,v in container.items():
                if key.endswith("Texture") and isinstance(v,dict):
                    v["index"]+=offset["textures"]
        d["materials"].append(m)
    variants=[v["name"] for v in prop.get("extensions",{}).get("KHR_materials_variants",{}).get("variants",[])]
    primitives=copy.deepcopy(source["primitives"])
    for prim in primitives:
        overrides=prim.pop("extensions",{}).get("KHR_materials_variants",{}).get("mappings",[])
        if skin in variants:
            prim["material"]=next((m["material"] for m in overrides if variants.index(skin) in m["variants"]),prim["material"])
        prim["material"]+=offset["materials"];prim["indices"]+=offset["accessors"]
        prim["attributes"]={k:v+offset["accessors"] for k,v in prim["attributes"].items()}
    mesh=len(d["meshes"]);d["meshes"].append({"name":path.stem,"primitives":primitives})
    parent=next(n for n in d["nodes"] if n.get("name")==socket)
    parent.setdefault("children",[]).append(len(d["nodes"]))
    d["nodes"].append({"name":path.stem,"mesh":mesh})


models=[];clips={}
for tier,(alias,label) in enumerate(zip(aliases,labels)):
    doc,raw=read_glb(p/"work/body_lod0.glb");b=bytearray(raw)
    color=base.copy()
    for channel,ramp in enumerate(entry["ramps"][alias]):
        lo,hi=ramp["range"];stops=np.asarray(ramp["colors"],np.float32)
        t=np.clip((lum-lo)/(hi-lo),0,1)*15;i=np.minimum(t.astype(np.int16),14);blend=(t-i)[...,None]
        target=stops[i]*(1-blend)+stops[i+1]*blend
        w=weights[...,channel,None];color=color*(1-w)+target*w
    out=io.BytesIO();Image.fromarray(np.uint8(np.clip(norm(color)*255,0,255))).save(out,format="PNG")
    material=doc["materials"][0];material["pbrMetallicRoughness"]["baseColorTexture"]=append_map(doc,b,out.getvalue(),alias)
    material.update(emissiveTexture=append_map(doc,b,(p/"textures/body_emission.png").read_bytes(),"Heat"),
                    emissiveFactor=silvers[tier])
    material.setdefault("extras", {})["openyamm_pulse"] = [.16, 2.7]
    if "pyregog" in p.name:
        append_static(doc,b,p/"export/hh_pyregog_orb.glb","Socket_Orb",alias)
        if tier==3:append_static(doc,b,p/"export/hh_pyregog_crown.glb","Socket_Crown",alias)
    elif tier==3:
        append_static(doc,b,p/"export/hh_cinderling_crucible.glb","Socket_Back",alias)
    doc["buffers"][0]["byteLength"]=len(b);target=view/(alias+".glb");write_glb(target,doc,b)
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    models.append({"id":alias,"label":label,"url":target.name+"?v="+digest[:12],"revision":"hesper-hive-1","sha256":digest})
    if not clips:
        for action in doc["animations"]:
            name=action["name"]
            duration=max(doc["accessors"][s["input"]]["max"][0] for s in action["samplers"])
            clips[name]={"label":name,"duration":duration,"mode":"loop" if name in ["Standing","Walking","Running","Fidget"] else "once",
                         "provenance":"Local Mixamo motion fitted to the creature rig","anchors":[{"time":0,"label":name,"phase":"HD design",
                             "source_images":["../../references_hd/"+image+".png" for image in
                                              ("01_front","00_three_quarter","03_left","04_right","02_back")]}]}
manifest={"revision":"hesper-hive-1","model":models[0]["url"],"model_sha256":models[0]["sha256"],"default_model":aliases[0],
          "models":models,"clips":clips,"default_clip":"Standing","feedback":"feedback/user_feedback.json"}
(view/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
