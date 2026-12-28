"""chin.py [clip ...]: head and teeth against collar, chest, sleeves, hands and knife with the head turned 45 degrees and 25 up or down, as the game turns it at a target; hair against sleeves too. Needs probes.py first."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'work/claude/probes'))
import contacts as c
pairs=[('chin',c.head,'Wrap Ribs '+c.rs+' '+c.ls+' '+c.rh+' '+c.lh+' '+c.weapon),('hair','Hair Underhair',c.rs+' '+c.ls+' '+c.rh+' '+c.lh+' '+c.weapon)]
C=[(s,c.group(a),c.group(b)) for s,a,b in pairs]
for clip in sys.argv[1:] or 'Standing Walking Jog Sprint Running Attack Hit Fidget'.split():
    for turn in ((-45,-25),(-45,25),(45,-25),(45,25)):
        t,p,q,w=c.motion(clip,turn);worst={k:(0,0,'') for k,a,b in C}
        for i in range(0,len(t),1 if clip in('Attack','Hit') else 3):
            x=p(i)
            for k,a,b in C:
                d,who=c.test(x,a,b);worst[k]=max(worst[k],(d,i,who))
        print(clip,turn,' '.join(f'{k}={d:.1f}@{i} {who}' for k,(d,i,who) in worst.items()),flush=True)
