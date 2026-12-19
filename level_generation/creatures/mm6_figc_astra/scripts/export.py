"""Embed the same maps as the Blender preview without flattening any ramps."""
def embed(glb,work):
    doc,data=glb.json,glb.bin
    P=work.parent
    assert len(doc['animations']) == 10
    for clip in doc['animations']:
        if clip['name'] == 'Attack':
            clip['extras'] = {'impact_s': 0.85}


    doc.update(materials=[], images=[], textures=[])
    def texture(stem):
        png = (P / 'textures' / (stem + '.png')).read_bytes()
        data.extend(bytes(-len(data) % 4))
        doc['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=len(png)))
        data.extend(png)
        index = len(doc['images'])
        doc['images'].append(dict(name=stem, mimeType='image/png', bufferView=len(doc['bufferViews']) - 1))
        doc['textures'].append(dict(source=index))
        return dict(index=index)

    mesh, = doc['meshes']
    assert len(mesh['primitives']) == 2
    for i, prim in enumerate(mesh['primitives']):
        assert doc['accessors'][prim['indices']]['count'] == (8486, 3512)[i] * 3
        stem = ('figc', 'figc_head')[i]
        prim['material'] = i
        doc['materials'].append(dict(
            name=('FighterChain_A', 'FighterChainHead_A')[i],
            pbrMetallicRoughness=dict(baseColorTexture=texture(stem + '_basecolor'),
                                      metallicRoughnessTexture=texture(stem + '_orm'), metallicFactor=1, roughnessFactor=1),
            normalTexture=texture(stem + '_normal'),
            extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0)))
    doc['buffers'][0]['byteLength']=len(data)
    glb.write(work / 'paint.glb')
