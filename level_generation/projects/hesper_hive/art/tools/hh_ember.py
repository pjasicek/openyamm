"""Build the dropped Crucible Ember from its inventory painting using the native ground-item relief."""
from pathlib import Path
import sys

import bpy
import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
REPO = PROJECT.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/props/items_claude/scripts'))
import build_icon_relief as item

icon = PROJECT / 'art/ui/install/icons_x2/hh_ember.png'
output = PROJECT / 'art/ui/work/ember'
output.mkdir(parents=True, exist_ok=True)
item.pl.WORK = str(output)
item.pl.reset()
alpha = item.alpha_of(str(icon))
y, x = np.nonzero(alpha >= 0.5)
entry = {'opaque_box': [x.min(), y.min(), x.max() + 1, y.max() + 1], 'canvas': alpha.shape[::-1]}
mesh = item.relief(alpha, entry, item.TEMPLATES['lumps'])
material = bpy.data.materials.new('Crucible Ember')
material.use_nodes = True
tree = material.node_tree
surface = next(node for node in tree.nodes if node.type == 'BSDF_PRINCIPLED')
paint = tree.nodes.new('ShaderNodeTexImage')
paint.image = bpy.data.images.load(str(icon), check_existing=True)
tree.links.new(paint.outputs['Color'], surface.inputs['Base Color'])
tree.links.new(paint.outputs['Color'], surface.inputs['Emission Color'])
surface.inputs['Emission Strength'].default_value = 0.55
surface.inputs['Roughness'].default_value = 0.74
ember = item.pl.to_object('hh_ember', mesh, [material], 55)
item.pl.export(ember, 'hh_ember')
