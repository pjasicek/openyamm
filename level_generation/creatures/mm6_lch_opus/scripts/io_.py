"""Blender side: save and load meshes as npz, make objects."""
import bpy, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; W = P / 'work'
def obj(name, v, f, col=(.6, .55, .45), smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, x)) for x in v], [], f); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.get(name.split('.')[0]) or bpy.data.materials.new(name.split('.')[0]); m.diffuse_color = (*col, 1); me.materials.append(m)
    for p in me.polygons: p.use_smooth = smooth
    return o
