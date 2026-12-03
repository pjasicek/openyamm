"""Measure the staged actor with the shared audit functions and prepare its isolated engine mount."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import numpy as np
import yaml

P = Path(__file__).resolve().parents[1]
C = P.parent
REPO = C.parents[1]
MET = P/'review/metrics'
G = P/'export/mm7_m398.glb'
sys.path[:0] = list(map(str,[C/'claude_shared/floor',C/'claude_shared/postprocess']))
from glb_pose import Glb, Model
import floor_audit, gait_audit, stride_audit


def save(name,value):
    (MET/name).write_text(json.dumps(value,indent=2)+'\n')


def gate_config():
    d = Model(Glb(C/'mm9_skeletonwarrior_claude/source/war1/skelwar1_true.glb'))
    names = {n['name']:i for i,n in enumerate(d.glb.json['nodes'])}
    hands = {}
    w = d.world({})
    # Anatomical hinge measured on the original donor in its bent-elbow bind.
    for side in 'LR':
        u,f,h = [w[names['Bip01 '+side+' '+part]] for part in ('UpperArm','Forearm','Hand')]
        normal = np.cross(f[:3,3]-u[:3,3],h[:3,3]-f[:3,3])
        axis = u[:3,:3].T @ (normal/np.linalg.norm(normal))
        hands[side]=dict(elbow_hinge_axis=axis.tolist(),fingers=[f'Bip01 {side} {n}' for n in ('Thumb','Index','Middle','Ring','Pinky')])
    props = [dict(name='Short sword',node='Sword',file='export/mm7_m398_sword.glb',
                  kind='melee',hands=[{'side':'R'}],grip_point=[0,0,0],tip=[0,.55,0],edge_axis=[1,0,0],
                  grip_surface={'bounds':[[-.0185,-.0185,-.066],[.0185,.0185,.053]]},impacts={'Attack':.75}),
             dict(name='Lodged arrows',node='Arrows',file='export/mm7_m398_arrows.glb',
                  kind='other',hands=[]),
             dict(name='Lodged flank arrow',node='ArrowsFlank',file='export/mm7_m398_arrows_flank.glb',kind='other',hands=[])]
    config = dict(version=1, bones=json.loads((MET/'bone_map.json').read_text()),hands=hands,props=props,cloth=[],
                  clips=dict(rest=['Standing'],walk=['Walking'],run=['Running','Jog','Sprint'],attack=['Attack']),
                  posture={'*':dict(pelvis_min_m=.55,pelvis_max_m=1.,trunk_lean_deg=45),
                           'Death':dict(pelvis_min_m=0,pelvis_max_m=1.,trunk_lean_deg=180),
                           'Dead':dict(pelvis_min_m=0,pelvis_max_m=.35,trunk_lean_deg=180)})
    (P/'gates.json').write_text(json.dumps(config,indent=2)+'\n')


def stage():
    rel = Path('worlds/mm7/models/mm7_m398.glb')
    work = P/'work'
    source = work/'cook-source'
    cooked = work/'cook-output'
    (source/rel.parent).mkdir(parents=True,exist_ok=True)
    # Copy the source file to avoid any cooker deriving its relative name from a resolved symlink.
    if (source/rel).is_symlink():
        (source/rel).unlink()
    for path in sorted(G.parent.glob('mm7_m398*.glb')):
        dest = rel.with_name(path.name)
        assert not (source/dest).is_symlink()
        (source/dest).write_bytes(path.read_bytes())
        subprocess.run([sys.executable,str(REPO/'tools/cook_models.py'),'--source',str(source),'--output',str(cooked),
                        '--profile','desktop','--only',str(dest)],check=True)
    live = REPO/'assets_dev'
    actors_rel = rel.parent/'actors.yml'
    data = yaml.safe_load((live/actors_rel).read_text())
    rows = {r['descriptor']:r for r in yaml.safe_load((P/'actors_entries.yml').read_text())}
    assert [r['descriptor'] for r in data['actors'] if r.get('model')==str(rel)] == list(rows)
    data['actors'] = [rows.get(r.get('descriptor'),r) for r in data['actors']]
    (cooked/actors_rel).write_text(yaml.safe_dump(data,sort_keys=False))
    mirror = work/'stage'
    def overlay(path):
        dest,local,base = mirror/path,cooked/path,live/path
        if local.is_dir():
            assert not dest.is_symlink()
            dest.mkdir(exist_ok=True)
            for name in sorted({p.name for p in local.iterdir()}|({p.name for p in base.iterdir()} if base.is_dir() else set())):
                overlay(path/name)
        else:
            target = local if local.exists() else base
            if target.is_dir():
                if not dest.is_symlink():
                    dest.symlink_to(target)
            else:
                # The engine's file lookup accepts regular files at these paths.
                if dest.is_symlink() or (dest.exists() and not dest.samefile(target)):
                    dest.unlink()
                if not dest.exists():
                    os.link(target,dest)
    overlay(Path('.'))
    assert (mirror/rel).samefile(cooked/rel)
    (work/'user-data').mkdir(exist_ok=True)
    save('staging.json',dict(asset_root=str(mirror),body=str((mirror/rel).resolve()),bindings=list(rows),
                             cooked_bytes=(cooked/rel).stat().st_size,cooked_sha256=hashlib.sha256((cooked/rel).read_bytes()).hexdigest()))


def audit():
    MET.mkdir(parents=True,exist_ok=True)
    rows = yaml.safe_load((P/'actors_entries.yml').read_text())
    for row in rows:
        row['model'] = str(G)
    save('floor.json',floor_audit.audit('mm7','Skeleton Warrior *',2.5,.01,rows))
    save('gait.json',gait_audit.audit('mm7','Skeleton Warrior *',rows))
    save('stride.json',stride_audit.audit('mm7','Skeleton Warrior *',.1,rows))
    # Compare data arrays and images independently of the exporter's accessor compaction.
    old,new = Glb(P/'work/before_rework/mm7_m398.glb'),Glb(G)
    assert len(old.json['meshes'])==len(new.json['meshes'])
    for a,b in zip(old.json['meshes'],new.json['meshes']):
        assert a['name']==b['name'] and a.get('extras')==b.get('extras')
        assert len(a['primitives'])==len(b['primitives'])
        for u,v in zip(a['primitives'],b['primitives']):
            assert u['attributes'].keys()==v['attributes'].keys()
            if 'LOD' not in a['name']:
                assert np.array_equal(old.accessor(u['indices']),new.accessor(v['indices']))
                assert all(np.array_equal(old.accessor(k),new.accessor(v['attributes'][n])) for n,k in u['attributes'].items())
            assert u.get('material')==v.get('material') and u.get('extensions')==v.get('extensions')
    def images(g):
        result = []
        for image in g.json['images']:
            v = g.json['bufferViews'][image['bufferView']]
            off = v.get('byteOffset',0)
            result.append(hashlib.sha256(g.bin[off:off+v['byteLength']]).hexdigest())
        return result
    assert old.json['materials']==new.json['materials'] and old.json['extensions']==new.json['extensions']
    assert images(old)==images(new)
    save('preservation.json',dict(meshes=[m['name'] for m in new.json['meshes']],attributes_and_indices='original on LOD0 colour/shadow; far LOD geometry fitted for grip and triangle budget',
                                  materials=[m['name'] for m in new.json['materials']],embedded_images_sha256=images(new),
                                  candidate_sha256=hashlib.sha256(G.read_bytes()).hexdigest()))
    base = C/'audit_mm678_20261111/now_20261202'
    metrics = {}
    for key,path in [('before',base/'motion/mm7_m398.json'),('after',MET/'mm7_m398.json')]:
        d = json.loads(path.read_text())
        ref = json.loads((base/'scores.json').read_text())['mm9_attack_reference']['biped']
        atk = d['clips']['Attack']
        b = d['clips']['Standing']['deform']
        excess = sorted([dict(clip=n,region=r,excess_pct=round(v['bad_pct']-b[r]['bad_pct'],2),time=v['time'])
                         for n,cl in d['clips'].items() for r,v in cl['deform'].items()],key=lambda row:-row['excess_pct'])
        metrics[key] = dict(attack_ratio=sum(atk[k]/ref[k] for k in ('amp_p90','body_share','peak_speed'))/3,
                            worst_all=excess[0],worst_live=next(v for v in excess if v['clip'] not in ('Death','Dead')),
                            triangles=d['mesh']['triangles'],height=d['mesh']['height'])
    save('comparison.json',metrics)
    native = json.loads((C/'mm7_m398/manifest.json').read_text())['descriptor_animations']
    model = Model(new)
    timing = {}
    for monster,row in zip(range(397,400),rows):
        timings = {}
        for role,sprite in [('standing','standing'),('walking','walk'),('attack_melee','attack'),('attack_ranged','shoot'),
                            ('hit','hit'),('dying','death'),('dead','corpse'),('fidget','fidget')]:
            clip = row['clips'][role]
            source = native[str(monster)][sprite]
            frames = source['directions']['0']
            duration = sum(f['duration_ms'] for f in frames)/1000
            exported = float(model.clip_times(clip)[-1])
            timings[role] = dict(clip=clip,glb_s=round(exported,4),native_s=duration,native_group=source['native_group'])
            if role in ('walking','hit','dying','fidget'):
                assert abs(duration-exported)<1e-4
            if role.startswith('attack'):
                impact = row['animation']['events'][role]['impact']
                assert abs(impact-duration)<1e-4 and impact<=exported
                timings[role]['impact_s'] = impact
        timing[row['descriptor']] = timings
    save('native-timing.json',timing)



def summarize_gates():
    report = json.loads((P/'review/gates/gates.json').read_text())
    assert report['assets'][0]['sha256']==hashlib.sha256(G.read_bytes()).hexdigest()
    failed = [r for r in report['gates'] if r['status']=='FAIL']
    assert len(failed)==report['counts'].get('FAIL',0)
    lines = ['gate\tfailing_rows\tasset\tclip\tlod\tregion\tworst\tcomparison\tthreshold\tunit\ttime_s']
    for name in sorted({r['gate'] for r in failed}):
        rows = [r for r in failed if r['gate']==name]
        worst = max(rows,key=lambda r:abs(r['worst']-r['threshold']))
        values = [name,len(rows),*(worst[k] for k in ('asset','clip','lod','region','worst','comparison','threshold','unit','time_s'))]
        lines.append('\t'.join('' if v is None else str(v) for v in values))
    (MET/'open-gates.tsv').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    {'config':gate_config,'stage':stage,'audit':audit,'summary':summarize_gates}[sys.argv[1]]()
