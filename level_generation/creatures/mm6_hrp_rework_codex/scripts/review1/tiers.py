"""Resolve the three material mappings and their linear ramps for the Workbench diagnostic copies."""
import copy
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image

project=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(project/'scripts'))
from glb import Glb,png
w=project/'work/review1'
folder=w/'posed'
folder.mkdir(exist_ok=True)
for path in map(Path,sys.argv[1:]):
    for tier in range(3):
        g=Glb(path)
        doc=g.doc
        prepared=set()
        for mesh in doc['meshes'][:4]:
            for prim in mesh['primitives']:
                mid=prim['material']
                for entry in prim.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):
                    if tier in entry['variants']:mid=entry['material']
                prim['material']=mid
                prim.pop('extensions',None)
                if mid in prepared:continue
                prepared.add(mid)
                mat=doc['materials'][mid]
                ex=mat.get('extras',{})
                if not ex.get('openyamm_region_ramps'):continue
                ref=mat['pbrMetallicRoughness']['baseColorTexture']
                tex=doc['textures'][ref['index']]
                image=g.image(tex['source']).convert('RGB')
                mask=g.image(doc['textures'][ex['openyamm_region_mask']['index']]['source']).convert('RGBA')
                raw=np.asarray(image,dtype='f4')/255
                linear=np.where(raw<=.04045,raw/12.92,((raw+.055)/1.055)**2.4)
                lum=linear@np.array([.2126,.7152,.0722],dtype='f4')
                strength=np.asarray(mask.resize(image.size,Image.Resampling.NEAREST),dtype='f4')/255
                for c,ramp in enumerate(ex['openyamm_region_ramps']):
                    lo,hi=ramp['range']
                    t=np.clip((lum-lo)/max(hi-lo,.0001),0,1)*15
                    i=t.astype('i');f=(t-i)[...,None]
                    colors=np.asarray(ramp['colors'],dtype='f4')
                    tint=colors[i]*(1-f)+colors[np.minimum(i+1,15)]*f
                    mix=strength[...,c:c+1]
                    linear=linear*(1-mix)+tint*mix
                rgb=np.where(linear<=.0031308,12.92*linear,1.055*np.maximum(0,linear)**(1/2.4)-.055)
                doc['images'].append(copy.deepcopy(doc['images'][tex['source']]))
                index=len(doc['images'])-1
                g.set_image(index,png((255*rgb).round().clip(0,255).astype('u1')),mat['name']+'_ramp_preview')
                doc['textures'].append({**tex,'source':index})
                ref['index']=len(doc['textures'])-1
        loc=folder/f'{path.stem}-{tier+556}'
        loc.mkdir(exist_ok=True)
        for lod in (2,3):
            doc=g.doc
            node=next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
            node['mesh']=doc['meshes'][0]['extras']['openyamm_lods'][lod-1]
            g.save(loc/f'lod{lod}.glb')
        for lod in (0,1):
            for original in (folder/f'signed-{tier+556}').glob(f'lod{lod}_*.png'):
                dest=loc/original.name
                if not dest.exists():dest.symlink_to(original)
