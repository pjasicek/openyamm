"""Translate the existing painted UV charts in whole texels, leaving normal-map tangent frames intact."""
from pathlib import Path
import io
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, signal

P = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb

def repack(g):
    doc = g.json
    meshes = [doc['meshes'][i] for i in (0,1,4,5)]
    def polygons(primitive):
        u = g.accessor(primitive['attributes']['TEXCOORD_0'])
        return u, g.accessor(primitive['indices']).astype(int).reshape(-1,3)
    old = (2080,1024)
    union = Image.new('1',old)
    draw = ImageDraw.Draw(union)
    for mesh in meshes:
        for prim in mesh['primitives']:
            uv, tri = polygons(prim)
            for verts in (uv*old)[tri]:
                draw.polygon([tuple(pt) for pt in verts],fill=1)
    covered = np.array(union)
    labels, count = ndimage.label(ndimage.binary_dilation(covered,iterations=2))
    bounds = ndimage.find_objects(labels)
    charts = []
    step = 4
    for i, (ys,xs) in enumerate(bounds,1):
        left,top = xs.start//step*step, ys.start//step*step
        right,bottom = (xs.stop+step-1)//step*step,(ys.stop+step-1)//step*step
        mask = (labels[top:bottom,left:right] == i)
        tile = mask.reshape(mask.shape[0]//step,step,mask.shape[1]//step,step).any(axis=(1,3))
        charts.append((i,left,top,tile))
    charts.sort(key=lambda c:(max(c[3].shape),int(c[3].sum())),reverse=True)
    for width in (1536,1568,1600,1632,1664):
        occupied = np.zeros((1024//step,width//step),bool)
        offsets={}
        for i,left,top,tile in charts:
            if tile.shape[1]>occupied.shape[1]: break
            blocked=signal.correlate(occupied.astype('f'),tile.astype('f'),mode='valid',method='fft')
            y,x=np.nonzero(blocked<.25)
            if not len(x): break
            best=np.argmin((y+tile.shape[0])*2+x)
            xx, yy=x[best],y[best]
            occupied[yy:yy+tile.shape[0],xx:xx+tile.shape[1]] |= tile
            offsets[i]=[xx*step-left,yy*step-top]
        if len(offsets)==count: break
    else: raise RuntimeError(f'Could not pack {count} charts; largest {charts[0][3].shape}')
    new=(width,1024)
    nearest=ndimage.distance_transform_edt(~(labels>0),return_distances=False,return_indices=True)
    assignment=labels[tuple(nearest)]
    lut=np.zeros((count+1,2),int)
    for i,d in offsets.items():lut[i]=d
    def label_at(points):
        px=np.clip((points*old).astype(int),0,np.array(old)-1)
        return assignment[px[:,1],px[:,0]]
    for mesh in meshes:
        for prim in mesh['primitives']:
            uv,tri=polygons(prim)
            ids=label_at(uv)
            # All three corners and the centroid must move together, including degenerate swatch triangles.
            assert np.all(ids[tri] == label_at(uv[tri].mean(1))[:,None])
            prim['attributes']['TEXCOORD_0']=g.append_accessor((uv*old+lut[ids])/new,'VEC2')
    rows,cols=np.nonzero(covered)
    shift=lut[labels[rows,cols]]
    rr,cc=rows+shift[:,1],cols+shift[:,0]
    filled=np.zeros((new[1],new[0]),bool)
    filled[rr,cc]=True
    assert filled.sum()==covered.sum()
    nearest=ndimage.distance_transform_edt(~filled,return_distances=False,return_indices=True)
    for im in doc['images'][:4]:
        view=doc['bufferViews'][im['bufferView']]
        off=view.get('byteOffset',0)
        img=Image.open(io.BytesIO(g.bin[off:off+view['byteLength']])).convert('RGB')
        assert img.size==old
        pixels=np.zeros((*filled.shape,3),np.uint8)
        pixels[rr,cc]=np.asarray(img)[rows,cols]
        dst=io.BytesIO()
        Image.fromarray(pixels[tuple(nearest)]).save(dst,format='PNG')
        g.bin+=b'\0'*(-len(g.bin)%4)
        view.update(byteOffset=len(g.bin),byteLength=dst.tell())
        g.bin+=dst.getvalue()
    doc['buffers'][0]['byteLength']=len(g.bin)
    print(f'{count} charts repacked at original density {old} -> {new}',flush=True)

if __name__=='__main__':
    g=Glb(P/'work/before_rework/mm6_cle.glb')
    repack(g)
    g.write(P/'work/atlas.glb')
