"""Area-weighted regional means in the delivered atlases, including each clothing dye."""
from fix4c import *
from texels import sample as atlas_sample

def means(g,folder=proof):
    # All other regions have the same corners, UVs and texture payloads as v2.
    report=json.loads((out/'lods/means.json').read_text())
    atlas=np.load(w/'head_uv.npz')
    tags=atlas['tags']
    names=np.select([tags=='Hair',np.isin(tags,['Neck','Skin']),
                     np.isin(tags,['Eye','Iris','Pupil','Limbus','Lash'])],
                    ['hair','neck','eyes'],default='face')
    f,pt,ok=atlas_sample('head',1024)
    tree=cKDTree(pt[ok])
    source=names[f[ok]]
    for l in range(4):
        for i in [1,2]:
            if i==1 and l<2:continue
            pr=g.json['meshes'][l]['primitives'][i]
            mat=g.json['materials'][pr['material']]
            rgb=np.asarray(img(g,mat['pbrMetallicRoughness']['baseColorTexture']['index']))
            a,t,v=geometry(g,pr)
            xyz=blender(a['POSITION'])[t]*1000.
            uv=a['TEXCOORD_0'][t].astype(float)*rgb.shape[1::-1]
            owner,b=chart(uv,rgb.shape[:2])
            valid=owner>=0
            faces=owner[valid]
            e=xyz[:,1:]-xyz[:,:1]
            area=norm(np.cross(e[:,0],e[:,1]),axis=1)
            density=area/abs(np.linalg.det(uv[:,1:]-uv[:,:1]))
            weight=density[faces]
            if i==1:
                xyz=np.einsum('ij,ijk->ik',b[valid],xyz[faces])
                tags=source[tree.query(xyz)[1]]
                values={'rgb':rgb[valid]}
            else:
                q=classify(v[t])
                assert (q>0).all()
                tags=np.array(['','cloak outside','cloak lining','cloak outside',
                               'hood','cloak lining','hood'])[q[faces]]
                values={}
                for mapping in pr['extensions']['KHR_materials_variants']['mappings']:
                    mat=g.json['materials'][mapping['material']]
                    ramps=mat['extras']['openyamm_region_ramps']
                    dye=ramp(rgb[valid][:,None],np.array([[[255,0,0]]]),ramps)[:,0]
                    values[mat['name'].replace('_cloth','').split('_LOD')[0]]=dye
            for name in np.unique(tags):
                take=tags==name
                y={k:np.average(v[take],weights=weight[take],axis=0).tolist() for k,v in values.items()}
                record=report[name]
                if l:
                    y['max_channel_pct']=max(abs(np.array(y[k])/record['0'][k]-1).max() for k in values)*100
                    y['texels']=int(take.sum())
                    print(l,name,round(y['max_channel_pct'],3),flush=True)
                record[str(l)]=y
    (folder/'means.json').write_text(json.dumps(report,indent=2)+'\n')
    worst=max(v[str(l)]['max_channel_pct'] for v in report.values() for l in (1,2,3))
    assert worst<3,worst
    return worst
if __name__=='__main__':means(Glb(job/'candidate.glb'))
