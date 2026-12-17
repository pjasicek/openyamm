#!/usr/bin/env python3
"""Lane L6: README.md of a wave-1 R family project, from review/facts.json (l6_facts.py) and the per-family notes
below. Rewrites the file whole (the projects have no hand-written README). Usage: l6_readme.py <family> [...]"""
import json
import sys
from pathlib import Path

C = Path(__file__).resolve().parents[2]
# install state per family, written by l6_install.sh (sha256, date, installed files)
INSTALLED_JSON = C / 'rise_of_baa' / 'work_l6_head' / 'installed.json'
INSTALLED = json.loads(INSTALLED_JSON.read_text()) if INSTALLED_JSON.exists() else {}
R = 'level_generation/creatures/rise_of_baa/scripts'
NOTES = {
    'servant': {
        'title': 'Servant of Baa (Rise of Baa monster 685, Maestro xm1094)',
        'base': 'mm7_m274 (MM7 Mage): mesh, skin, sockets, clips, LODs and the staff attachment kept',
        'paint': 'one tier: red check coat, cream front panel, brown belt, braided beard; value grade steel.txt '
                 '(body 0.72) and master_value 0.8 on the ramped regions (value vs Maestro 0.74 -> 0.98).',
        'grip': 'the base\'s left hand had no finger skinning and stood open beside the staff. scripts/grip_fix.sh '
                '(idempotent; l6_build.sh and l6_lod.sh run it last): left finger joints moved onto the mesh fingers '
                'and finger weights by connectivity on all 8 meshes (grip_fix_rig.json), the hand turned 57.7 deg '
                'onto the staff, the staff seated on the gate\'s palm channel (still upright) and a fist solved '
                'round it (grip_fix_keys.json, l6_fist_gate.py), and the bell sleeve moved to a new joint '
                'B_L_HandSleeve so it keeps its pre-fix pose (129 joints, two palette rows). grip_audit_gate: PASS '
                'in 9/9 clips, offset 0.0 cm, wraps 120/111/111/95 deg (review/gates/grip/'
                'servant_hand_before_after_audit.png).',
        'open': ['In Walking the staff\'s lower shaft passes 5.4 cm through a robe flap (the base: 4.8 cm); hand and '
                 'sleeve stay clear. Accepted (coordinator 2026-12-11).'],
    },
    'devotee': {
        'title': 'Devotee / Worshipper of Baa (Rise of Baa monsters 686-688, Maestro xm1019)',
        'base': 'mm6_sor1 (MM6 Sorcerer): skin, sockets, clips, LODs and the staff kept; the short-hair cap '
                '(LOD0 piece 14) cut from every mesh (cut_pieces.txt), its paint moved to the scalp first '
                '(shell_transfer.txt)',
        'paint': 'one tier: turquoise robe, gold ankh, white sash with a sun medallion, flames at the hem, bald; '
                 'head AO lifted (l6_ao_fix.py), charts levelled and skin smoothed.',
        'grip': 'scripts/grip_fix.sh: a constant 30 deg tip curl on the little finger (70 -> 77 deg; further would '
                'enter the shaft; coordinator: accepted). grip_audit_gate: PASS.',
        'open': ['Head paint touch (coordinator 2026-12-11, one try, scripts/head_touch.json, '
                 f'{R}/l6_head_touch.py): the skin ramp\'s top stops are gold, so the head\'s skin highlights '
                 '(nose tip, lips, brow ridge, lids) are held below them on a soft knee and the eye whites leave the '
                 'skin region; no yellow is left on the face. The irises, also under the skin region, turn from '
                 'amber to brown with it.'],
    },
    'prophet': {
        'title': 'Prophet of Baa (Rise of Baa monsters 693, 697-699, Maestro xm1021)',
        'base': 'mm7_m174 (MM7 Cleric Sun): sun crown cut from every mesh (scripts/cut_crown.py v2: shadow LODs '
                'take their colour LOD\'s cut), skin, sockets, clips and LODs kept',
        'paint': 'one tier: red-orange star robe, gold feather capelet and stole, laurel; the robe ramp excludes the '
                 'arm, hand and head bones (exclude_bones) so the bare arms keep skin colour. Halo: '
                 'export/rob_prophet_halo.glb (scripts/build_halo.py), a 64-segment disc 0.155 m in radius on '
                 'B_Head, 15 mm behind the skull, 1K texture from the front master\'s halo (six-fold, folded), no '
                 'emission (an emissive version washed it out).',
        'grip': '',
        'open': ['Maestro\'s prophet wears no gold face mask (bare face, curls, laurel, halo): the face paint lies '
                 'on the base\'s face, whose shape is the mask\'s; the eyes stare a little and a faint line runs down '
                 'the chin (both in the head paint).',
                 'Eye touch (coordinator 2026-12-11: tone the sclera down to the Servant\'s value, at most one try): '
                 'the sclera already measures darker than the Servant\'s (head texture value 0.55 against 0.73-0.82, '
                 'rendered 0.66 against 0.83). The one try, an eyelid shadow over the top of the eye shells '
                 '(l6_head_touch.py lid_shadow), left the render unchanged (0.654 against 0.656): the visible eyes '
                 'are painted on the face, not on the eye shells. Installed without a touch '
                 '(scripts/head_touch.json keeps the tried op).',
                 'Hair is painted on the base\'s smooth skull (no curl geometry).',
                 'The head split makes the neck a material border the decimator keeps, so the far-LOD repair chose '
                 'r30_16: LOD2 1,297 -> 1,559 and LOD3 647 -> 829 triangles (the only gate change the head set '
                 'caused). Accepted (coordinator 2026-12-11).',
                 'Monster 696 in the brief is Harbinger C (Xm1017) in the MonList; the draft binds 693, 697-699.'],
    },
    'recruit': {
        'title': 'Recruit, Footman and Militia of Baa (Rise of Baa monsters 700-702, Maestro xm1059 / xm1058 / '
                 'xm1060)',
        'base': 'mm7_m226 (MM7 Fighter Leather): mesh, skin, sockets, clips, LODs and the curved sword kept',
        'paint': 'three tiers, one 4K paint each: A leather vest and blond ponytail, B bare chest with a harness and '
                 'studded sleeves, C steel helmet, pauldrons and leg plates; skin ramped from the masters '
                 '(master_value 0.68 / 0.6 / 0.72), eyes painted (pieces 54, 61), steel graded.',
        'grip': 'the base sword grip, unchanged. grip_audit_gate: the thumb is 0.83 cm off against a 0.8 limit; it '
                'reads right on the sheet and the coordinator accepted it.',
        'open': ['Accepted departure (coordinator 2026-12-11): C keeps the base\'s open helmet, now painted by its '
                 'head set; Maestro\'s C has a closed face plate.',
                 'Body atlas 56 %: the body layout gave the face extra density, and those charts are unused now '
                 'that the head has its own set. No repack (coordinator 2026-12-11: a resample of the existing paint '
                 'adds no detail).'],
    },
    'crossbowman': {
        'title': 'Crossbowman, Veteran Crossbowman and Marksman of Baa (Rise of Baa monsters 706-708, Maestro '
                 'xm1004 / xm1005 / xm1006)',
        'base': 'mm7_m154 (MM7 Archer): mesh, skin, sockets and LODs kept; clips rebuilt from the humanoid '
                'set\'s "2Hand Crossbow"; the bow, the horned helmet and the string removed, the quiver hidden on B '
                'and C (crossbow build above)',
        'paint': 'three tiers, one 4K paint each; eyes painted (pieces 12, 15), steel graded per tier (steel.txt).',
        'open': ['Maestro holds the crossbow hanging at his side; ours holds it in the set\'s two-handed ready '
                 'idle (accepted). No bolt case on B and C (skip accepted: an arm or the thigh meets it).',
                 'Tier A\'s head masters were graded to the light skin of its corrected body masters '
                 '(scripts/head_skin_grade.py, references_hd/head/clean/) before upload.',
                 'Body atlas 56 %, as the recruit (unused face charts); no repack (coordinator 2026-12-11).',
                 'The mail coif pattern is noisy.'],
        'grip': 'scripts/xb_build.sh: right fist on the crossbow grip (thumb re-solved), left support hand under '
                'the tiller (xb_roll.py, xb_lgrip.py, support_hand_rob.py, xb_twist.py). grip_audit_gate: right PASS '
                'in 8/8 clips, left in the five holding clips.',
    },
}


def main():
    for f in sys.argv[1:]:
        n = NOTES[f]
        P = C / f'rob_{f}_claude'
        facts = json.loads((P / 'review' / 'facts.json').read_text())
        tris = ' / '.join(f'{v:,}' for v in facts['triangles'].values())
        vals = ', '.join(f'{t} {v:.2f}' for t, v in facts['value_ratio_maestro_over_ours'].items())
        handoff = P / 'work' / 'handoff.md'  # a lane handoff, kept at the top across rewrites
        lines = [
            f'# rob_{f}: {n["title"]}', '',
        ] + ([handoff.read_text().rstrip('\n'), ''] if handoff.exists() else []) + [
            'Lane L6 of the Rise of Baa asset job (rise_of_baa/ORCHESTRATOR.md §4.4, R route). '
            + (f'Installed {INSTALLED[f]["date"]} on the coordinator\'s word: '
               + ', '.join(INSTALLED[f]['files']) + f' (rob_{f}.glb sha256 {INSTALLED[f]["sha256"][:16]}...).'
               if f in INSTALLED else 'Candidate, not installed.'), '',
            '## Route', '',
            f'- Base: {n["base"]}.',
            '- New body layout: claude_shared/uv_atlas.py (PartUV, seam pass, sparrow), whole LOD0 at 2048, head '
            '1.5x (texpass.json); masters from L1 (requests/masters_<t>/, alpha < 16 cleared before upload).',
            f'- Meshy retexture per tier (meshy-7, original UV, PBR, 4K, multiview): {", ".join(facts["meshy_jobs"])} '
            f'({10 * len(facts["meshy_jobs"])} credits).',
            f'- Paint: {n["paint"]}',
            f'- Head set (1K, its own primitive per LOD and material per tier): {R}/l6_head_split.py, own layout '
            '(texpass_head.json, work/uv_head1.npz, locked), head masters from L1 (requests/head_masters_<t>/), '
            f'Meshy head retexture per tier ({", ".join(facts.get("meshy_head_jobs", []))}), {R}/l6_compose_head.py '
            '(skin matched to the body paint\'s own skin on the face, Lab or luminance; head_split.json lists the '
            'body regions allowed on the head), l6_head_paint.sh; the body base colour drops to 1K.',
        ] + ([f'- Grip: {n["grip"]}'] if n.get('grip') else []) + [
            f'- Pipeline: {R}/l6_repaint.sh (compose 4K -> 2K, chart levelling, skin smoothing, optional eyes and '
            'steel grade, regions and ramps, build, viewer, shots); far LODs by l6_lod.sh (repair.py, '
            'fix_variant_maps.py --all); gates by l6_gates.sh and l6_gates_base.sh.', '',
            '## Numbers', '',
            f'- Triangles LOD0-3: {tris}.',
            f'- Body layout ({facts.get("body_px", 2048)} px): atlas {facts["atlas_pct"]} %, stretch p90 '
            f'{facts["stretch_p90"]}, fragments {facts["fragments_pct"]} %.',
            f'- Head layout ({facts.get("head_px", "-")} px): atlas {facts.get("head_atlas_pct", "-")} %, stretch p90 '
            f'{facts.get("head_stretch_p90", "-")}, fragments {facts.get("head_fragments_pct", "-")} %.',
            f'- Meshy credits: {facts["credits"]} (body and head retextures).',
            f'- Value against Maestro (maestro / ours, target 0.9-1.1): {vals}.',
            f'- {facts.get("winding", "")}',
            f'- Shared gates against the base run: {facts.get("vs_base", "pending")}.',
            '- Review gates: review/gates/final/ (winding, texq, lod_check, reduction_uv, shared, check, '
            'check_viewer).', '',
            '## Review', '',
            f'- Viewer: http://127.0.0.1:8912/level_generation/creatures/rob_{f}_claude/review/viewer/',
            '- Sheets: review/shots_sheet_<t>.png, review/shots_head_<t>.png, review/paint/head_zoom_<t>.png, '
            'review/vs_maestro_<t>.png; grip: review/gates/grip/.', '',
            '## Open', '',
        ] + [f'- {o}' for o in n['open']] + [
            (f'- Installed with its head set' + (' and grip fix' if n.get('grip', '').startswith('scripts/') or
                                                   f == 'servant' else '')
             + f' ({INSTALLED[f]["date"]}); the pre-heads export is '
             f'work/before/rob_{f}_pre_heads.glb.' if f in INSTALLED else
             '- Head set and grips are in (2026-12-11); install on the coordinator\'s word. The pre-heads export is '
             f'work/before/rob_{f}_pre_heads.glb.'), '']
        (P / 'README.md').write_text('\n'.join(lines))
        print('WROTE', P / 'README.md')


main()
