src=open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus/scripts/low.py').read().replace("Path(__file__).resolve().parents[1]","Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus')")
i=src.index("cut(O['Tunic']"); exec(src[:i])
def islands(name, n):
    bm = bmesh.new(); bm.from_mesh(O[name].data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); left=set(bm.faces); drop=[]; k=[]
    while left:
        st=[left.pop()]; comp=[]
        while st:
            f=st.pop(); comp.append(f)
            for e in f.edges:
                for q in e.link_faces:
                    if q in left: left.discard(q); st.append(q)
        k.append(len(comp))
        if len(comp)<n: drop+=comp
    nm=sum(1 for e in bm.edges if len(e.link_faces)>2); print('islands',sorted(k)[-6:],len(k),'nonmanifold',nm); bmesh.ops.delete(bm, geom=drop, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(O[name].data); bm.free()
islands('Skin',400)
j=src.index("def face_d"); exec(src[j:src.index("collapse('Skin'")])
base=O['Skin'].data.copy(); col=bpy.context.scene.collection
for kk,(inv,fac) in enumerate(((None,0),(0,.0004),(1,.0004),(1,.05),(0,.05))):
    o=bpy.data.objects.new(f'T{kk}',base.copy()); col.objects.link(o); O[f'T{kk}']=o
    f=None if inv is None else (face_d if inv==0 else (lambda c:1-face_d(c)))
    collapse(f'T{kk}',1750,f,fac); print(kk,inv,fac,len(o.data.polygons)); o.location.x=kk*.3-.6
    for p in o.data.polygons: p.use_smooth=True
for n,o in O.items():
    if not n.startswith('T') or n.startswith('Ta') or n.startswith('Tu'): o.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/dbg.blend'))
