#!/usr/bin/env python3
"""Donor rigs: every MM9 and Legends of Might and Magic (LoMM) character skeleton with all its clips, as standalone GLBs.

Usage (plain python3 from anywhere; needs pygltflib, so it re-runs itself in claude_shared/gltf_venv):
  rig_library.py build [--only NAME ...] [--jobs N]
      write anim_library/rigs/<mm9|lomm>/<NAME>.glb, rigs/index.json and rigs/INDEX.md
  rig_library.py find [--role R] [--source mm9|lomm] [--rig NAME] [--text WORD] [--body B] [--top N] [--json]
      ranked clips, e.g. `find --role attack_melee --body biped --text wattack`
  rig_library.py rigs [--source S] [--body B]
      one line per rig

What a rig GLB holds: the original low-poly mesh with its original skin (a preview, never a model to ship), the original
skeleton with its node names, and every clip, including those the game loads from a parent file (LithTech ChildModels:
the Highwayman walks with FIGHTERBASE's clips, every LoMM player class with BASE's).

- Metres: 0.025 m per LithTech unit (a human is about 70 units tall). Y up, facing +Z, so Blender imports it facing -Y.
- True handedness: LithTech is left-handed. The whole model is conjugated by S = diag(-1, 1, 1), so `Bip01 R Hand` is the
  anatomical right hand. tools/mm9_import_discovery/convert_abc_model.py alone gives the mirror image.
- Feet stand on y = 0 in the standing clip (LithTech's origin is the middle of the body).
- Keys are the original sparse keys with LINEAR interpolation. Resample them (PCHIP, as clips_mm9.py does) for shipping.
- `floor_m` in the index is the clip's own floor. A few LoMM clips were authored at another height than their stand
  (Mummy and Zombie walk, Wight and Nobleman die): subtract it when you fit them.
- index.json has the original clip events (`contact_s` = the moment the hit or missile leaves) and measured motion.

Local and git-ignored, as all of anim_library/. Never commit the GLBs, skins or source files.
"""
import argparse
import json
import math
import os
import re
import resource
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
VENV = HERE.parent / 'gltf_venv/bin/python'
OUT = REPO / 'anim_library/rigs'
UNIT = 0.025
SOURCES = {
    'mm9': (REPO / 'mm9/extracted/MODELS/MODELS', REPO / 'mm9/extracted/SKINS/SKINS'),
    'lomm': (REPO / 'anim_library/_archives/lomm_abc', REPO / 'reference/legends_of_mm/Data/SKINS'),
}
LOMM_REZ = REPO / 'reference/legends_of_mm/Data/MODELS.REZ'
SKIP = {'3DSPRITE', 'LANDMINE'}

# Skins by material index where the file name does not say it. Everything else: <NAME>, <NAME>1, <NAME>A.
SKINS = {
    ('mm9', 'CLANSOLDIER'): ['CLANSOLDIER1', 'BELDSWORD', 'CLANSHIELD1'],
    ('mm9', 'COLLOIDALWARRIOR'): ['COLLOIDAL1'],
    ('mm9', 'DOOKMILITIA'): ['DOOKMILITIA1', 'DOOKSWORD'],
    ('mm9', 'DRAGON'): ['REDDRAGON'],
    ('mm9', 'EBORA'): ['EBORA'],
    ('mm9', 'EVILEYETERROR'): ['ORBUS1'],
    ('mm9', 'FIGHTERBASE'): ['HIGHWAYMAN1', 'HIGHWAYMANSS'],
    ('mm9', 'GIANT'): ['GIANT1', 'GIANTMALLET'],
    ('mm9', 'GREENMAN'): ['GREENMAN', 'GREENMANSTAFF'],
    ('mm9', 'GUARD'): ['GUARD1', 'GUARDPOLE'],
    ('mm9', 'HIGHWAYMAN'): ['HIGHWAYMAN1', 'HIGHWAYMANSS', 'HIGHWAYMANDAGGER'],
    ('mm9', 'HONKFEMALE'): ['HONKF1', 'HONKHAT'],
    ('mm9', 'HONKMALE'): ['HONKM2'],
    ('mm9', 'IMP'): ['IMP1', 'IMPTRIDENT'],
    ('mm9', 'KIRA'): ['KIRAPLATE'],
    ('mm9', 'KROHN'): ['KROHN', 'KROHNSWORD', 'KROHNSPEAR'],
    ('mm9', 'LICHKING'): ['LICHKING1', 'LICHSTAFF'],
    ('mm9', 'LIZARDORC'): ['LIZARDORC', 'LIZORCCUTLASS'],
    ('mm9', 'PEASANTCHILDBOY'): ['PEASANTBOY1'],
    ('mm9', 'PEASANTCHILDGIRL'): ['PEASANTGIRL1'],
    ('mm9', 'PEASANTDBOY1'): ['DWARFBOY1'],
    ('mm9', 'PEASANTFEMALE'): ['PEASANTF1A'],
    ('mm9', 'PEASANTFEMALEDWARF'): ['PEASANTDF1'],
    ('mm9', 'PEASANTFSEATED'): ['PEASANTF2A'],
    ('mm9', 'PEASANTHOFEMALE'): ['PEASANTHOF1A'],
    ('mm9', 'PEASANTHOFS1'): ['PEASANTHOF1A'],
    ('mm9', 'PEASANTHOMALE'): ['PEASANTHOM1A'],
    ('mm9', 'PEASANTHOMS1'): ['PEASANTHOM1A'],
    ('mm9', 'PEASANTMALE'): ['PEASANTM1A'],
    ('mm9', 'PEASANTMALEDWARF'): ['PEASANTDM1A'],
    ('mm9', 'PEASANTSEATED'): ['PEASANTM2A'],
    ('mm9', 'PEASANTWORK'): ['PEASANTM1A'],
    ('mm9', 'PLAYER'): [None, None],
    ('mm9', 'RAM'): ['SHEEP1', 'RAMHORN'],
    ('mm9', 'SEAMONSTER'): ['SEACREATUREM'],
    ('mm9', 'SHEEP'): ['SHEEP1'],
    ('mm9', 'SIGMUND_CHILD'): ['SIGMUND'],
    ('mm9', 'SKELETON'): ['SKELETON1', 'SKELETONDAGGER'],
    ('mm9', 'SKELETONWARRIOR'): ['SKELETONWAR1', 'SKELETONSCIMITAR'],
    ('mm9', 'STAGE1DEMON'): ['LESSERDEMON'],
    ('mm9', 'STAGE2DEMON'): ['GREATERDEMON'],
    ('mm9', 'SVEN_ARG'): ['SVEN', None],
    ('mm9', 'TRELLBORG'): ['TRELLBORG1', 'TRELLBORGCLUB'],
    ('mm9', 'WYVERN'): ['lomm:WYVERN'],
    ('mm9', 'WYRD_MATURE'): ['WYRDMATURE'],
    ('mm9', 'WYRD_OLD'): ['WYRDOLD'],
    ('mm9', 'WYRD_YOUNG'): ['WYRDYOUNG'],
    ('lomm', 'EVILEYETERROR'): ['EVILEYETERROR'],
    ('lomm', 'PRINCESS'): ['PRINCESSBLUE'],
    ('lomm', 'BASE'): ['PLAYER/WARRIORLEGSLEATHER'],
}
for _n in ('ARCHER', 'DRUID', 'HERETIC', 'PALADIN', 'SORCERESS', 'WARRIOR'):
    SKINS['lomm', _n] = [f'PLAYER/{_n}TORSOLEATHER', f'PLAYER/{_n}LEGSLEATHER']
SKINS['lomm', 'PALADIN'] = ['PLAYER/PALADINTORSOPLATE', 'PLAYER/PALADINLEGSPLATE']
for _n in ('EVILKING', 'GOODKING'):
    SKINS['lomm', _n] = [f'PLAYER/{_n}TORSOPLATE', f'PLAYER/{_n}LEGSPLATE', f'PLAYER/{_n}HELM']

# Body classes for the ones the skeleton does not decide.
BODY = {
    'winged_biped': 'HARPY GARGOYLE WINGEDMUTANT EBORA',
    'floating': 'GHOST BANSHEE EVILEYETERROR JELLYSPORE',
    'flyer': 'BAT BIRD BUTTERFLY CROW DRAGONFLY FLYINGICKY WYVERN',
    'dragon': 'DRAGON DRAGONRED',
    'quadruped': 'WOLF DOG CAT GOAT COW SHEEP RAM PIG RABBIT MOUSE GOPHER',
    'bird_ground': 'HEN ROOSTER GOOSE DUCK',
    'many_legged': 'BASILISK NAGATE MAGREEB DAGRELL SPIDER SPIDER2',
    'plant': 'LOBBER LOBBERPOD',
    'swimmer': 'SEAMONSTER FISH',
    'monster_biped': 'TERROR JAJARB GEZZAMPT STAGE1DEMON STAGE2DEMON GREENMAN COLLOIDALWARRIOR ELEMENTALEARTH GOLEMSTONE',
}
BODY_OF = {n: b for b, names in BODY.items() for n in names.split()}

ROLE_RULES = [
    ('setup', r'^(static.*|-+|setup.*|.*setup\d*|x|pose|statue|ghoststatic|transition|trail|projectile|gezzexport|play|sigmond)$'),
    ('fall_dead', r'^fall ?down\d?$|^static_die\d$'),
    ('fall', r'^fall\d?$'),
    ('dying', r'^(start)?die|^crouchdie|^play_death'),
    ('hit', r'^wince'),
    ('attack_ranged', r'^rattack|^range|^attackair2$|wattack_(throw|crossbow|bow)|^spitacross|^launchpod'),
    ('cast', r'spell|resurrect|concentrate|^bless$|wattack_(wand|staff|scroll)'),
    ('attack_melee', r'attack|^stepon$|^wipe$|^kickdoor$|_kick$'),
    ('reload', r'^reload'),
    ('block', r'^block'),
    ('dodge', r'^dodge'),
    ('swim', r'swim|water'),
    ('fly', r'^(fly|flap|oldflap|glide|walkair)$'),
    ('air_transition', r'^(launch|land)$'),
    ('crawl', r'crawl|^crouch|^prowl|returntocrouch'),
    ('walking', r'^walk|^backpedal$'),
    ('run', r'^run\d?$|^run\(away\)$|^backpedal_?run$'),
    ('standing', r'^stand(air)?\d*$|^closestand$|^openstand$|^barstand$|^peek$|^guard$'),
    ('taunt', r'^taunt|^threat|^bark$'),
    ('fidget', r'^fidget|^aware|^search|fidget\d*$|fig$|^yawn$|^rub_?beard$|^look around$|^lean$'),
    ('cower', r'^cower'),
    ('jump', r'jump|^hop$'),
    ('climb', r'^climb'),
    ('sit_lie', r'^sit|^sleep|^wakeup|^stand(up|down)|^lyingdown|^coffin|^roost|^rest$|^roll$|^tipover|^play_getup|^down$|^up$|^spawn$'),
    ('npc_work', r'hammer|hoe|shovel|sweep|wash|wipe|sew|hang|dump|push|count|wait$|carry|drink|barfig|innkeeper|prop-'),
    ('talk', r'^conv|^agree|^applause|^clapping|^cheer|^listen|^pray|^read|^bow$|^closewalk$'),
]
CONTACT = re.compile(r'\b(rangeattack|rattack|lattack|rkick|lkick|bite|breathattack|castspell|swipeattack|wingattack|'
                     r'doresurrection|launch|atkick|bigeq)\b', re.I)


def role_of(name):
    low = name.strip().lower()
    for role, rule in ROLE_RULES:
        if re.search(rule, low):
            return role
    return 'scene'


def extract_lomm():
    """Unpack the LoMM character ABCs from MODELS.REZ into anim_library/_archives/lomm_abc (once)."""
    target = SOURCES['lomm'][0]
    if (target / 'BANDIT.abc').exists():
        return
    import subprocess
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory(dir=REPO / 'anim_library/_cache') as tmp:
        subprocess.run([sys.executable, str(REPO / 'tools/mm9_import_discovery/extract_rez.py'), str(LOMM_REZ), tmp],
                       check=True, stdout=subprocess.DEVNULL)
        models = next(p for p in Path(tmp).rglob('BANDIT.abc')).parent
        (target / 'PLAYER').mkdir(parents=True, exist_ok=True)
        for p in list(models.glob('*.abc')) + list((models / 'PLAYER').glob('*.abc')):
            shutil.copy2(p, target / p.relative_to(models))


def parents_of(path, C):
    data = path.read_bytes()
    sec = C.read_sections(C.BinaryReader(data))
    if 'ChildModels' not in sec:
        return []
    start = sec['ChildModels']
    end = min([v for v in sec.values() if v > start] + [len(data)])
    found = re.findall(rb'([\w\- ]{2,})\.[aA][bB][cC]', data[start:end])
    return [f.decode() for f in found if f.decode().lower() != path.stem.lower()]


def find_file(root, stem):
    for folder in (root, root / 'PLAYER'):
        for p in folder.glob('*.abc'):
            if p.stem.lower() == stem.lower():
                return p
    return None


def conjugate(model, np):
    """True handedness and metres: S M S with S = diag(-1, 1, 1), triangle winding reversed."""
    s = np.diag([-1.0, 1.0, 1.0, 1.0])

    def vec(v):
        return (-v[0] * UNIT, v[1] * UNIT, v[2] * UNIT)
    for piece in model.pieces:
        for lod in piece.lods:
            for v in lod.vertices:
                v.position = vec(v.position)
                v.normal = (-v.normal[0], v.normal[1], v.normal[2])
            for face in lod.faces:
                face.vertices.reverse()
    for node in model.nodes:
        node.bind_matrix = s @ node.bind_matrix @ s
        node.bind_matrix[:3, 3] *= UNIT
    for a in model.animations:
        for keys in a.node_transforms:
            for t in keys:
                t.translation = vec(t.translation)
                x, y, z, w = t.rotation
                t.rotation = (x, -y, -z, w)
    for sock in model.sockets:
        sock.translation = vec(sock.translation)
        x, y, z, w = sock.rotation
        sock.rotation = (x, -y, -z, w)


def qmat(q, np):
    q = q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-9)
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def world(model, anim, np, fps=30.0):
    """World positions of every node [frame, node, 3], keys interpolated linearly at fps."""
    t = np.array([k.time_ms / 1000 for k in anim.keyframes], float)
    tq = np.arange(t[0], t[-1] + 1e-6, 1 / fps) if t[-1] > t[0] else t[:1]
    idx = np.clip(np.searchsorted(t, tq, side='right') - 1, 0, max(len(t) - 2, 0))
    nxt = np.minimum(idx + 1, len(t) - 1)
    f = ((tq - t[idx]) / np.maximum(t[nxt] - t[idx], 1e-6)).clip(0, 1)[:, None]
    n = len(model.nodes)
    rot, pos = np.zeros((len(tq), n, 3, 3)), np.zeros((len(tq), n, 3))
    for i, node in enumerate(model.nodes):
        p = np.array([k.translation for k in anim.node_transforms[i]], float)
        q = np.array([k.rotation for k in anim.node_transforms[i]], float)
        a, b = q[idx], q[nxt].copy()
        b[(a * b).sum(1) < 0] *= -1
        r, l = qmat(a * (1 - f) + b * f, np), p[idx] * (1 - f) + p[nxt] * f
        if node.parent_index is None:
            rot[:, i], pos[:, i] = r, l
        else:
            j = node.parent_index
            rot[:, i] = rot[:, j] @ r
            pos[:, i] = pos[:, j] + np.einsum('fab,fb->fa', rot[:, j], l)
    return tq, pos, rot


def lowest(model, pos, rot, np):
    """Lowest skinned vertex per frame."""
    if not hasattr(model, 'skin_rows'):
        inverse = np.stack([np.linalg.inv(n.bind_matrix) for n in model.nodes])
        rows = [(len_v, w.node_index, w.bias, v.position) for len_v, v in enumerate(
            v for p in model.pieces if p.lods for v in p.lods[0].vertices) for w in v.weights]
        if not rows:
            return None
        vid, node = np.array([x[0] for x in rows]), np.array([x[1] for x in rows])
        at = np.c_[np.array([x[3] for x in rows], float), np.ones(len(rows))]
        model.skin_rows = vid, node, np.array([x[2] for x in rows], float), np.einsum('kab,kb->ka', inverse[node], at)[:, :3]
    vid, node, bias, local = model.skin_rows
    y = np.einsum('fkb,kb->fk', rot[:, node, 1], local) + pos[:, node, 1]
    total = np.maximum(np.bincount(vid, bias), 1e-6)
    return np.array([(np.bincount(vid, bias * f) / total)[np.bincount(vid) > 0].min() for f in y])


def measure(model, anim, np):
    height = model_height(model)
    t, pos, rot = world(model, anim, np)
    names = [n.name.lower() for n in model.nodes]
    tips = [i for i, n in enumerate(names) if re.search(r'(hand|finger|jaw|head|foot|wing|claw|sword|mouth)', n)]
    hands = {s: next((i for i, n in enumerate(names) if n.endswith(f' {s} hand')), None) for s in 'rl'}
    out = {'duration_s': round((anim.keyframes[-1].time_ms - anim.keyframes[0].time_ms) / 1000, 3),
           'keys': len(anim.keyframes)}
    low = lowest(model, pos, rot, np)
    if low is not None:
        # The contact floor of the clip: the lowest skinned vertex at the end of a death, else the lowest of the clip.
        floor = low[-1] if role_of(anim.name) in ('dying', 'fall_dead') else low.min()
        out['floor_m'] = round(float(floor), 3)
    if len(t) > 2:
        dt = t[1] - t[0]
        travel = pos[-1, 0] - pos[0, 0]
        out['root_travel_h'] = round(float(math.hypot(travel[0], travel[2]) / height), 2)
        out['loop_gap_h'] = round(float(np.linalg.norm((pos[-1] - pos[-1, :1]) - (pos[0] - pos[0, :1]), axis=1).max() / height), 3)
        rel = pos - pos[:, :1]
        speed = np.linalg.norm(np.diff(rel, axis=0), axis=2) / dt / height
        use = tips or list(range(len(names)))
        out['peak_speed_hps'] = round(float(speed[:, use].max()), 1)
        for s, i in hands.items():
            if i is not None:
                out[f'{s}_hand_peak_hps'] = round(float(speed[:, i].max()), 1)
                out[f'{s}_hand_peak_s'] = round(float(t[speed[:, i].argmax()] - t[0] + dt / 2), 2)
    events = [(k.time_ms - anim.keyframes[0].time_ms, k.event) for k in anim.keyframes if k.event]
    keep = [[round(ms / 1000, 3), re.sub(r'\s+', ' ', e)] for ms, e in events if not re.match(r'(?i)^v[ae]locity[^;]*$', e.strip())]
    if keep:
        out['events'] = keep
    contact = [ms for ms, e in events if CONTACT.search(e)]
    if contact:
        out['contact_s'] = round(contact[0] / 1000, 3)
    return out


def skinned_floor(model, anim, np):
    """Lowest vertex of the mesh in the first pose of a clip; notes the height and reach of that pose."""
    rot, pos = [], []
    for i, node in enumerate(model.nodes):
        k = anim.node_transforms[i][0]
        r, l = qmat(np.array([k.rotation], float), np)[0], np.array(k.translation, float)
        if node.parent_index is not None:
            j = node.parent_index
            r, l = rot[j] @ r, pos[j] + rot[j] @ l
        rot.append(r)
        pos.append(l)
    inverse = [np.linalg.inv(n.bind_matrix) for n in model.nodes]
    low, wide = [], []
    for piece in model.pieces:
        for v in piece.lods[0].vertices if piece.lods else []:
            total = sum(w.bias for w in v.weights) or 1
            at = np.append(np.array(v.position, float), 1)
            p = sum(w.bias * (rot[w.node_index] @ (inverse[w.node_index] @ at)[:3] + pos[w.node_index]) for w in v.weights) / total
            low.append(p[1])
            wide.append(max(abs(p[0]), abs(p[2])))
    if low:
        model.stand_height, model.stand_reach = max(max(low) - min(low), 1e-3), max(wide)
    return min(low) if low else 0.0


def ground(model, np):
    """Feet on y = 0 in the standing clip. LithTech's origin is the middle of the body."""
    stand = next((a for a in model.animations if re.match(r'(?i)^stand\d*$', a.name)), None)
    stand = stand or next((a for a in model.animations if role_of(a.name) == 'walking'), None)
    low = skinned_floor(model, stand, np) if stand else min(
        (v.position[1] for p in model.pieces if p.lods for v in p.lods[0].vertices), default=0.0)
    for piece in model.pieces:
        for lod in piece.lods:
            for v in lod.vertices:
                v.position = (v.position[0], v.position[1] - low, v.position[2])
    for i, node in enumerate(model.nodes):
        node.bind_matrix[1, 3] -= low
        if node.parent_index is None:
            for a in model.animations:
                for k in a.node_transforms[i]:
                    k.translation = (k.translation[0], k.translation[1] - low, k.translation[2])
    return low


def model_height(model):
    if getattr(model, 'stand_height', None): return model.stand_height
    ys = [v.position[1] for p in model.pieces if p.lods for v in p.lods[0].vertices]
    return max(max(ys) - min(ys), 1e-3) if ys else 1.0


def skins_for(source, name, model):
    names = SKINS.get((source, name))
    if names and names[0] and names[0].startswith('lomm:'):       # MM9 lost this skin, LoMM still ships it
        source, names = 'lomm', [n[5:] for n in names]
    root = SOURCES[source][1]
    have = {p.relative_to(root).as_posix().lower().rsplit('.', 1)[0]: p for p in root.rglob('*')
            if p.suffix.lower() == '.dtx'}
    if names is None:
        names = [next((c for c in (name, name + '1', name + 'A', name + '1A') if c.lower() in have), None)]
    return {i: have.get(n.lower()) if n else None for i, n in enumerate(names)}


def build_one(job):
    source, name = job
    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))  # bad data must fail, not fill the machine
    sys.path.insert(0, str(REPO / 'tools/mm9_import_discovery'))
    import io
    import numpy as np
    import convert_abc_model as C
    from pygltflib import GLTF2, BufferView, Image
    root = SOURCES[source][0]
    path = find_file(root, name)
    model = C.read_abc(path)
    origin = {a.name: name for a in model.animations}
    notes, own = [], {a.name.lower() for a in model.animations}
    for parent in parents_of(path, C):
        pfile = find_file(root, parent)
        if pfile is None:
            notes.append(f'parent {parent} is not in the data')
            continue
        pm = C.read_abc(pfile)
        if [n.name for n in pm.nodes] != [n.name for n in model.nodes]:
            notes.append(f'parent {parent} has another skeleton')
            continue
        rest = max(float(np.abs(a.bind_matrix[:3, 3] - b.bind_matrix[:3, 3]).max()) for a, b in zip(pm.nodes, model.nodes))
        if rest > 0.5:
            notes.append(f'parent {parent} rest pose differs by up to {rest * UNIT * 100:.1f} cm')
        for a in pm.animations:
            if a.name.lower() not in own and role_of(a.name) != 'setup':
                own.add(a.name.lower())
                origin[a.name] = pfile.stem
                model.animations.append(a)
    conjugate(model, np)
    ground(model, np)
    # Key times: signed (a few keys before zero are stored unsigned), strictly increasing, from zero, as glTF needs.
    for a in model.animations:
        times = [k.time_ms - (1 << 32) if k.time_ms >= 1 << 31 else k.time_ms for k in a.keyframes]
        keep = [i for i, t in enumerate(times) if i == 0 or t > max(times[:i])]
        if role_of(a.name) != 'setup' and (len(keep) != len(times) or min(times, default=0) < 0):
            notes.append(f'{a.name}: key times repaired ({len(times)} to {len(keep)} keys, start {times[0]} ms)')
        a.keyframes = [a.keyframes[i] for i in keep]
        a.node_transforms = [[n[i] for i in keep] for n in a.node_transforms]
        for i, k in zip(keep, a.keyframes):
            k.time_ms = times[i] - times[keep[0]]

    skins = skins_for(source, name, model)
    used = sorted({p.material_index for p in model.pieces})
    out = OUT / source / f'{path.stem.upper()}.glb'
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix('.tmp.glb')
    images = {}
    for i in used:
        if skins.get(i):
            buf = io.BytesIO()
            C.decode_dtx(skins[i]).convert('RGB').save(buf, 'PNG')
            images[i] = buf.getvalue()
        else:
            notes.append(f'no skin for material {i}')
    C.write_glb_with_materials(model, tmp, {i: f'skin{i}.png' for i in images}, {}, 0, 'full')
    g = GLTF2().load(str(tmp))
    blob = bytearray(g.binary_blob())
    order = [i for i in sorted(set(used) | {0}) if i in images]
    for image, i in zip(g.images, order):
        while len(blob) % 4:
            blob.append(0)
        g.bufferViews.append(BufferView(buffer=0, byteOffset=len(blob), byteLength=len(images[i])))
        blob += images[i]
        image.uri, image.mimeType, image.bufferView = None, 'image/png', len(g.bufferViews) - 1
    for m in g.materials:
        m.doubleSided = True
    while len(blob) % 4:
        blob.append(0)
    g.buffers[0].byteLength = len(blob)
    g.set_binary_blob(bytes(blob))
    g.save_binary(str(tmp))
    os.replace(tmp, out)

    clips = []
    for a in model.animations:
        role = role_of(a.name)
        if role == 'setup' or len(a.keyframes) < 2 or a.keyframes[-1].time_ms - a.keyframes[0].time_ms < 60:
            continue
        rec = {'clip': a.name, 'role': role, **measure(model, a, np)}
        if origin[a.name].lower() != name.lower():
            rec['from'] = origin[a.name].upper()
        clips.append(rec)
    joints = [n.name for n in model.nodes]
    biped = any(re.search(r'(?i)^bip\d+ [lr] hand$', j) for j in joints) and any('thigh' in j.lower() for j in joints)
    fingers = len([j for j in joints if re.search(r'(?i)finger', j)])
    return {'source': source, 'rig': path.stem.upper(), 'glb': out.relative_to(REPO).as_posix(),
            'body': BODY_OF.get(name.upper(), 'biped' if biped else 'other'), 'joints': len(joints),
            'finger_joints': fingers, 'height_m': round(model_height(model), 2), 'reach_m': round(getattr(model, 'stand_reach', 0), 2),
            'triangles': sum(len(p.lods[0].faces) for p in model.pieces if p.lods),
            'sockets': [{'name': s.name, 'node': joints[s.node_index]} for s in model.sockets],
            'node_names': joints, 'skins': [p.name if p else None for p in skins.values()], 'notes': notes, 'clips': clips}


def jobs_for(only):
    sys.path.insert(0, str(REPO / 'tools/mm9_import_discovery'))
    import convert_abc_model as C
    jobs, bodies = [], {}
    for source, (root, _) in SOURCES.items():
        seen = set()
        for p in sorted(root.glob('*.abc')) + sorted((root / 'PLAYER').glob('*.abc')):
            name = p.stem.upper()
            if name in SKIP or name in seen or (only and name not in only):
                continue
            seen.add(name)
            try:
                model = C.read_abc(p)
            except Exception as error:
                print(f'skip {source}/{name}: {error}')
                continue
            own = [a for a in model.animations if role_of(a.name) != 'setup' and len(a.keyframes) > 1
                   and a.keyframes[-1].time_ms > 60]
            parents = parents_of(p, C)
            # A body that only adds setup or scene poses to its parent's rig is a variant, not a rig.
            if parents and find_file(root, parents[0]) and len(own) <= 2 and all(role_of(a.name) == 'scene' for a in own):
                bodies.setdefault((source, parents[0].upper()), []).append(name)
                continue
            jobs.append((source, name))
    return jobs, bodies


def write_md(rigs):
    lines = ['# Donor rigs: MM9 and Legends of Might and Magic', '',
             'Generated by `level_generation/creatures/claude_shared/anim_library/rig_library.py build`; do not edit by hand.',
             'One GLB per skeleton with all its clips. Query with `rig_library.py find --role attack_melee --body biped`.',
             '`viewer.html` plays every clip (serve the repository with `claude_shared/serve_review.py`).', '',
             'H/s = body heights per second, the peak speed of the fastest hand, foot, head, jaw or wing.', '']
    for source in SOURCES:
        rows = [r for r in rigs if r['source'] == source]
        lines += [f'## {source.upper()} ({len(rows)} rigs, {sum(len(r["clips"]) for r in rows)} clips)', '',
                  '| Rig | Body | Joints (fingers) | Height | Clips | Melee | Ranged, cast | Best attack H/s | Other bodies on it | Notes |',
                  '|---|---|---|---|---|---|---|---|---|---|']
        for r in sorted(rows, key=lambda r: (r['body'], r['rig'])):
            by = {}
            for c in r['clips']:
                by.setdefault(c['role'], []).append(c['clip'])
            best = max((c.get('peak_speed_hps', 0) for c in r['clips'] if c['role'] == 'attack_melee'), default=0)
            lines.append(f"| `{r['rig']}` | {r['body']} | {r['joints']} ({r['finger_joints']}) | {r['height_m']} m | {len(r['clips'])} | "
                         f"{', '.join(by.get('attack_melee', []))} | {', '.join(by.get('attack_ranged', []) + by.get('cast', []))} | "
                         f"{best or ''} | {', '.join(r.get('variants', []))} | {'; '.join(r['notes'])} |")
        lines.append('')
    (OUT / 'INDEX.md').write_text('\n'.join(lines))


def build(args):
    extract_lomm()
    only = {n.upper() for n in args.only or []}
    jobs, bodies = jobs_for(only)
    with ProcessPoolExecutor(args.jobs) as pool:
        rigs = list(pool.map(build_one, jobs))
    for r in rigs:
        r['variants'] = sorted(bodies.get((r['source'], r['rig']), []))
    if not only:      # GLBs of rigs that are now variants
        wanted = {REPO / r['glb'] for r in rigs}
        for p in OUT.glob('*/*.glb'):
            if p not in wanted:
                p.unlink()
    index = OUT / 'index.json'
    if only and index.exists():
        fresh = {(r['source'], r['rig']) for r in rigs}
        for r in json.loads(index.read_text())['rigs']:
            if (r['source'], r['rig']) in fresh:
                next(x for x in rigs if (x['source'], x['rig']) == (r['source'], r['rig']))['variants'] = r['variants']
            else:
                rigs.append(r)
    rigs.sort(key=lambda r: (r['source'], r['rig']))
    index.write_text(json.dumps({'version': 1, 'unit_m': UNIT, 'rigs': rigs}, indent=1))
    write_md(rigs)
    for s in SOURCES:
        rows = [r for r in rigs if r['source'] == s]
        print(f'{s}: {len(rows)} rigs, {sum(len(r["clips"]) for r in rows)} clips')
    for r in rigs:
        if r['notes']:
            print(' ', r['source'], r['rig'], r['notes'])


def load():
    return json.loads((OUT / 'index.json').read_text())['rigs']


def find(args):
    rows = []
    for r in load():
        if (args.source and r['source'] != args.source) or (args.body and r['body'] != args.body) \
                or (args.rig and args.rig.upper() != r['rig']):
            continue
        for c in r['clips']:
            if args.role and c['role'] != args.role:
                continue
            if args.text and args.text.lower() not in f"{r['rig']} {c['clip']}".lower():
                continue
            rows.append({'source': r['source'], 'rig': r['rig'], 'body': r['body'], 'glb': r['glb'], **c})
    rows.sort(key=lambda c: -c.get('peak_speed_hps', 0))
    rows = rows[:args.top]
    if args.json:
        print(json.dumps(rows, indent=1))
        return
    for c in rows:
        print(f"{c['source']:4} {c['rig']:18} {c['clip']:22} {c['role']:14} {c['duration_s']:6.2f} s  "
              f"peak {c.get('peak_speed_hps', 0):5.1f} H/s  contact {c.get('contact_s', '-')}"
              + (f"  from {c['from']}" if 'from' in c else ''))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build')
    b.add_argument('--only', nargs='*')
    b.add_argument('--jobs', type=int, default=8)
    f = sub.add_parser('find')
    for k in ('role', 'source', 'rig', 'text', 'body'):
        f.add_argument('--' + k)
    f.add_argument('--top', type=int, default=20)
    f.add_argument('--json', action='store_true')
    l = sub.add_parser('rigs')
    l.add_argument('--source')
    l.add_argument('--body')
    args = ap.parse_args()
    if args.cmd == 'build':
        try:
            import pygltflib  # noqa: F401
        except ModuleNotFoundError:
            os.execv(str(VENV), [str(VENV), *sys.argv])
        build(args)
    elif args.cmd == 'find':
        find(args)
    else:
        for r in load():
            if (not args.source or r['source'] == args.source) and (not args.body or r['body'] == args.body):
                print(f"{r['source']:4} {r['rig']:20} {r['body']:14} {r['joints']:3} joints {len(r['clips']):3} clips  {r['glb']}")


if __name__ == '__main__':
    main()
