#!/usr/bin/env python3
"""Write the non-Meshy fields of creature_3d_progress.json (run under the lease: creature_workspace.py run)."""
import hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
p = ROOT / 'creature_3d_progress.json'
d = json.loads(p.read_text())
sha = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
d['scope'] = ('complete production (model-remake run 2026-12-01, agent xn-annihilator): N3 of '
              'devdocs/xeen/MODEL_REMAKE_PLAN.md, the Annihilator, descriptor Xeen Robot B, skin annihilator_a')
d['references_hd'] = {f.name: sha(f) for f in sorted((ROOT / 'references_hd').glob('0*.png'))}
d['references_hd']['gate'] = ('Claude gate 2026-12-01 (references_hd/selected_views_review.png): identity and palette of '
                              'Darkside image 2, two pauldrons, two six-barrel gatling forearms, four legs with blade '
                              'feet, side views face correctly, 1536x1024 true alpha')
d['required_components'] = [{'id': 'body', 'artifact_role': 'body', 'required': True,
                             'note': 'Meshy torso, hood, pauldrons, gun housings and pelvis core; hand-built gatling '
                                     'barrels (spinning Barrel_L/R), four legs with blade feet'}]
d['installed'] = {'source': 'assets_source/worlds/xeen/models/xeen_annihilator.glb',
                  'sha256': sha(REPO / 'assets_source/worlds/xeen/models/xeen_annihilator.glb'),
                  'runtime_sha256': sha(REPO / 'assets_dev/worlds/xeen/models/xeen_annihilator.glb'),
                  'skins': ['annihilator_a'],
                  'binding': 'merged into assets_dev/worlds/xeen/models/actors.yml (Xeen Robot B) by scripts/bind_robot_b.sh'}
d['status'] = {'stage': 'installed and bound', 'technical': 'complete',
               'agent_visual_review': 'clay clip sheets, key frames, EEVEE textured sheet, XD-21 static and live captures',
               'in_game_check': 'XD-21 (build-xeen 2026-12-01): static model spawns, forced LOD 2/3, the bound Robot B '
                                'walking, charging both muzzles, shooting, dying',
               'user_acceptance': 'pending',
               'next_action': {'owner': 'orchestrator', 'action': 'write the result into MODEL_REMAKE_PLAN.md and lane S'}}
p.write_text(json.dumps(d, indent=1) + '\n')
print('PROGRESS', d['status']['stage'])
