"""Compare both GLB contracts, including the actual primitive-to-variant assignments."""
from review4 import Glb,Model,P,work,body,staff4,out,ext,read,np
import json,hashlib
lines=['# Sorcerer GLB comparison','',
       'Before comes from the two saved source files in `work/before_install`. After comes from `export`. '
       'Indices are zero based. Positions are in glTF millimetres. A dash means absent.','']
def fmt(x):return ', '.join(f'{v:.3f}' for v in x)
def table(header,records):
    lines.extend([' | '.join(header),' | '.join(['---']*len(header))])
    lines.extend(' | '.join(map(str,row)) for row in records)
    lines.append('')
def nodes(g):
    j=g.json
    n=j['nodes']
    model=Model(g)
    matrices=model.world({})
    joint=list(model.joints)
    parents={child:i for i,a in enumerate(n) for child in a.get('children',[])}
    data={}
    for i,node in enumerate(n):
        name=node['name']
        parent=n[parents[i]]['name'] if i in parents else 'scene'
        role='mesh '+str(node['mesh']) if 'mesh' in node else 'node'
        if i in joint:role='joint '+str(joint.index(i))
        matrix=matrices[i]
        rel=np.linalg.inv(matrices[parents[i]])@matrix if i in parents else matrix
        data[name]=dict(index=i,role=role,parent=parent,local=rel.tolist(),world=matrix.tolist())
    assert len(data)==len(n)
    return data
def node_text(entry):
    if not entry:return '–'
    return f"{entry['index']} · {entry['role']} under {entry['parent']} · {fmt(np.array(entry['world'])[:3,3]*1000)}"
def actions(g):
    result={}
    for a in g.json.get('animations',[]):
        times=Model(g).clip_times(a['name'])
        count=len(a['channels'])
        result[a['name']]=f'{times[0]:.3f}–{times[-1]:.6f} s · {len(times)} times · {count} channels'
    return result
def materials(g):
    j=g.json
    def desc(ref):
        if not ref:return '–'
        img=read(g,ref)
        return f"{ref['index']} · {img.shape[1]}×{img.shape[0]}"
    for i,m in enumerate(j['materials']):
        p=m['pbrMetallicRoughness']
        e=m.get('extras',{})
        yield (i,m['name'],desc(p.get('baseColorTexture')),desc(m.get('normalTexture')),
               desc(p.get('metallicRoughnessTexture')),desc(e.get('openyamm_region_mask')),
               len(e.get('openyamm_region_ramps',[])),p.get('metallicFactor',1),p.get('roughnessFactor',1))
def maps(g):
    j=g.json
    for i,mesh in enumerate(j['meshes']):
        for k,p in enumerate(mesh['primitives']):
            rows=p.get('extensions',{}).get(ext,{}).get('mappings',[])
            remap={t:r['material'] for r in rows for t in r['variants']}
            yield i,mesh.get('name','–'),k,j['accessors'][p['indices']]['count']//3,p.get('material','–'),*(remap.get(t,'–') for t in range(3))
details={}
for stem,new in [('mm6_sor1',body),('mm6_sor1_staff',staff4)]:
    path=work/'before_install'/(stem+'.glb')
    before=Glb(path)
    lines.extend(['## '+path.name+' → '+stem+'_astra.glb',''])
    details[stem]={}
    a,b=nodes(before),nodes(new)
    lines.extend([f'{len(a)} → {len(b)} nodes. Each entry gives the node number, role, parent and world bind origin. '
        'The final column compares the full local matrices at 0.000001 tolerance. '
        'The [raw comparison](contracts.json) includes both 4×4 matrices for each node.',''])
    def status(n):
        if n not in a:return 'added'
        if n not in b:return 'removed'
        return 'same' if np.allclose(a[n]['local'],b[n]['local'],atol=1e-6,rtol=0) else 'changed'
    table(['Node','Before','After','Local transform'],[(n,node_text(a.get(n)),node_text(b.get(n)),status(n)) for n in dict.fromkeys([*a,*b])])
    sockets=[n for n in dict.fromkeys([*a,*b]) if n.startswith('Socket_') or n=='B_Staff']
    def xyz(d,n):return fmt(np.array(d[n]['local'])[:3,3]*1000) if n in d else '–'
    table(['Socket or mounting frame','Before relative to parent','After relative to parent'],[(n,xyz(a,n),xyz(b,n)) for n in sockets])
    oldclips,newclips=actions(before),actions(new)
    if newclips or oldclips:
        lines.extend(['All retained clip names have new motion. Strike is the new melee action.',''])
        table(['Clip','Before','After'],[(n,oldclips.get(n,'–'),newclips.get(n,'–')) for n in dict.fromkeys([*oldclips,*newclips])])
    else:lines.extend(['No skeleton, sockets or animation in either attachment. The body supplies the grip and gem socket.',''])
    for side,g,nd,file in [('Before',before,a,path),('After',new,b,P/'export'/(stem+'_astra.glb'))]:
        j=g.json
        variants=[v['name'] for v in j['extensions'][ext]['variants']]
        assert variants==['sor1_a','sor1_b','sor1_c']
        details[stem][side]=dict(sha256=hashlib.sha256(file.read_bytes()).hexdigest(),bytes=file.stat().st_size,
              nodes=nd,materials=j['materials'],variants=variants,actions=actions(g))
        lines.extend(['### '+side+f' · {file.stat().st_size:,} bytes','',
            'Entries give texture number and dimensions. The full material records include ramp colours and ranges.',''])
        table(['ID','Material','Base','Normal','ORM','Mask','Ramps','Metal','Roughness'],materials(g))
        table(['Mesh','Name','Primitive','Triangles','Default',*variants],maps(g))
(out/'contracts.json').write_text(json.dumps(details,indent=2,default=int)+'\n')
(out/'changes.md').write_text('\n'.join(lines))
print('Compared',len(details),'pairs')
