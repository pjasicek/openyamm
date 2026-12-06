"""Cross-reference spawned actor indices with their measured engine clip rate and movement speed."""
from common import *
import re
for side in ('before','after'):
    out=P/'review/game'/side;log=(out/'game.log').read_text()
    actors={};samples={}
    for mode in ('WANDER','CHASE'):
        rows=re.findall(r'^A20_'+mode+r'_(START|[0-9]+)\s+(\d+)\s+(\d+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)',log,re.M)
        assert {int(r[1]) for r in rows}=={634,635,636}
        actors[mode]={int(r[2]):int(r[1]) for r in rows}
        samples[mode]=[dict(mark=r[0],monster=int(r[1]),actor=int(r[2]),position=list(map(float,r[3:]))) for r in rows]
    matches=re.findall(r'\[ai\] t=([\d.]+) actor=(\d+) monster=(\d+).*?event=anim detail="([^"]+)"',log)
    traces={}
    for mode in actors:
        entries=[]
        for t,idx,n,detail in dict.fromkeys(matches):
            if actors[mode].get(int(idx))!=int(n):continue
            entries.append(dict(t=float(t),id=int(n),actor=int(idx),**dict(re.findall(r'(\w+)=([^ ]+)',detail))))
        traces[mode]=entries
    save(out/'gait-rates.json',dict(positions=samples,engine_animation_events=traces,game_log_sha256=sha(out/'game.log')))
