"""Decode at original speed. Preserve frames in time order for inspection without a display."""
from pathlib import Path
import subprocess,sys,json
p=Path(__file__).resolve().parents[1]
review=p/'review'
meta=json.loads((review/'media.json').read_text())
for name in sys.argv[1:] or meta:
    data=meta[name]
    n=int(data['nb_read_frames'])
    if name=='Turntable':
        w,h,columns=100,122,12
    elif name in ['Attack','Death','Hit']:
        w,h,columns=208,86,8
    else:
        w,h,columns=140,58,10
    rows=(n+columns-1)//columns
    target=p/'work'/f'playing_{name}.png'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-readrate','1',
        '-i',str(review/'videos'/f'{name}.mp4'),'-filter_threads','1','-vf',
        f'scale={w}:{h}:flags=lanczos,tile={columns}x{rows}:nb_frames={n}','-frames:v','1',
        '-threads','1',str(target)],check=True,timeout=20)
    assert target.is_file() and target.stat().st_size>0
    print(name,n,flush=True)
