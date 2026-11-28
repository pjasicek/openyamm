"""Paint the Hesper demons' fissures in rest-space so cracks run continuously over UV seams."""
import numpy as np
from scipy.spatial import cKDTree

from gutter_fill import pad
from texture_quality import accessor, read_glb


def skin_positions(mesh, size):
    document, binary = read_glb(mesh)
    raster = np.zeros((size, size, 3), np.float32)
    valid = np.zeros((size, size), bool)
    for primitive in document["meshes"][0]["primitives"]:
        attributes = primitive["attributes"]
        uv = accessor(document, binary, attributes["TEXCOORD_0"]) * size
        position = accessor(document, binary, attributes["POSITION"])
        indices = accessor(document, binary, primitive["indices"]).astype(int).reshape(-1, 3)
        for triangle in indices:
            a,b,c = uv[triangle]
            ux,uy = b-a
            vx,vy = c-a
            area = ux*vy-uy*vx
            if abs(area)<1e-10:
                continue
            left,top = np.maximum(0,np.floor(uv[triangle].min(0)).astype(int))
            right,bottom = np.minimum(size,np.ceil(uv[triangle].max(0)).astype(int))
            rows,columns = np.mgrid[top:bottom,left:right]
            x,y = columns+.5-a[0],rows+.5-a[1]
            u,v = (x*vy-y*vx)/area,(ux*y-uy*x)/area
            inside = (u>=0)&(v>=0)&(u+v<=1)
            rr,cc = rows[inside],columns[inside]
            weights = np.column_stack((1-u[inside]-v[inside],u[inside],v[inside]))
            raster[rr,cc] = weights@position[triangle]
            valid[rr,cc] = True
    return pad(raster,valid)


def smooth(value):
    t=np.clip(value,0,1)
    return t*t*(3-2*t)


def fissures(pos, family, rgb):
    x,h,front=pos.transpose(2,0,1)
    imp="cinderling" in family
    mid=x+(.013 if imp else .023)
    ax=np.abs(mid)
    if imp:
        chest=smooth((.205-ax)/.072)*smooth((h-.53)/.13)*smooth((1.045-h)/.1)*smooth((front+.14)/.10)
        arms=smooth((ax-.21)/.13)*smooth((.56-ax)/.08)*smooth((h-.56)/.1)*smooth((.97-h)/.07)*smooth((front+.14)/.105)
        cheeks=smooth((.165-ax)/.04)*smooth((h-.86)/.1)*smooth((1.12-h)/.06)*smooth((front-.12)/.09)
        eye=np.exp(-((ax-.038)/.014)**4-((h-(.999+.16*ax))/.0055)**2-((front-.267)/.034)**4)
        core=np.exp(-(mid/.033)**2-((h-.79)/.056)**2)*smooth((front+.025)/.06)
        frequency=11
    else:
        chest=smooth((.4-ax)/.15)*smooth((h-.75)/.18)*smooth((1.33-h)/.15)*smooth((front+.13)/.17)
        arms=smooth((ax-.36)/.12)*smooth((.91-ax)/.12)*smooth((h-.61)/.17)*smooth((1.27-h)/.12)*smooth((front+.23)/.20)
        cheeks=smooth((.25-ax)/.1)*smooth((h-1.03)/.18)*smooth((1.43-h)/.1)*smooth((front-.26)/.16)
        eye=np.exp(-((ax-.061)/.019)**4-((h-(1.222+.16*ax))/.009)**2-((front-.603)/.042)**4)
        core=np.exp(-(mid/.066)**2-((h-1.025)/.075)**2)*smooth((front-.115)/.17)
        frequency=8.3
    # A jittered Voronoi sheet makes thin continuous paths. The two orthogonal meanders vary their width and
    # direction across the underlying anatomy, without a texture seam or a regular tiled motif.
    coords=pos.reshape(-1,3).astype(np.float32)*frequency
    coords[:,1]*=.77
    coords+=.17*np.sin(coords[:,[2,0,1]]*2.7)+.09*np.sin(coords[:,[1,2,0]]*4.1+.4)
    rng=np.random.default_rng(782 if imp else 143)
    lo=np.floor(coords.min(0)).astype(int)-2
    hi=np.ceil(coords.max(0)).astype(int)+2
    grid=np.stack(np.meshgrid(*(np.arange(a,b) for a,b in zip(lo,hi)),indexing="ij"),-1).reshape(-1,3)
    tree=cKDTree(grid+rng.uniform(.03,.97,grid.shape))
    dist=tree.query(coords,k=2)[0]
    seam=(dist[:,1]-dist[:,0]).reshape(h.shape)
    spot=.68+.32*np.sin(mid*27+h*21+np.sin(front*17))
    r,g,b=rgb.transpose(2,0,1)
    ivory=smooth((g-.58*r)/.085)*smooth((g-b-.035)/.065)*smooth((g-.25)/.18)
    strength=np.clip(np.maximum.reduce([chest,arms*.78,cheeks*.8,core]),0,1)*(1-ivory)
    core=np.exp(-((seam/(.032+.009*spot))**2))*strength*spot
    rim=np.exp(-((seam/(.083+.013*spot))**2))*strength
    return np.maximum(core,np.clip(eye*1.25,0,1)),np.maximum(rim,eye)
