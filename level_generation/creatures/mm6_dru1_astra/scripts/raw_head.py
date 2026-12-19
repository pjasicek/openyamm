from studio import *
import hashlib,gutter_fill
job=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']['head']
def asset(name):
    record=job['downloads'][name]
    path=P/record['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256']
    return path
def load(kind):
    return Image.open(asset('texture_urls_0_'+kind))
if __name__=='__main__':
    assert job['status']=='SUCCEEDED'
    assert np.array_equal(gutter_fill.uv_triangles(w/'head.glb'),gutter_fill.uv_triangles(asset('model_urls_glb')))
    raw=np.array(load('base_color').convert('RGB'))
    assert raw.shape==(4096,4096,3)
    a=np.load(w/'head_uv.npz')
    uv[a['which']]=a['uv']*[1,-1]+[0,1]
    core=(V,T[a['which']],N[a['which']],uv[a['which']])
    def view(t):
        return render(raw,t,(0,-.042,1.455),.50,(664,936),core)
    mosaic([view(t) for t in (0,25,-60,90)],2,'s3b/raw_head')
