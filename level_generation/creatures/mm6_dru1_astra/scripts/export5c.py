"""Preserve all clip and variant bindings. The original merged shadow ends with its head."""
from druid5c import *

def export():
    assert sha(new)=='da27ddec83ff94fc7040a1878243f37b9c098e6a5100aefd98efad41ebac281b'
    g=Glb(new)
    edits={}
    source=Glb(backup)
    for k,_,_,_,ids in attributes(Glb(v4),source):
        if k<4:continue
        l=k-4
        head,faces,v,t=assemble(l,g,edits,change,colour)
        orig=readlevel(l)[0]
        sp,s,st=raw(g,k,0)
        first=source.json['meshes'][l]['primitives'][0]['indices']
        count=source.json['accessors'][first]['count']//3
        assert len(st)==count+len(raw(source,l,1)[2])
        # Preserve the body's original per-level shadow inset and weld the matching neck ring.
        s['POSITION']+=gltf((v[ids]-orig[ids])*.001)
        shift=vertex_normals(v,t)*[0,2,4,7][l]
        sh=head.copy()
        idx=cKDTree(v).query(blender(head['POSITION'])*1000)[1]
        assert np.array_equal(idx[faces],t)
        sh['POSITION']=head['POSITION']-gltf(shift[idx]*.001)
        for i in range(1518,1534):
            sh['POSITION'][idx==i]=s['POSITION'][ids==i][0]
        a,f=merge([subset(s,st[:count]),(sh,faces)])
        mesh_edit(g,sp,a,f,edits)
        print('level',l,len(f),flush=True)
        if l==0:assert len(f)<=12900
    replace_views(g,edits)
    g.write(candidate)
    print(candidate,sha(candidate),flush=True)

if __name__=='__main__':export()
