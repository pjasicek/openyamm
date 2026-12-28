"""The final candidate into ready/ in one go: release.py. Takes the three GLBs of work/cand/ready, writes the rows patch from the live actors.yml, INSTALL.md and sha256.txt into work/cand/release, checks them, then swaps the folder for ready/ (the old one goes to work/tmp/ready_before_<time>)."""
import os,sys,shutil,hashlib,subprocess,time,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]; ROOT=P.parents[2]; C=P/'work/cand/ready'; O=P/'work/cand/release'; F=['mm6_natf.glb','mm6_natf_blade_astra.glb','mm6_natf_shield_astra.glb']
os.environ['NATF_DIR']='work/cand/release'; sys.path.insert(0,str(P/'scripts'))
sys.path.insert(0,str(P/'scripts/checks')); from glblib import Glb
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
tested=dict(reversed(l.split()) for l in (P/'work/tmp/final_sha.txt').read_text().splitlines()); tested={Path(k).name:v for k,v in tested.items()}
O.mkdir(exist_ok=False)
for f in F: assert sha(C/f)==tested[f],f'{f} is not the file the gates ran on'; shutil.copyfile(C/f,O/f); os.chmod(O/f,0o644)
import tiers; assert tiers.R==O; tiers.rows()
live=ROOT/'assets_dev/worlds/mm6/models/actors.yml'; trial=P/'work/tmp/actors_trial.yml'; shutil.copyfile(live,trial); r=subprocess.run(['patch',str(trial),str(O/'actors_rows.patch')],capture_output=True,text=True); print(r.stdout.strip()); assert r.returncode==0 and 'fuzz' not in r.stdout
import yaml; a=yaml.safe_load(live.read_text()); b=yaml.safe_load(trial.read_text()); key=next(k for k in a if isinstance(a[k],list)); ch=[y['descriptor'] for x,y in zip(a[key],b[key]) if x!=y]; print('rows changed:',ch); assert len(a[key])==len(b[key]) and sorted(ch)==['PeasantF4 A','PeasantF4 B','PeasantF4 C']
def tri(f): g=Glb(str(O/f)); return [sum(g.d['accessors'][p['indices']]['count']//3 for p in m['primitives']) for m in g.d['meshes']]
T={f:tri(f) for f in F}; say=lambda f:' / '.join(f'{x:,}' for x in T[f][:4])+' triangles, shadows '+' / '.join(f'{x:,}' for x in T[f][4:]); s=tiers.STRIDES; new=[s[k][1] for k in ('stride_length','run_stride_length','sprint_stride_length')]
D='level_generation/creatures/mm6_natf_astra'
(O/'INSTALL.md').write_text(f'''# Install list, mm6_natf cannibal woman warrior (not installed)

All commands from the repository root. Nothing here has been installed or committed.

1. Back up into `{D}/work/before_install/`: `mm6_natf.glb`, `mm6_natf_blade.glb` and `mm6_natf_shield.glb` from `assets_source/worlds/mm6/models/`, and `assets_dev/worlds/mm6/models/actors.yml`.
2. Check the files: `cd {D}/ready && sha256sum -c sha256.txt`
'''+''.join(f'   - `{f}` `{sha(O/f)}`: {say(f)}\n' for f in F)+f'''   - `actors_rows.patch` `{sha(O/'actors_rows.patch')}`
3. The two held things first (new files; the old ones stay until nothing names them):
   `tools/heavy.sh 8 python3 tools/install_model.py {D}/ready/mm6_natf_blade_astra.glb --world mm6`
   `tools/heavy.sh 8 python3 tools/install_model.py {D}/ready/mm6_natf_shield_astra.glb --world mm6`
4. `tools/heavy.sh 8 python3 tools/install_model.py {D}/ready/mm6_natf.glb --world mm6` (replaces the old model)
5. Right after it the three rows `PeasantF4 A`, `B`, `C`: strides {new[0]} / {new[1]} / {new[2]} and the new blade and shield. Without them her feet slide: her steps are shorter than before. `assets_dev` files are hard links, so patch a copy and rename it over the old one:
   `cp assets_dev/worlds/mm6/models/actors.yml {D}/work/tmp/actors_new.yml && patch {D}/work/tmp/actors_new.yml {D}/ready/actors_rows.patch`, look at the difference, copy it to a temporary name beside `actors.yml`, rename.
   If another install changed these rows meanwhile and the patch does not fit, run `scripts/release.py` again (it reads the live file).
6. No regression case needs new numbers: `mm6_peasant_f4_actor_model_tiers_share_the_native_height` checks heights only and passed on the candidate.
7. After the install: that case, `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game.

The rows bind `Walk2`, `Jog` and `Sprint`. The clips `Walking` and `Running` are slower copies that nothing binds; do not bind them (tier C would chase at 1.57 times their speed, outside the gait window). Look nodes, root `B_Spine`, nodes `ForearmBlade` and `LeafShield`, skins `natf_a` to `natf_c`, scale, hit .543 s and cast .43 s are unchanged.

Way back: `tools/install_model.py` on the saved source GLBs and the three old rows from the saved `actors.yml`. Do not copy the runtime file back: a game build deletes the old cooked textures.

Remaining flaws: `HANDOFF.md`, "Remaining flaws".
''')
(O/'sha256.txt').write_text(''.join(f'{sha(O/f)}  {f}\n' for f in F+['actors_rows.patch']))
assert subprocess.run(['sha256sum','-c','sha256.txt'],cwd=O).returncode==0
old=P/f'work/tmp/ready_before_{time.strftime("%H%M%S")}'; os.rename(P/'ready',old); os.rename(O,P/'ready'); print('ready/ swapped, old one in',old); print(json.dumps(T))
