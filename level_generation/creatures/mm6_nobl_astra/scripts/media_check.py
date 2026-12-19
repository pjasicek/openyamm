"""Decode each movie and verify timing against the GLB and paired strip."""
from actions import durations,R
from PIL import Image
import subprocess,json
out={}
for name,duration in dict(durations,Turntable=4.).items():
    path=R/'videos'/f'{name}.mp4'
    proc=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries',
        'stream=codec_name,nb_read_frames,nb_frames,duration,width,height','-of','json',str(path)],
        timeout=40,capture_output=True,check=True)
    data=json.loads(proc.stdout)['streams'][0]
    assert data['nb_read_frames']==data['nb_frames'] and abs(float(data['duration'])-duration)<.001,(name,data)
    if name!='Turntable':
        with Image.open(R/'strips'/f'{name}.png') as im:
            assert im.width%12==0 and im.width>1600
            im.verify()
    out[name]=data
    print(name,data['nb_frames'],data['duration'])
(R/'media.json').write_text(json.dumps(out,indent=2))
