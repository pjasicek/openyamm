"""Equal-scale crops under identical lighting. Sample the embedded textures on both actors."""
from swatches import *
import io,json
from takes import Glb
import plates
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from tier_textures import LUMA,apply
from texels import sample
out=folder/'s5'
def decode(path):
    glb=Glb(path)
    doc=glb.json
    def pixels(ref):
        image=doc['images'][doc['textures'][ref['index']]['source']]
        view=doc['bufferViews'][image['bufferView']]
        k=view.get('byteOffset',0)
        return np.array(Image.open(io.BytesIO(glb.bin[k:k+view['byteLength']])))
    vertices,faces,normals,uv,kind,images,relief=[],[],[],[],[],[],[]
    for j,p in enumerate(doc['meshes'][0]['primitives']):
        m=doc['materials'][p['material']]
        attr={k:glb.accessor(i) for k,i in p['attributes'].items()}
        t=glb.accessor(p['indices']).astype(int).reshape(-1,3)
        faces.append(t+sum(map(len,vertices)))
        vertices.append(attr['POSITION'][:,[0,2,1]]*[1000,-1000,1000])
        normals.append((attr['NORMAL'][:,[0,2,1]]*[1,-1,1])[t])
        uv.append(attr['TEXCOORD_0'][t])
        kind.append(np.full(len(t),j))
        images.append((pixels(m['pbrMetallicRoughness']['baseColorTexture']),
                       pixels(m['extras']['openyamm_region_mask']),{'aa':m['extras']['openyamm_region_ramps']}))
        relief.append(pixels(m['normalTexture']))
    return tuple(np.concatenate(a) for a in (vertices,faces,normals,uv,kind)),images,relief

def check_dyes(before,after,dest=out):
    cfg=json.loads((P/'textures/graded/ramps.json').read_text())
    losses={}
    for i,part in enumerate(('body','head')):
        old,mask,_=before[1][i]
        new=after[1][i][0]
        ao=np.load(work/f's5/{part}_relief.npy')[:,:,0]
        valid=sample(part,len(ao))[2]
        # Compare exactly the same covered, deeply occluded texels in both exports.
        k=valid&(mask[:,:,i]==255)&(ao<.7)
        assert k.sum()>1000
        dye=mask[k]/255
        a,b=old[k]/255,new[k]/255
        values={}
        for name,ramp in cfg['materials'][i]['ramps'].items():
            ratio=(apply(b,dye,ramp)@LUMA).mean()/(apply(a,dye,ramp)@LUMA).mean()
            values[name]=round(100*(1-ratio),2)
        assert len(values)==9 and min(values.values())>0
        losses[part]=dict(count=int(k.sum()),darker_pct=values)
    (dest/'dyes.json').write_text(json.dumps(losses,indent=2))

if __name__=='__main__':
    candidate=P/'export/mm7_m342.glb' if 'final' in sys.argv else work/'s5/preview.glb'
    woman=decode(candidate)
    # Use the shared position ring of the original unsplit mesh for the seam test.
    plates.out=out
    plates.seam(model(),[(a,b,{plates.looks[0]:r['aa']}) for a,b,r in woman[1]])
    compare=[('m342 installed',decode(work/'s5/installed.glb')),('m342 candidate',woman),
             ('m352',decode(P.parents[2]/'assets_source/worlds/mm7/models/mm7_m352.glb'))]
    check_dyes(compare[0][1],woman)
    for name,w,h,span,angle,center,man in [
        ('face',548,516,191,0,[0,-70,1550],[0,-70,1516]),
        ('shoulders',584,312,236,14,[8,-35,1350],[0,-35,1310]),
        ('hand',398,462,232,57,[377,-10,886],[363,-27,848])]:
        tiles=[]
        for mode in ['Base color','Lit clay','Lit color']:
            for label,(mesh,images,normals) in compare:
                clay_mode=mode=='Lit clay'
                sets=[(np.full((2,2,3),177,'u1'),np.zeros((2,2,4),'u1'),{'aa':[]}) for _ in images] if clay_mode else images
                pic=render(mesh,sets,angle,man if label=='m352' else center,span,w,h,
                    look=None if mode=='Base color' else 'aa',normal_maps=normals if mode!='Base color' else None)
                tiles.append((pic,f'{label}    /    {mode}'))
        grid(tiles,3,out/(name+'.png'))
        print(name,flush=True)
