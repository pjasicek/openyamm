from studio import *
import hashlib,gutter_fill
job=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']['body']
def asset(name):
    record=job['downloads'][name]
    path=P/record['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256']
    return path
def load(kind):
    return Image.open(asset('texture_urls_0_'+kind))
if __name__=='__main__':
    assert job['status']=='SUCCEEDED'
    assert np.array_equal(gutter_fill.uv_triangles(w/'body.glb'),gutter_fill.uv_triangles(asset('model_urls_glb')))
    raw=np.array(load('base_color').convert('RGB'))
    assert raw.shape==(4096,4096,3)
    mosaic([render(raw,a,size=(720,1500)) for a in (0,40,120,180)],4,'s3/raw_body')
