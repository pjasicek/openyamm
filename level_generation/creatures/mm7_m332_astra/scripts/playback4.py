"""Verify the recorded WebM streams and show timestamped frames of real viewer playback."""
import json,subprocess
from PIL import Image
from sheets import grid,folder

src=folder/'playback'
runs=json.loads((src/'playback.json').read_text())
roles=['Standing','Walking','Jog','Fidget','Hit','Death','Dead']
assert len(runs)==14
for speed,name in [(1,'1'),(.5,'half')]:
    panels=[]
    for role in roles:
        entry,=[r for r in runs if r['clip']==role and r['speed']==speed]
        frames=entry['frames']
        times=[s['time'] for s in frames]
        assert len(frames)==6 and times==sorted(times) and len(set(times))>=5
        assert times[0]<entry['duration']*.32 and times[-1]>entry['duration']*.85
        path=src/f'{role}-{speed}.webm'
        n=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_frames',
            '-show_entries','stream=nb_read_frames','-of','csv=p=0',path],text=True,timeout=10)
        assert int(n)>1
        print(path.name,n.strip(),'video frames',times)
        for frame in frames:
            assert frame['clip']==role and frame['model']=='m332_a3_lod0'
            with Image.open(src/frame['file']) as image:
                assert image.width>700 and image.height>500
                pic=image.convert('RGB').resize((278,205),Image.Resampling.LANCZOS)
                label=f"{role}  {speed}×   {frame['time']:.3f}s   {frame['view']}"
                panels.append((label,pic))
    grid('S4_play_'+name,6,panels)
