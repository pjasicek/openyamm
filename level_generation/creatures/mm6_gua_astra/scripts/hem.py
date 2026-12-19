"""Lift the return inside the skirt. Retain the exact prepaint triangles, corner UVs and weights."""
import bpy,sys,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
import check,mesh,fairing
w=P/'work'
d=dict(np.load(w/'bound.npz'))
v,t,tag=d['v']*1000,d['tri'],d['tag']
ring=np.r_[2588:2604,3387:3403]
assert np.all((v[ring,2]>750)&(v[ring,2]<785))
strip=(tag=='Trousers')&(v[t,2].min(1)>750)&np.isin(t,ring).any(1)
# Left loop in mm, fitted under the binding across every posed pelvis frame.
# Narrow the top at full shear and ease the next row into the existing knee.
loop=np.array([[ 94.05803747475, 13.           ,817.           ],
 [122.67532140017, 14.10074404436,817.           ],
 [138.65206187712, 20.30966505852,817.           ],
 [169.46802036921, 37.54330507806,817.           ],
 [170.38550290042, 40.83802708895,817.           ],
 [170.61379247538, 56.03777839697,817.           ],
 [148.5199674964 , 73.50638588576,819.           ],
 [135.79876014744, 78.53531103653,820.           ],
 [ 78.43233257532, 79.36943850914,821.           ],
 [ 47.83903732896, 72.69026476433,821.           ],
 [ 32.19807565212, 63.95145442345,821.           ],
 [ 12.71865795142, 50.76085890422,820.           ],
 [ 12.6561797224 , 41.23601932817,819.           ],
 [ 14.79129561132, 31.66999303486,818.           ],
 [ 32.0159098506 , 18.93880362012,817.           ],
 [ 51.70972064137, 14.           ,817.           ]])
v[ring]=np.vstack([loop,loop*[-1,1,1]])
v[ring+16,1]+=np.tile([15,14,10,3,0,0,0,0,0,0,0,0,0,5,10,14],2)
v[2583:2588,2]=[820,820,820,820,828]
# The turn from the underside into the leg is a crease.
me=bpy.data.meshes.new('Guard')
me.from_pydata((v/1000).tolist(),[],t.tolist())
me.update()
assert not me.validate()
sharp=set(map(tuple,d['sharp']))
for f in me.polygons:f.use_smooth=True
for e in me.edges:
    if all(i in ring for i in e.vertices):sharp.add(e.key)
    e.use_edge_sharp=e.key in sharp
me.update()
mesh.V.extend([x.co*1000 for x in me.vertices])
mesh.parts.extend(tag)
stats=check.topology(me)
v=np.array([p.co[:] for p in me.vertices])
smooth=np.isin(tag,['Dome','Coif','Trousers','Sleeve','Arm','Shoe','Hauberk','Skirt'])&~strip
stats['dihedrals']=fairing.angles(v*1000,t[smooth],fairing.pairs(v,t[smooth],tag[smooth],sharp))
print(stats['dihedrals'])
stats['moved']=int(np.count_nonzero(np.any(v!=d['v'],1)))
stats['strip_faces']=int(strip.sum())
assert stats['moved']==51 and strip.sum()==78
normals=np.array([n.vector[:] for n in me.corner_normals]).reshape(-1,3,3)
moved=np.where(np.any(v!=d['v'],1))[0]
affected=np.isin(t,np.unique(t[np.isin(t,moved).any(1)]))
d['normals'][affected]=normals[affected]
np.savez(w/'hem.npz',**{**d,'sharp':sorted(sharp),'v':v,'strip':strip})
(P/'review/s4/bind.json').write_text(json.dumps(stats,indent=2))
assert not any(stats[k] for k in ['nonmanifold_edges','nonmanifold_vertices','reversed_triangles','loose',
                                    'inconsistent','zero_area','self_intersections','inside_faces'])
assert all(not x['over_35'] for x in stats['dihedrals'].values())
assert stats['triangles']==11948 and stats['connected'] and stats['component_volumes_m3'][0]>0
