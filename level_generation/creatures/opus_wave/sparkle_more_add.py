"""Rise of Baa and Xeen (23 Dec): hand sockets for casters and elemental shooters that showed nothing. Run once, before sparkle_rows.py --more."""
import os,re,sys,yaml
R='assets_dev/engine/layers/rise_of_baa/actors.yml'; X='assets_dev/worlds/xeen/models/actors.yml'
glow=lambda n:'        glow:\n'+''.join(f'        - {s}\n' for s in n)
# model: (sockets to add, glow of attack_ranged, cast event: None = leave, (release, extra lines) = add, 'glow' = add a glow to it)
A={R:{'rob_fallen_angel':({},['sword'],None),'rob_corrupted_angel':({},['sword'],None),'rob_earth_elemental':({},['fist_l','fist_r'],None),
      'rob_imp':({},['cast_hand'],['cast_hand']),'rob_druid':({'hand_left':'B_L_Finger2','hand_right':'B_R_Finger2'},['hand_left','hand_right'],['hand_left','hand_right']),
      'rob_water_spirit_a':({},['spell_release'],'glow'),'rob_water_spirit_b':({},['spell_release'],'glow'),'rob_water_spirit_c':({},['spell_release'],'glow'),
      'rob_magog':({},None,['palm_right'])},
   X:{'xeen_m504':({},['fist_l','fist_r'],None),'xeen_m210':({},['palm_left','palm_right'],None),'xeen_kni':({},None,['sword_tip']),
      'xeen_dwa1_cloaked':({'hand_left':'B_L_Finger2','hand_right':'B_R_Finger2'},None,['hand_left','hand_right'])}}
for f,t in A.items():
    s=open(f).read(); parts=re.split(r'(?m)^(?=- descriptor:)',s); done={}
    for i,p in enumerate(parts):
        m=re.search(r'(?m)^  model: .*/(\w+)\.glb',p)
        if not m or m[1] not in t or not re.search(r'(?m)^    events:\n',p): continue
        so,rg,ca=t[m[1]]; q=p
        if so:
            assert '    sockets:' not in q,m[1]
            q=q.replace('    events:\n','    sockets:\n'+''.join(f'      {k}: {v}\n' for k,v in so.items())+'    events:\n',1)
        b=re.search(r'(?m)^      attack_ranged:\n(        impact: ([\d.]+)\n)((?:        .*\n)*)',q); assert b,m[1]
        if rg:
            assert 'glow:' not in b[3],m[1]; q=q[:b.end(1)]+glow(rg)+q[b.end(1):]
            b=re.search(r'(?m)^      attack_ranged:\n(        impact: ([\d.]+)\n)((?:        .*\n)*)',q)
        if ca=='glow':
            c=re.search(r'(?m)^      cast:\n        impact: [\d.]+\n',q); assert c; q=q[:c.end()]+glow(rg)+q[c.end():]
        elif ca:
            assert not re.search(r'(?m)^      cast:',q),m[1]
            fire='        effects:\n        - id: openyamm:fx/creature_fire_hand\n          socket: palm_right\n' if m[1]=='rob_magog' else ''
            q=q[:b.end()]+f'      cast:\n        impact: {b[2]}\n'+glow(ca)+fire+q[b.end():]
        parts[i]=q; done[m[1]]=done.get(m[1],0)+1
    print(f,done,'not found',set(t)-set(done)); s=''.join(parts); yaml.load(s,Loader=yaml.CSafeLoader)
    if '--write' in sys.argv: x=f+'.tmp_sparkle'; open(x,'w').write(s); os.chmod(x,os.stat(f).st_mode&0o777); os.replace(x,f)
