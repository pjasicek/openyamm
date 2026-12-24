"""Throwaway assembly for looking: folded cloth + parts + head + beard -> work/peek.blend; 'low' takes the coarse versions."""
import bpy, sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]; Z=np.load(P/'work/folds.npz'); low='low' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def take(f,ok):
    with bpy.data.libraries.load(str(P/f'work/{f}.blend')) as (a,b): b.objects=[n for n in a.objects if ok(n)]
    for o in b.objects: sc.collection.objects.link(o)
for n,c in (('jumper',(.62,.60,.56,1)),('trousers',(.10,.42,.20,1))):
    me=bpy.data.meshes.new(n); me.from_pydata(Z[n+'_v'].tolist(),[],[tuple(int(i) for i in f if i>=0) for f in Z[n+'_f']]); [setattr(p,'use_smooth',True) for p in me.polygons]
    m=bpy.data.materials.new(n+'_c'); m.diffuse_color=c; me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(n,me))
take('head',lambda x:True)
for f in ('parts','beard'): take(f,lambda x:x.endswith('_low')==low or (low and x in('Boot.L','Boot.R')))
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/peek.blend'))
