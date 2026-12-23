"""Give the hand and staff glows of MM6-MM8 casters MM9's sparkles: glow_effect beside glow in each event.
Dry run unless --write. Works on text lines so that nothing else in the files changes."""
import re, sys, os, yaml
HAND=re.compile(r'^(palm_\w+|cast_hand|spell_release|[lr]_hand|hand_\w+|fist_[lr]|[lr]_finger\d|claw_r|staff_head|staff_tip|staff_orb|staff_crystal|wand_orb|wand_tip|arrow_release|arrow|bow|sword|sword_tip|axe|axe_head|trident_head|polearm_charge|blade_(left|right))$')
BIG={'mm6_ttn.glb':2.6,'mm8_m536.glb':1.6,'mm8_m608.glb':2,'mm6_qfi.glb':3,'mm8_m592.glb':1.3,'mm8_m540.glb':1.3,'mm7_m414.glb':3.5,'mm8_m604.glb':1.4,'mm8_m484.glb':1.6,'xeen_m484.glb':1.6,'rob_titan.glb':3,'rob_corrupted_angel.glb':1.4,'rob_fallen_angel.glb':1.2,'rob_earth_elemental.glb':1.4,'xeen_m504.glb':1.3,'xeen_sprite.glb':0.6,'rob_imp.glb':0.4}
files=[f'assets_dev/worlds/{w}/models/actors.yml' for w in ('mm6','mm7','mm8')]
if '--more' in sys.argv: files=['assets_dev/engine/layers/rise_of_baa/actors.yml','assets_dev/worlds/xeen/models/actors.yml']
total=0
for f in files:
    L=open(f).read().split('\n'); model=''; out=[]; done={}
    i=0
    ELEM={'mm8_m504.glb':'[fist_l, fist_r]','mm8_m508.glb':'[palm_left, palm_right]','mm8_m496.glb':'[palm_left, palm_right]','mm7_m210.glb':'[palm_left, palm_right]'}
    while i<len(L):
        l=L[i]
        q=re.match(r'^(\s+attack_ranged: \{impact: [\d.]+)((?:, release: \w+)?\})$',l)
        if q and model in ELEM and 'glow' not in l: l=f'{q.group(1)}, glow: {ELEM[model]}{q.group(2)}'
        m=re.match(r'\s*(?:- )?model: .*?([\w.]+\.glb)',l)
        if m: model=m.group(1)
        m=re.match(r'^(\s+)(attack_melee|attack_ranged|cast): \{(.*glow: \[([^\]]*)\].*)\}(\s*#.*)?$',l)
        if m:
            names=[n.strip() for n in m.group(4).split(',')]
            if all(HAND.match(n) for n in names) and 'glow_effect' not in l:
                body=re.sub(r', glow_scale: [\d.]+','',m.group(3))
                body=body.replace(f'glow: [{m.group(4)}]',f'glow: [{m.group(4)}], glow_effect: openyamm:fx/casting_sparkles'+(f', glow_scale: {BIG[model]}' if model in BIG else ''))
                l=f'{m.group(1)}{m.group(2)}: {{{body}}}{m.group(5) or ""}'; done.setdefault(model,set()).add(m.group(2)); total+=1
            elif 'glow_effect' not in l: done.setdefault('KEPT '+model,set()).add(m.group(4))
        else:
            m=re.match(r'^(\s+)glow: \[([^\]]*)\]\s*$',l)
            blk=re.match(r'^(\s+)glow:\s*$',l)
            if m or blk:
                ind=(m or blk).group(1); names=[n.strip() for n in m.group(2).split(',')] if m else []
                j=i+1
                while blk and re.match(r'^\s*- ',L[j]): names.append(L[j].strip()[2:]); j+=1
                k=j; end=j
                while L[end].startswith(ind) and L[end].strip(): end+=1
                if all(HAND.match(n) for n in names) and not any('glow_effect' in x for x in L[i:end]):
                    out+=L[i:j]; out.append(f'{ind}glow_effect: openyamm:fx/casting_sparkles')
                    if model in BIG: out.append(f'{ind}glow_scale: {BIG[model]}')
                    out+=[x for x in L[j:end] if not re.match(rf'^{ind}glow_scale:',x)]
                    done.setdefault(model,set()).add('block'); total+=1; i=end; continue
                done.setdefault('KEPT '+model,set()).add(','.join(names))
        out.append(l); i+=1
    text='\n'.join(out); yaml.load(text,Loader=getattr(yaml,'CSafeLoader',yaml.SafeLoader))
    print(f,len(done)); print('  sparkles:',', '.join(f'{k}({"/".join(sorted(v))})' for k,v in done.items() if not k.startswith('KEPT'))); print('  kept:',', '.join(f'{k[5:]}({"/".join(sorted(v))})' for k,v in done.items() if k.startswith('KEPT')))
    if '--write' in sys.argv:
        t=f+'.tmp_sparkle'; open(t,'w').write(text); os.chmod(t,os.stat(f).st_mode&0o777); os.replace(t,f)
print(total)
