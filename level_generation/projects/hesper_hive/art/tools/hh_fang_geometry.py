"""Fit a real Ashjaw canine into the game's heavy ring shank, in its original resting pose."""
import copy
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

art = Path(__file__).resolve().parents[1]
repo = art.parents[3]
creatures = repo / 'level_generation/creatures'
sys.path.insert(0, str(creatures / 'hh_kreegan_claude/scripts'))
from glb import Glb

def components(points, faces):
    unique, weld = np.unique(points.round(6), axis=0, return_inverse=True)
    tri = weld.ravel()[faces]
    graph = coo_matrix((np.ones(tri.size), (tri.ravel(), tri[:, [1, 2, 0]].ravel())),
                       shape=(len(unique), len(unique)))
    _, labels = connected_components(graph, directed=False)
    return labels[tri[:, 0]]

hound = Glb(creatures / 'hh_hound_claude/source/hes_hound.glb')
hide = hound.doc['meshes'][0]['primitives'][0]
position = hound.accessor(hide['attributes']['POSITION'])
faces = hound.accessor(hide['indices']).astype(int).reshape(-1, 3)
labels = components(position, faces)
# This is the front ivory upper canine, distinct from the dark inner mouth and two eyes.
origin = (.014, .727, 1.140)
distance = {k: np.linalg.norm(position[np.unique(faces[labels == k])].mean(0) - origin) for k in np.unique(labels)}
tooth_faces = faces[labels == min(distance, key=distance.get)]
used, remap = np.unique(tooth_faces, return_inverse=True)
verts = position[used].astype(float)
normal = hound.accessor(hide['attributes']['NORMAL'])[used].astype(float)
centered = verts - verts.mean(axis=0)
_, _, axes = np.linalg.svd(centered, full_matrices=False)
local = centered @ axes.T
# Point the narrow end outwards and keep the widest end inside the cup.
extent = np.ptp(local[:,0])
ends = [(local[:,0] < local[:,0].min() + .28*extent), (local[:,0] > local[:,0].max() - .28*extent)]
widths = [np.linalg.norm(np.ptp(local[m,1:],axis=0)) for m in ends]
if widths[0] < widths[1]:
    axes[[0,1]] *= -1
    local = centered @ axes.T
if np.linalg.det(axes) < 0:
    axes[2] *= -1
    local = centered @ axes.T
axis = np.array([.86,.42,-.29]); axis /= np.linalg.norm(axis)
side = np.cross([0,1,0],axis); side /= np.linalg.norm(side)
up = np.cross(axis,side)
basis = np.stack([axis,side,up])
length = .54
scale = length/extent
local[:,0] -= local[:,0].min()
local = local * scale
# The trophy is the hound's fitted front canine, set at an angle in the ring's existing bezel.
local[:,1:] *= .62
teeth = local @ basis + [-.12,.487,.327]
tooth_normal = normal @ axes.T
tooth_normal[:,1:] /= .62
tooth_normal = tooth_normal @ basis
tooth_normal /= np.linalg.norm(tooth_normal,axis=1)[:,None]

ring = Glb(repo / 'assets_source/engine/world_items/models/item_item338.glb')
doc = ring.doc
base = doc['meshes'][0]['primitives'][0]
v = ring.accessor(base['attributes']['POSITION'])
f = ring.accessor(base['indices']).astype(int).reshape(-1,3)
island = components(v,f)
major = np.unique(island, return_counts=True)
band = major[0][major[1].argmax()]

def add(template, data):
    index = len(doc['accessors'])
    doc['accessors'].append(copy.deepcopy(doc['accessors'][template]))
    ring.set_accessor(index, data)
    return index

def indexed(template, indices, material):
    return {'attributes': dict(template['attributes']),
            'indices': add(template['indices'], indices.ravel()), 'material': material}

shank = indexed(base, f[island == band], 0)
cup = indexed(base, f[island != band], 1)
fang = {'attributes': {'POSITION': add(base['attributes']['POSITION'], teeth),
                      'NORMAL': add(base['attributes']['NORMAL'], tooth_normal)},
        'indices': add(base['indices'], remap.ravel()), 'material': 2}
doc['nodes'] = [{'name': 'Ashjaws_Fang', 'mesh': 0}]
doc['scenes'] = [{'nodes': [0]}]
doc['meshes'] = [{'name': 'Dark ring and original Ashjaw canine', 'primitives': [shank, cup, fang]}]
doc['materials'] = [{'name': name, 'pbrMetallicRoughness': {'baseColorFactor': rgba,
                     'roughnessFactor': rough, 'metallicFactor': metal}}
                    for name,rgba,rough,metal in [('Blackened bone',[.046,.026,.023,1],.55,.06),
                    ('Basalt bronze socket',[.22,.082,.031,1],.38,.68),('Ashjaw ivory',[.65,.44,.22,1],.49,0)]]
doc.pop('extensions',None)
doc.pop('extensionsUsed',None)
out = art / 'ui/work/fang/meshy/hh_fang_st_v1/model_urls_glb.glb'
out.parent.mkdir(parents=True,exist_ok=True)
ring.save(out)
sheet = Image.open(art / 'ui/raw/hh_boss_relics_v1.png').convert('RGBA')
# The original transparent sheet places each isolated relic in one third.
crop = sheet.crop((2*sheet.width//3, 0, sheet.width, sheet.height))
crop = crop.crop(crop.getchannel('A').getbbox())
crop.save(art / 'ui/finished/hh_fang_master.png')
print('Ashjaw canine:',len(tooth_faces),'triangles from a single tooth, shank:',len(f),'triangles')
