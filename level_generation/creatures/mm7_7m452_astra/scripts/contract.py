from actor import *
import yaml,re
R=P.parents[2]
A=R/'assets_dev'
E=A/'engine'
render=E/'rendering'
ticks={}
for file in [render/'sprite_frame_data_common.yml',*(render/'sprite_frames/monsters'/f'm{n}.yml' for n in [456,460])]:
    for q,d in re.findall(r'sprite_name: "([^"]+)"\s+animation_length_raw: (\d+)',file.read_text()):
        ticks[q]=int(d)*8
out=open(O/'checks/contract.txt','w')
for alt in [False,True]:
    D=E/'layers/rise_of_baa' if alt else E/'data_tables'
    file=(D if alt else A/'worlds/mm7/models')/'actors.yml'
    if final:file=P/'work'/('baa.yml' if alt else 'actors.yml')
    def read(base):
        return [s.split('\t') for s in (D/(base+('.append' if alt else '')+'.txt')).read_text(errors='replace').splitlines() if s]
    units={q[2]:q for q in read('monster_data') if len(q)>27}
    descriptors={q[1]:q for q in read('monster_descriptors') if len(q)>18}
    table=yaml.safe_load(file.read_text())
    rows=[r for r in table['actors'] if r.get('model','').endswith('/mm7_7m452.glb')]
    assert len(rows)==9
    for row in rows:
        key=row['descriptor'];u=units[key];d=descriptors[key];an=row['animation']
        assert set(row['clips'].values())|{an['run'],an['cast']}<=set(body.clips)
        assert an['upper_body_root'] in names and an['look']=={'nodes':['B_Neck','B_Head'],'max_pitch_degrees':25,'max_yaw_degrees':45}
        assert row['attachments'][0]['node']=='Sword' and row['scale']==107.79
        assert u[24:28]==['0']*4 and u[17]=='Phys'
        assert d[13]==d[12] and ticks[d[13]]==128
        print(u[0],key,row['skin'],row['clips']['attack_melee'],an.get('events',{}),d[13],ticks[d[13]]/128,'s',u[17:19],'casts',u[24:28],'speed',u[13],'rates',*(round(int(u[13])/107.79*mul*body.length(c)/stride,3) for c,mul,stride in [('Walking',1,1.49),('Jog',2,2.1)]),file=out)
print('triangles',dict(zip(*[l.tolist() for l in np.unique(tags,return_counts=True)])),file=out)
print('bill triangles', {bill.j['materials'][m['material']]['name']:bill.j['accessors'][m['indices']]['count']//3 for m in bill.j['meshes'][0]['primitives']},file=out)
assert all(('TEXCOORD_0' in m['attributes'])==final for q in (g,bill) for m in q.j['meshes'][0]['primitives'])
print('joints',len(names),'maximum influences',np.count_nonzero(body.W,axis=1).max(),file=out)
for c in body.clips:
    t,W=g.world(c)
    end='Standing' if c in ['Hit','Attack','Fidget'] else 'Dead' if c=='Death' else c
    assert np.allclose(t,np.load(P/'work/clips.npz')[c+'|s'],atol=1.e-6)
    v=scene(W,len(t)-1)[0]
    v0=scene(g.world(end)[1],0)[0]
    err=np.max(np.abs(v-v0))
    print(c,len(t),t[-1],'end vs',end,'error m',err,file=out)
    assert err<.0001
out.close()
