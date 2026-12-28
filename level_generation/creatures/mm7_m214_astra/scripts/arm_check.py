from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]
src=(P/'scripts/arm_in_body.py').read_text()
for c in 'Standing Walk2 Jog Hit Attack Fidget Death Dead Walking Running'.split():
    for s in 'LR':
        print(c,s)
        sys.argv=['arm_in_body.py',c,'1.10',s]
        exec(compile(src,'arm_in_body.py','exec'),{})
