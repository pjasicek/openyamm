"""Run the lead wrist test in memory, mapping cleric labels and swapping the staff side."""
from pathlib import Path
src=Path(__file__).resolve().parents[2]/'mm6_cle_astra/scripts/lead_wrist_gate.py'
s=src.read_text().replace('s + n','label(s,n)').replace("s + 'Index1'","label(s,'Index1')").replace("s + 'Pinky1'","label(s,'Pinky1')").replace("s + 'Twist'","label(s,'Twist')").replace("s + 'Hand'","label(s,'Hand')").replace("s + 'ForeArm'","label(s,'ForeArm')")
s=s.replace("if s == 'Left' else (-18","if s == 'Right' else (-18").replace("s == 'Right' and c","s == 'Left' and c")
def label(s,n):
    if n=='Twist':return s[0]+' Twist'
    return 'Bip01 '+s[0]+' '+dict(Arm='UpperArm',ForeArm='Forearm').get(n,n)
exec(compile(s,str(src),'exec'))
